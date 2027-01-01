#!/usr/bin/env bash
# Compare every pin against its upstream and check that each pinned manager can
# still be downloaded. Writes a table to $GITHUB_STEP_SUMMARY (stdout locally).
# Pins behind upstream are warnings; a manager that cannot be fetched fails the
# run, since the next release would ship without the matching APK.
set -euo pipefail
: "${GH_TOKEN:?}"
GITHUB_REPOSITORY="${GITHUB_REPOSITORY:-Bouteillepleine/OPlus-Kernels_SUSFS_NMS}"
PINS="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
SCRIPTS_DIR="$PINS/scripts"
# shellcheck source=sukisu_manager_lib.sh
. "$SCRIPTS_DIR/sukisu_manager_lib.sh"
GITLAB_API="https://gitlab.com/api/v4/projects/simonpunk%2Fsusfs4ksu"
NOW="$(date -u +%s)"
out="$(mktemp)"
failed=0

pin() { jq -r "$2 // empty" "$PINS/$1"; }
short() { printf '%s' "${1:0:8}"; }
days_left() { echo $(( ($(date -u -d "$1" +%s) - NOW) / 86400 )); }

# "<status> <behind> <kernel files touched>" of upstream ref $3 against pin $2 in GitHub repo $1.
# $4 is a path prefix whose changes count as kernel changes, empty for "all".
gh_compare() {
  P="${4:-}" gh api "repos/$1/compare/$2...$3" \
    --jq '"\(.status) \(.ahead_by) \([.files[]?.filename | select(startswith(env.P))] | length)"' 2>/dev/null || echo "error 0 0"
}

fj_compare() {
  curl -fsSL -m 60 --retry 2 "$FORGEJO_API/compare/$1...$2" 2>/dev/null \
    | jq -r '"ok \(.total_commits) \([.files[]?.filename | select(startswith("kernel/"))] | length)"' 2>/dev/null || echo "error 0 0"
}

# shellcheck disable=SC2016  # the backticks are markdown
row() { printf '| %s | `%s` | %s | %s |\n' "$1" "$2" "$3" "$4" >> "$out"; }

verdict() {
  local status="$1" behind="$2" kfiles="$3" kernel_scope="$4"
  case "$status" in
    identical) echo "✅ latest" ;;
    error) echo "⚠️ could not compare" ;;
    diverged) echo "⚠️ diverged from upstream" ;;
    *)
      [ "$behind" -gt 0 ] || { echo "✅ latest"; return; }
      if [ "$kernel_scope" = manager ] && [ "$kfiles" -eq 0 ]; then
        echo "⬆️ $behind behind, no kernel/ change"
      elif [ "$kernel_scope" = manager ]; then
        echo "⬆️ **$behind behind, $kfiles kernel/ file(s) changed**"
      else
        echo "⬆️ **$behind behind**"
      fi ;;
  esac
}

{
  echo "## 📌 Pins vs upstream"
  echo
  echo "| Source | Pin | Upstream | Status |"
  echo "|---|---|---|---|"
} >> "$out"

# Root managers.
while IFS='|' read -r label file upstream branch; do
  ref="$(pin "$file" .ksu.ref)" sha="$(pin "$file" .ksu.sha)"
  # A pinned release is compared with the branch too.
  [[ "$ref" != v[0-9]* ]] || ref="$branch"
  read -r st behind kf <<< "$(gh_compare "$upstream" "$sha" "$ref" kernel/)"
  v="$(verdict "$st" "$behind" "$kf" manager)"
  row "$label" "$(short "$sha")" "[$upstream@$ref](https://github.com/$upstream/commits/$ref)" "$v"
  [[ "$v" == ✅* ]] || echo "::warning::$label pin $(short "$sha"): $v"
done <<'EOF'
KernelSU Next|pins.json|KernelSU-Next/KernelSU-Next|dev
KernelSU|pins-ksu.json|tiann/KernelSU|main
BakaSU|pins-bakasu.json|Baka-SU/BakaSU|main
EOF

sha="$(pin pins-sukisu.json .ksu.sha)" ref="$(pin pins-sukisu.json .ksu.ref)"
read -r st behind kf <<< "$(fj_compare "$sha" "$ref")"
if [ "$st" = ok ] && [ "$behind" -eq 0 ]; then st=identical; fi
v="$(verdict "$st" "$behind" "$kf" manager)"
row "SukiSU Nova" "$(short "$sha")" "[shirkneko/SukiSU@$ref]($FORGEJO_REPO/commits/branch/$ref)" "$v"
[[ "$v" == ✅* ]] || echo "::warning::SukiSU pin $(short "$sha"): $v"

