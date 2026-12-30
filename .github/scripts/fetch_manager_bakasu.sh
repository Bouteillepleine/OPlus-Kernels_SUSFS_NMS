#!/usr/bin/env bash
set -euo pipefail

UPSTREAM="${UPSTREAM:-Baka-SU/BakaSU}"
OUT_DIR="${OUT_DIR:-managers}"
DRIVER_VER="${DRIVER_VER:-$(bash "$(dirname "${BASH_SOURCE[0]}")/driver_build.sh")}"
[ -n "$DRIVER_VER" ] || { echo "::warning::the ${ZIP_TAG:-} AK3 zips do not agree on one driver build; not attaching a manager"; exit 0; }
BASE_VERSION="${BASE_VERSION:-$(sed -n 's/^ *BAKASU_BASE_VERSION=\([0-9]*\)$/\1/p' "$(dirname "${BASH_SOURCE[0]}")/../actions/build-kernel/action.yml" | head -n1)}"

for v in UPSTREAM DRIVER_VER BASE_VERSION OUT_DIR GH_TOKEN GITHUB_ENV; do
  [ -n "${!v:-}" ] || { echo "::error::fetch_manager: $v is not set"; exit 1; }
done

mkdir -p "$OUT_DIR"
want=$((DRIVER_VER - BASE_VERSION))
if [ "$want" -le 0 ]; then
  echo "::warning::driver build $DRIVER_VER is not above the base $BASE_VERSION; not attaching a manager"
  exit 0
fi

count_of() {
  curl -fsSI -H "Authorization: Bearer $GH_TOKEN" "https://api.github.com/repos/$UPSTREAM/commits?sha=$1&per_page=1" \
    | tr -d '\r' | sed -n 's/^[Ll]ink:.*page=\([0-9]*\)>; rel="last".*/\1/p'
}

run_id="" run_sha="" run_count=0
while read -r id sha; do
  c="$(count_of "$sha" || true)"
  [[ "$c" =~ ^[0-9]+$ ]] || continue
  if [ "$c" -le "$want" ] && [ "$c" -gt "$run_count" ]; then
    run_id="$id" run_sha="$sha" run_count="$c"
    [ "$c" -eq "$want" ] && break
  fi
done < <(gh run list -R "$UPSTREAM" -w 'Build Manager' -b main -s success -L 40 --json databaseId,headSha,event \
  -q '.[] | select(.event != "pull_request") | "\(.databaseId) \(.headSha)"')

if [ -z "$run_id" ]; then
  echo "::warning::no successful Build Manager run on $UPSTREAM main at or before driver build $DRIVER_VER; not attaching a manager"
  exit 0
fi
echo "manager run $run_id at ${run_sha:0:8} (commit count $run_count, driver count $want)"

dl="$(mktemp -d)"

# One artifact at a time: with a single -n, gh extracts flat into --dir instead
# of creating a per-artifact subdirectory, so name the subdirectory ourselves
# and the layout is the same however many we end up taking.
fetch_artifact() {
  local name="$1" aid
  mkdir -p "$dl/$name"
  gh run download "$run_id" -R "$UPSTREAM" -n "$name" --dir "$dl/$name" 2>/dev/null && return 0
  aid="$(gh api "repos/$UPSTREAM/actions/runs/$run_id/artifacts" \
         -q ".artifacts[] | select(.name == \"$name\" and (.expired | not)) | .id" 2>/dev/null | head -n1 || true)"
  if [ -z "$aid" ]; then
    echo "run $run_id has no unexpired artifact named $name"
    return 1
  fi
  echo "artifact $name is not reachable with this token; taking it through nightly.link"
  curl -fsSL --retry 3 --retry-delay 5 "https://nightly.link/$UPSTREAM/actions/artifacts/$aid.zip" -o "$dl/$name.zip" || return 1
  unzip -qo "$dl/$name.zip" -d "$dl/$name"
}

# Never let a missing directory take the step down: find exits 1 on one, and
# under `set -e` that killed the whole release job once upstream stopped
# shipping the spoofed artifact.
arm64_apk_in() {
  [ -d "$1" ] || return 0
  find "$1" -name '*-arm64-v8a-release.apk' | head -n1
}

fetch_artifact Manager-release || true
normal="$(arm64_apk_in "$dl/Manager-release")"
if [ -z "$normal" ]; then
  echo "::warning::run $run_id carries no arm64-v8a manager APK; not attaching a manager"
  find "$dl" -name '*.apk' || true
  exit 0
fi

# BakaSU's own certificate, the one its driver trusts (kernel/manager/manager_sign.h).
if ! python3 -I "$(dirname "${BASH_SOURCE[0]}")/apk_signer_digest.py" "$normal" \
     d3469712b6214462764a1d8d3e5cbe1d6819a0b629791b9f4101867821f1df64; then
  echo "::warning::$(basename "$normal") is not signed by BakaSU; not attaching a manager"
  exit 0
fi

# Only the plain manager: Baka-SU/BakaSU 01c11c7 (2026-10-31) dropped the
# spoofed build, and only KernelSU Next ships one.

build="$(basename "$normal" | sed -nE 's/.*_([0-9]+)-arm64-v8a-release\.apk$/\1/p')"
[[ "$build" =~ ^[0-9]+$ ]] || build=$((run_count + BASE_VERSION))
if [ "$build" -ne $((run_count + BASE_VERSION)) ]; then
  echo "::warning::manager APK says build $build but its commit count gives $((run_count + BASE_VERSION))"
fi

aapt="$(command -v aapt || true)"
[ -n "$aapt" ] || aapt="$(find "${ANDROID_HOME:-/usr/local/lib/android/sdk}/build-tools" -name aapt 2>/dev/null | sort -V | tail -n1 || true)"
pkg_of() {
  [ -n "$aapt" ] || return 0
  "$aapt" dump badging "$1" 2>/dev/null | sed -n "s/^package: name='\([^']*\)'.*/\1/p" | head -n1 || true
}
normal_pkg="$(pkg_of "$normal")"

cp "$normal" "$OUT_DIR/BakaSU_${build}_normal.apk"

note=""
if [ "$build" -ne "$DRIVER_VER" ]; then
  note=" (the kernels report $DRIVER_VER; the commits in between did not touch the manager, so upstream did not rebuild it)"
fi

{
  echo "MGR_BUILD=$build"
  echo "MGR_RUN=$run_id"
  echo "MGR_SHA=$run_sha"
  echo "MGR_NORMAL=BakaSU_${build}_normal.apk"
  echo "MGR_NORMAL_PKG=$normal_pkg"
  echo "MGR_NOTE=$note"
} >> "$GITHUB_ENV"

echo "attached BakaSU manager $build from run $run_id: ${normal_pkg:-?}"
ls -la "$OUT_DIR"
