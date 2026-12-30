#!/usr/bin/env bash
# Upload what one build left in cache-out/ to the cache releases. This job may write to the
# repo and the build may not, so nothing in here is unpacked or run, and only the names
# that belong to this one kernel and manager are taken.
set -euo pipefail
: "${KSU_TYPE:?}" "${MODEL:?}" "${OS_VERSION:?}" "${KERNEL:?}" "${GITHUB_REPOSITORY:?}"
here=$(cd "$(dirname "$0")" && pwd)
MAX=${MAX:-200000000}
# A release waits for this job. Ends before the step's own limit, so a half saved cache can still be removed.
export END=$(($(date +%s) + ${LIMIT:-540}))
model=${MODEL//./\\.} kernel="${KERNEL//./\\.}(\\.[0-9]+)?"

ensure_release() {
  local tag=$1 state try
  for try in 1 2 3; do
    state=$(gh release view "$tag" --repo "$GITHUB_REPOSITORY" --json isDraft --jq .isDraft 2>/dev/null) || state=missing
    case "$state" in
      false) return 0 ;;
      # A read-only build cannot see a draft.
      true) gh release edit "$tag" --repo "$GITHUB_REPOSITORY" --draft=false --prerelease --latest=false >/dev/null && return 0 ;;
      *) gh release create "$tag" --repo "$GITHUB_REPOSITORY" --prerelease --latest=false --title "$tag" --notes "Automated cache storage" >/dev/null && return 0 ;;
    esac
    sleep $((try * 10))
  done
  return 1
}

upload() {
  local try left
  for try in 1 2 3 4; do
    left=$((END - $(date +%s)))
    [ "$left" -gt 0 ] || return 1
    timeout "$((left < 420 ? left : 420))" gh release upload "$1" "$2" --clobber --repo "$GITHUB_REPOSITORY" && return 0
    [ $((END - $(date +%s))) -gt $((try * 5)) ] || return 1
    sleep $((try * 5))
  done
  return 1
}
export -f upload

# Delete every file of one cache, however it was split. Short limits: this also runs when the time is up.
drop() {
  local old
  { timeout 15 gh release view "$1" --repo "$GITHUB_REPOSITORY" --json assets --jq '.assets[].name' || true; } | while IFS= read -r old; do
    case "$old" in "$2" | "$2".part[a-z][a-z]) printf '%s\0' "$old" ;; esac
  done | xargs -0 -r -P5 -I{} timeout 10 gh release delete-asset "$1" {} --repo "$GITHUB_REPOSITORY" --yes || true
}

bad=0
shopt -s nullglob dotglob
for f in cache-out/*; do
  name=${f##*/}
  if [ -L "$f" ] || [ ! -f "$f" ]; then
    echo "::error::$name is not a plain file, refused"; bad=1; continue
  elif [[ "$name" =~ ^cache-${KSU_TYPE}-v4-${model}-${OS_VERSION}-${kernel}-[0-9a-f]{8}-[0-9a-f]{8}\.tzst$ ]]; then
    bucket=ccache-cache prefix="$KSU_TYPE-v4-$MODEL-$OS_VERSION-" keep=2
  elif [[ "$name" =~ ^cache-lto-v1-${KSU_TYPE}-${model}-${OS_VERSION}-${kernel}\.tzst$ ]]; then
    bucket=lto-cache prefix="lto-v1-$KSU_TYPE-$MODEL-$OS_VERSION-" keep=1
  else
    echo "::error::$name is not a cache of $MODEL ($KSU_TYPE), refused"; bad=1; continue
  fi
  echo "$bucket: $name ($(du -h "$f" | cut -f1))"
  ensure_release "$bucket" || { echo "::warning::no $bucket release, $name not saved"; continue; }
  [ $((END - $(date +%s))) -ge 60 ] || { echo "::warning::no time left, $name not saved, the stored one stays"; continue; }
  # A copy that was split differently would sit next to the new one.
  drop "$bucket" "$name"
  parts=("$f")
  if [ "$(stat -c%s "$f")" -gt "$MAX" ]; then
    split -b "$MAX" -a 2 "$f" "$f.part"
    parts=("$f".part??)
  fi
  # 5 parts at once: a slow connection holds up its own part only.
  if ! printf '%s\0' "${parts[@]}" | xargs -0 -P5 -I{} bash -c 'upload "$0" "$1"' "$bucket" {}; then
    drop "$bucket" "$name"
    echo "::warning::$name was not uploaded"
    continue
  fi
  key=${name#cache-}
  BUCKET=$bucket PREFIX=$prefix CURRENT=${key%.tzst} KEEP=$keep bash "$here/prune_cache.sh" || echo "::warning::old $bucket keys were not pruned"
done
exit "$bad"
