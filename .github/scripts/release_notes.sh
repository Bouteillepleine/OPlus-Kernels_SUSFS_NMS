#!/usr/bin/env bash
set -euo pipefail
# Earlier releases of the same family: nm<ver>-<slug>-rN. A dry run ends in -preview.
TAG_SLUG="$(sed -nE 's/^nm[^-]*-(.+)-(r[0-9]+|preview)$/\1/p' <<< "$NEW_TAG")"
export TAG_SLUG

# The version inside the ZIPs. When the kernels differ, the notes list it per kernel.
susfs_rows=$(for z in downloaded-artifacts/AK3_*.zip; do
  [ -f "$z" ] || continue
  v=$(unzip -p "$z" '*_A1[0-9].txt' 2>/dev/null | grep -m1 -E '^v[0-9]+\.[0-9]+\.[0-9]+$' || true)
  m=$(basename "$z" | cut -d_ -f2)
  [ -z "$v" ] || echo "${m#OPlus-}: $v"
done | sort -uV)
SUSFS_VER=$(sed 's/.*: //' <<< "$susfs_rows" | sort -u)
RN_SUSFS_PER=""
if [ "$(wc -l <<< "$SUSFS_VER")" -gt 1 ]; then
  SUSFS_VER="" RN_SUSFS_PER=$(paste -sd'|' <<< "$susfs_rows" | sed 's/|/ · /g')
fi
if [ -z "$susfs_rows" ] && [[ "$RN_SUSFS_VERSION" =~ ^v[0-9]+\.[0-9]+\.[0-9]+$ ]]; then SUSFS_VER="$RN_SUSFS_VERSION"; fi
RELEASE_TITLE="OPlus · ${RN_ROOT_NAME} · ${SUSFS_VER:+SUSFS $SUSFS_VER · }NMS $NOMOUNT_VERSION"
echo "RELEASE_TITLE=$RELEASE_TITLE" >> "$GITHUB_ENV"

CVE_TMP=$(mktemp -d)
: > "$CVE_TMP/table.md"
# Fetch, not clone -b: the pinned ref is usually a commit sha, which -b refuses.
KP="$CVE_TMP/kp"
if git init -q "$KP" &&
   git -C "$KP" remote add origin https://github.com/Bouteillepleine/kernel_patches.git &&
   git -C "$KP" fetch -q --depth 1 --filter=blob:none origin "${RN_PATCHES_REF:-main}" 2>/dev/null &&
   git -C "$KP" sparse-checkout set common/cve experimental >/dev/null 2>&1 &&
   git -C "$KP" checkout -q FETCH_HEAD 2>/dev/null; then
  python3 .github/scripts/cve_table.py "$KP/common/cve" > "$CVE_TMP/table.md" || : > "$CVE_TMP/table.md"
else
  echo "::warning::could not fetch kernel_patches at ${RN_PATCHES_REF:-main}; the notes go out without the CVE counts and ADIOS version"
fi
RN_CVE_PER=""
if [ -s "$CVE_TMP/table.md" ]; then
  # Only the KMIs this repo builds.
  CVE_AWK='BEGIN{split("5.10 5.15 6.1 6.6 6.12",o," "); for(i in o) w[o[i]]=1} /^\| \[CVE-/{n=split($4,k,"·"); hit=0; for(i=1;i<=n;i++){gsub(/ /,"",k[i]); if(w[k[i]]){c[k[i]]++; hit=1}} t+=hit}'
  RN_CVE_PER=$(awk -F'|' "$CVE_AWK"' END{for(i=1;i<=5;i++) if(c[o[i]]) printf "%s%s: %d", (s++?" · ":""), o[i], c[o[i]]}' "$CVE_TMP/table.md")
fi
RN_ADIOS_VER=$(grep -m1 -ohE 'ADIOS_VERSION "[^"]+"' "$KP"/experimental/adios_ioscheduler_6.12.patch 2>/dev/null | cut -d'"' -f2 || true)

last="$(gh release list --repo "$GITHUB_REPOSITORY" --exclude-drafts --limit 30 --json tagName,publishedAt \
  --jq '[.[] | select(.tagName | test("^nm.*-" + env.TAG_SLUG + "-r[0-9]+$"))] | sort_by(.publishedAt) | last | .tagName // empty' || true)"
RN_CHANGELOG="$CVE_TMP/changelog.md"
export SUSFS_VER
if ! python3 .github/scripts/changelog.py "$last" > "$RN_CHANGELOG"; then
  echo "::warning::could not compare with ${last:-the patches}, so What changed is left out"
  RN_CHANGELOG=""
fi

export SUSFS_VER RN_SUSFS_PER RELEASE_TITLE RN_CVE_PER RN_ADIOS_VER RN_CHANGELOG
python3 .github/scripts/release_notes.py > release_notes.md
echo "--- Release notes ---"
cat release_notes.md