# FinaSU publishes its app only with a release, so its pin is a release and not the branch tip.
sha="$(pin pins-finasu.json .ksu.sha)"
tag="$(gh api repos/LyraVoid/FinaSU/releases/latest --jq .tag_name 2>/dev/null || true)"
read -r st behind kf <<< "$(gh_compare LyraVoid/FinaSU "$sha" "${tag:-none}" kernel/)"
v="$(verdict "$st" "$behind" "$kf" manager)"
row "FinaSU" "$(short "$sha")" "[LyraVoid/FinaSU ${tag:-?}](https://github.com/LyraVoid/FinaSU/releases)" "$v"
[[ "$v" == ✅* ]] || echo "::warning::FinaSU pin $(short "$sha"): $v"

# SUSFS, one row per KMI branch. The pins files must agree.
for f in pins-ksu.json pins-bakasu.json pins-sukisu.json pins-finasu.json; do
  [ "$(jq -c .susfs "$PINS/pins.json")" = "$(jq -c .susfs "$PINS/$f")" ] \
    || { row "SUSFS" "-" "$f" "⚠️ differs from pins.json"; echo "::warning::$f SUSFS pins differ from pins.json"; }
done
for b in $(jq -r '.susfs | keys[]' "$PINS/pins.json"); do
  sha="$(pin pins.json ".susfs[\"$b\"]")"
  n="$(curl -fsSL -m 60 --retry 2 "$GITLAB_API/repository/compare?from=$sha&to=$b" 2>/dev/null | jq -r '.commits | length' 2>/dev/null || echo error)"
  if [ "$n" = error ]; then st=error n=0; elif [ "$n" -eq 0 ]; then st=identical; else st=ahead; fi
  v="$(verdict "$st" "$n" 0 all)"
  row "SUSFS ${b#gki-}" "$(short "$sha")" "[simonpunk/susfs4ksu@$b](https://gitlab.com/simonpunk/susfs4ksu/-/commits/$b)" "$v"
  [[ "$v" == ✅* ]] || echo "::warning::SUSFS $b pin $(short "$sha"): $v"
done

# Everything else in pins.json.
while IFS='|' read -r label key upstream; do
  ref="$(pin pins.json ".$key.ref")" sha="$(pin pins.json ".$key.sha")"
  read -r st behind kf <<< "$(gh_compare "$upstream" "$sha" "$ref")"
  v="$(verdict "$st" "$behind" "$kf" all)"
  row "$label" "$(short "$sha")" "[$upstream@$ref](https://github.com/$upstream/commits/$ref)" "$v"
  [[ "$v" == ✅* ]] || echo "::warning::$label pin $(short "$sha"): $v"
done <<'EOF'
kernel_patches|kernel_patches|Bouteillepleine/kernel_patches
VPNHide|vpnhide|soranerai/vpnhide_next_backend
Baseband-guard|bbg|vc-teahouse/Baseband-guard
AmneziaWG|amneziawg|amnezia-vpn/amneziawg-linux-kernel-module
EOF

# NoMount follows its latest release; report what main has on top of it.
NM=Bouteillepleine/NoMount-Suite
read -r nm_sha nm_tag <<< "$(bash "$SCRIPTS_DIR/nomount_release.sh" release)"
read -r st behind kf <<< "$(gh_compare "$NM" "$nm_sha" main hookless/)"
case "$st" in
  identical) v="✅ main has nothing unreleased" ;;
  error) v="⚠️ could not compare" ;;
  *) v="ℹ️ main is $behind commit(s) ahead, $kf engine file(s) changed; they reach the kernels with the next release" ;;
esac
row "NoMount engine ($nm_tag)" "$(short "$nm_sha")" "[$NM@main](https://github.com/$NM/commits/main)" "$v"

