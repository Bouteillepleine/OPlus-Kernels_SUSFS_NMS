#!/usr/bin/env bash
set -euo pipefail
# Both managers ride along with every release, built from the same KSU ref the
# kernels were. Upstream publishes the per-build pair only as Actions artifacts,
# so they come straight from GitHub, with nightly.link (which proxies public
# artifacts unauthenticated) as the backup.
# Nothing is trusted on that basis: every APK must carry the certificate the
# kernel itself checks in manager/apk_sign.c (SIGNER_SHA below).
OUT_DIR="${OUT_DIR:-managers}"
WORK="mgr-work-${ZIP_TAG:?fetch_manager: ZIP_TAG is not set}"
rm -rf "$WORK"
mkdir -p "$OUT_DIR" "$WORK/apk"

# The manager and the driver must be the same build. A newer kernel with an
# older manager is the "Manager uapi version (N) and driver uapi version (M)
# mismatch" this release's own notes warn about, so ship nothing rather than a
# wrong pair. Read the driver number from the AK3 zips this release actually
# carries. The build is NOT the last
# underscore-separated field: _NMS_<version> follows it, so a trailing-field
# match silently returns the whole filename and every comparison below then
# fails. Match with -n/p so an unparsed name yields nothing and is caught here.
DRIVER_VER="$(bash "$(dirname "${BASH_SOURCE[0]}")/driver_build.sh")"
if [ -z "$DRIVER_VER" ]; then
  echo "::warning::could not determine which $ZIP_TAG driver build this release carries - not attaching any manager APK."
  exit 0
fi
echo "driver build $DRIVER_VER, KSU ${KSU_REF:-?} = ${KSU_SHA:0:8}"

# The certificate the kernel checks in manager/apk_sign.c (kernel/Kbuild).
SIGNER_SHA=79e590113c4c4c0c222978e413a5faa801666957b1212a328e46c00c69821bf7

# Every api.github.com read here carries the token. Unauthenticated it is 60
# requests per hour per IP, shared across the whole runner pool, so this
# answers 403 at random.
validate_pair() {
  local dir="$1" plain=0 spoofed=0 apk base build sha
  for apk in "$dir"/*.apk; do
    [ -f "$apk" ] || continue
    base=$(basename "$apk")
    build=$(printf '%s' "$base" | sed -nE 's/.*_([0-9]+)-release\.apk$/\1/p')
    if [ "$build" != "$DRIVER_VER" ]; then
      echo "  x $base is build ${build:-?}, driver is $DRIVER_VER"
      return 1
    fi
    # git describe puts the commit in the version name, so the pair can be tied
    # to the commit the kernels were built from and not just to a number.
    sha=$(printf '%s' "$base" | sed -nE 's/.*-g([0-9a-f]+)[-_].*/\1/p')
    if [ -n "$sha" ] && [ -n "$KSU_SHA" ] && [ "${KSU_SHA#"$sha"}" = "$KSU_SHA" ]; then
      echo "  x $base was built from $sha, the kernels from ${KSU_SHA:0:8}"
      return 1
    fi
    if ! python3 .github/scripts/apk_signer_digest.py "$apk" "$SIGNER_SHA"; then
      echo "  x $base is not signed by the official manager certificate"
      return 1
    fi
    case "$base" in
      *-spoofed_*) spoofed=$((spoofed + 1)) ;;
      *) plain=$((plain + 1)) ;;
    esac
    echo "  ok $base"
  done
  [ "$plain" -ge 1 ] && [ "$spoofed" -ge 1 ]
}

fresh_workdir() {
  rm -rf $WORK/apk
  mkdir -p $WORK/apk
}

# The run that built exactly KSU_SHA, so a dev branch that moved on during our build cannot hand
# back a newer manager.
from_upstream_run() {
  local run a
  [ -n "${KSU_SHA:-}" ] || return 1
  run=$(curl -fsSL --retry 3 --retry-delay 5 --retry-connrefused --retry-all-errors \
          -H "Authorization: Bearer $GH_TOKEN" \
          "https://api.github.com/repos/KernelSU-Next/KernelSU-Next/actions/workflows/build-manager-ci.yml/runs?head_sha=$KSU_SHA&per_page=20" \
        | jq -r '[.workflow_runs[] | select(.conclusion == "success")][0].id // empty') || return 1
  [ -n "$run" ] || { echo "  no successful build-manager-ci run for ${KSU_SHA:0:8}"; return 1; }
  echo "  build-manager-ci run $run built ${KSU_SHA:0:8}"
  for a in manager manager-spoofed; do
    gh run download "$run" -R KernelSU-Next/KernelSU-Next -n "$a" --dir "$WORK/apk" && continue
    echo "  $a: GitHub download failed, trying nightly.link"
    curl -fsSL --retry 3 --retry-delay 5 --retry-connrefused --retry-all-errors -o "$WORK/$a.zip" \
      "https://nightly.link/KernelSU-Next/KernelSU-Next/actions/runs/$run/$a.zip" || return 1
    unzip -oqq "$WORK/$a.zip" -d $WORK/apk || return 1
  done
}

from_nightly_link() {
  local a
  [ -n "${KSU_REF:-}" ] || return 1
  for a in manager manager-spoofed; do
    curl -fsSL --retry 3 --retry-delay 5 --retry-connrefused -o "$WORK/$a.zip" \
      "https://nightly.link/KernelSU-Next/KernelSU-Next/workflows/build-manager-ci/$KSU_REF/$a.zip" \
      || return 1
    unzip -oqq "$WORK/$a.zip" -d $WORK/apk || return 1
  done
}

from_upstream_release() {
  local url
  [ -n "${KSU_REF:-}" ] || return 1
  curl -fsSL --retry 3 --retry-delay 5 --retry-connrefused \
    --retry-all-errors -H "Authorization: Bearer $GH_TOKEN" \
    "https://api.github.com/repos/KernelSU-Next/KernelSU-Next/releases/tags/$KSU_REF" \
    > $WORK/release.json 2>/dev/null || return 1
  for url in $(jq -r '[.assets[].browser_download_url
                       | select(endswith("-release.apk"))] | .[]' $WORK/release.json); do
    curl -fsSL --retry 3 --retry-delay 5 --retry-connrefused \
      -o "$WORK/apk/$(basename "$url")" "$url" || return 1
  done
}

from_mirror() {
  gh release download "manager-$DRIVER_VER" --repo "$GITHUB_REPOSITORY" \
    --pattern '*.apk' --dir $WORK/apk 2>/dev/null
}

ok=false
for source in from_upstream_run from_nightly_link from_upstream_release from_mirror; do
  echo "::group::$source"
  fresh_workdir
  if "$source"; then
    if validate_pair $WORK/apk; then
      ok=true
      echo "::endgroup::"
      break
    fi
  else
    echo "  nothing to take from this source"
  fi
  echo "::endgroup::"
done

if [ "$ok" != true ]; then
  echo "::warning::no manager pair matching driver build $DRIVER_VER - shipping without the manager APKs. Cut a manager-$DRIVER_VER release, or rerun once upstream's build-manager-ci has caught up with ${KSU_REF:-the pinned ref}."
  exit 0
fi
mv "$WORK"/apk/*.apk "$OUT_DIR"/
ls -la "$OUT_DIR"