# Kernels built from Google's own tree, against the newest tag of their series.
AOSP=https://android.googlesource.com/kernel/common
aosp_count() {
  curl -fsSL -m 60 --retry 2 "$AOSP/+log/$1?format=JSON&n=1000" 2>/dev/null | tail -n +2 | jq '.log | length' 2>/dev/null || echo error
}
tags="$(git ls-remote --tags "$AOSP" 'refs/tags/android1*' 2>/dev/null || true)"
for m in $(grep -l 'name="kernel/common"' "$PINS"/../manifests/*.xml); do
  sha="$(grep 'name="kernel/common"' "$m" | grep -oE 'revision="[0-9a-f]{40}"' | cut -d'"' -f2)"
  read -r model kmi <<< "$(jq -r --arg m "$(basename "$m")" 'select(.manifest == $m) | "\(.model) \(.android_version)-\(.kernel_version)"' "$PINS"/../configs/*.json | head -n1)"
  [ -n "${model:-}" ] || continue
  tag="$(awk -v s="$sha" '$1 == s { sub("refs/tags/", "", $2); sub(/\^\{\}$/, "", $2); t = $2 } END { print t }' <<< "$tags")"
  branch="$(grep 'name="kernel/common"' "$m" | grep -oE 'upstream="refs/heads/[^"]+"' | cut -d'"' -f2 || true)"
  if [ -n "$sha" ] && [ -z "$tag" ] && [ -n "$branch" ]; then
    # No tag on the pin: count what its own branch has on top of it.
    n="$(aosp_count "$sha..$branch")" back="$(aosp_count "$branch..$sha")"
    if [ "$n" = error ] || [ "$back" = error ]; then st=error n=0
    elif [ "$back" -gt 0 ]; then st=diverged
    elif [ "$n" -eq 0 ]; then st=identical; else st=ahead; fi
    v="$(verdict "$st" "$n" 0 all)"
    row "$model source" "$(short "$sha")" "[${branch#refs/heads/}]($AOSP/+log/$branch)" "$v"
    [[ "$v" == ✅* ]] || echo "::warning::$model source $(short "$sha"): $v"
    continue
  fi
  # The newest tag of the same series, or of the whole KMI when the pin has no tag.
  series="$kmi-[0-9]{4}-[0-9]{2}"
  [ -z "$tag" ] || series="${tag%_r*}"
  new="$(awk '{ sub("refs/tags/", "", $2); sub(/\^\{\}$/, "", $2); print $2 }' <<< "$tags" \
         | grep -E "^${series}_r[0-9]+\$" | sort -V | tail -n1 || true)"
  if [ -z "$sha" ] || [ -z "$new" ]; then v="⚠️ could not compare"
  elif [ -z "$tag" ]; then v="ℹ️ pin has no tag, compare it by hand"
  elif [ "$tag" = "$new" ]; then v="✅ latest"
  else v="⬆️ **$(( ${new##*_r} - ${tag##*_r} )) tag(s) behind**"; fi
  row "$model source" "${tag:-$(short "$sha")}" "[${new:-kernel/common}]($AOSP/+log/refs/tags/$new)" "$v"
  [[ "$v" == [✅ℹ]* ]] || echo "::warning::$model source ${tag:-$(short "$sha")}: $v"
done

# The SUSFS module attached to releases.
tag="$(pin pins-susfs-module.json .tag)" repo=sidex15/susfs4ksu-module
new="$(gh api "repos/$repo/releases/latest" --jq .tag_name 2>/dev/null)" || new=""
case "$new" in "$tag") v="✅ latest" ;; "") v="⚠️ could not compare" ;; *) v="⬆️ **$new is out**" ;; esac
row "SUSFS module" "$tag" "[$repo](https://github.com/$repo/releases)" "$v"
[[ "$v" == ✅* ]] || echo "::warning::SUSFS module $tag: $v"

# KPM: the part in the kernel and its module. They are released together, so move both or none.
for part in core module; do
  case "$part" in
    core) tag="$(pin pins-kpm.json .core.ref)" repo=741afb7/KPatch-Next-EXP label="KPM in the kernel" ;;
    module) tag="$(pin pins-kpm.json .module.tag)" repo=741afb7/KPatch-Next-Module-EXP label="KPM module" ;;
  esac
  new="$(gh api "repos/$repo/releases/latest" --jq .tag_name 2>/dev/null)" || new=""
  case "$new" in "$tag") v="✅ latest" ;; "") v="⚠️ could not compare" ;; *) v="⬆️ **$new is out**" ;; esac
  row "$label" "$tag" "[$repo](https://github.com/$repo/releases)" "$v"
  [[ "$v" == ✅* ]] || echo "::warning::$label $tag: $v"
done

{
  echo
  echo "## 👑 Manager APKs for the pinned commits"
  echo
  echo "| Manager | Commit | Source | Status |"
  echo "|---|---|---|---|"
} >> "$out"

# $1 repo, $2 run id, $3.. artifact names. Prints the earliest expiry, or fails.
artifacts_ok() {
  local repo="$1" run="$2" a e min=""
  shift 2
  for a in "$@"; do
    e="$(gh api "repos/$repo/actions/runs/$run/artifacts?per_page=100" \
         --jq ".artifacts[] | select(.name == \"$a\" and (.expired | not)) | .expires_at" 2>/dev/null | head -n1 || true)"
    [ -n "$e" ] || return 1
    if [ -z "$min" ] || [[ "$e" < "$min" ]]; then min="$e"; fi
  done
  echo "$min"
}

mgr_row() {
  local label="$1" sha="$2" src="$3" exp="$4" d
  if [ -z "$exp" ]; then
    row "$label" "$(short "$sha")" "$src" "❌ no downloadable manager"
    echo "::error::$label: no downloadable manager for $(short "$sha")"
    failed=1
    return
  fi
  d="$(days_left "$exp")"
  if [ "$d" -lt 14 ]; then
    row "$label" "$(short "$sha")" "$src" "⚠️ expires in $d day(s)"
    echo "::warning::$label manager for $(short "$sha") expires in $d day(s)"
  else
    row "$label" "$(short "$sha")" "$src" "✅ until ${exp:0:10}"
  fi
}

# The row of a manager that comes with the pinned release, which does not expire. Fails without one.
released_row() {
  local label="$1" sha="$2" repo="$3" ref="$4" name
  name="$(gh api "repos/$repo/releases/tags/$ref" --jq '[.assets[].name | select(endswith("-release.apk"))][0] // empty' 2>/dev/null)" || return 1  # gh prints the error page
  [ -n "$name" ] || return 1
  row "$label" "$(short "$sha")" "release $ref: \`$name\`" "✅ released"
}

while IFS='|' read -r label file upstream wf arts; do
  sha="$(pin "$file" .ksu.sha)"
  ! released_row "$label" "$sha" "$upstream" "$(pin "$file" .ksu.ref)" || continue
  run="$(gh api "repos/$upstream/actions/workflows/$wf/runs?head_sha=$sha&per_page=20" \
         --jq '[.workflow_runs[] | select(.conclusion == "success")][0].id // empty' 2>/dev/null || true)"
  exp=""
  # shellcheck disable=SC2086  # arts is a word list
  [ -z "$run" ] || exp="$(artifacts_ok "$upstream" "$run" $arts || true)"
  src="no $wf run"
  [ -z "$run" ] || src="[run $run](https://github.com/$upstream/actions/runs/$run)"
  mgr_row "$label" "$sha" "$src" "$exp"
done <<'EOF'
KernelSU Next|pins.json|KernelSU-Next/KernelSU-Next|build-manager-ci.yml|manager manager-spoofed
KernelSU|pins-ksu.json|tiann/KernelSU|build-manager.yml|manager
EOF

# BakaSU takes the newest Build Manager run on main at or before the pin.
sha="$(pin pins-bakasu.json .ksu.sha)" run="" exp=""
while read -r id rsha; do
  st="$(gh api "repos/Baka-SU/BakaSU/compare/$rsha...$sha" --jq .status 2>/dev/null || true)"
  if [ "$st" = identical ] || [ "$st" = ahead ]; then run="$id"; break; fi
done < <(gh run list -R Baka-SU/BakaSU -w 'Build Manager' -b main -s success -L 40 --json databaseId,headSha,event \
           -q '.[] | select(.event != "pull_request") | "\(.databaseId) \(.headSha)"' 2>/dev/null || true)
[ -z "$run" ] || exp="$(artifacts_ok Baka-SU/BakaSU "$run" Manager-release || true)"
src="no Build Manager run"
[ -z "$run" ] || src="[run $run](https://github.com/Baka-SU/BakaSU/actions/runs/$run)"
mgr_row "BakaSU" "$sha" "$src" "$exp"

# FinaSU: the app of the pinned release.
sha="$(pin pins-finasu.json .ksu.sha)" ref="$(pin pins-finasu.json .ksu.ref)"
released_row "FinaSU" "$sha" LyraVoid/FinaSU "$ref" || mgr_row "FinaSU" "$sha" "release $ref" ""

# SukiSU: the archive first (a fork also reads its source repo's), then upstream's Forgejo CI (7 days).
sha="$(pin pins-sukisu.json .ksu.sha)"
src="$(archive_source)"
name="$({ archive_rows; [ -z "$src" ] || archive_rows "$src"; } | awk -F'\t' -v l="commit $sha" '$3 == l && !n { n = $2 } END { print n }')"
if [ -n "$name" ]; then
  row "SukiSU Nova" "$(short "$sha")" "archive: \`$name\`" "✅ archived"
else
  read -r run idx <<< "$(fj_run_of "$sha")" || true
  exp=""
  if [ -n "${run:-}" ]; then
    exp="$(curl -fsSL -m 60 --retry 2 "$FORGEJO_API/actions/runs/$run/artifacts" 2>/dev/null \
           | jq -r '[(if type == "array" then .[] else .artifacts[]? end)
                     | select(.name == "sukisu-manager" and (.expired | not))][0].expires_at // empty' 2>/dev/null || true)"
  fi
  if [ -n "$exp" ]; then
    row "SukiSU Nova" "$(short "$sha")" "[Forgejo run $idx]($FORGEJO_REPO/actions/runs/$idx)" "⚠️ not archived yet, Forgejo keeps it until ${exp:0:10}; run mirror-manager.yml"
    echo "::warning::SukiSU manager for $(short "$sha") is not in $ARCHIVE_TAG yet"
  else
    mgr_row "SukiSU Nova" "$sha" "archive and Forgejo" ""
  fi
fi

if [ -n "${GITHUB_STEP_SUMMARY:-}" ]; then cat "$out" >> "$GITHUB_STEP_SUMMARY"; fi
cat "$out"
exit "$failed"
