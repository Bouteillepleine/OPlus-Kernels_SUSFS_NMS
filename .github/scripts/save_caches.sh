#!/usr/bin/env bash
# Upload what one build left in cache-out/ to the cache releases. This job may write to the
# repo and the build may not, so nothing in here is unpacked or run, and only the names
# that belong to this one kernel and manager are taken.
set -euo pipefail
: "${KSU_TYPE:?}" "${MODEL:?}" "${OS_VERSION:?}" "${KERNEL:?}" "${GITHUB_REPOSITORY:?}"
here=$(cd "$(dirname "$0")" && pwd)
MAX=${MAX:-1500000000}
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
  local try
  for try in 1 2 3 4; do
    timeout 5m gh release upload "$1" "$2" --clobber --repo "$GITHUB_REPOSITORY" && return 0
    sleep $((try * 15))
  done
  return 1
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
  # A copy that was split differently would sit next to the new one.
  { gh release view "$bucket" --repo "$GITHUB_REPOSITORY" --json assets --jq '.assets[].name' || true; } | while IFS= read -r old; do
    case "$old" in "$name" | "$name".part[a-z][a-z]) gh release delete-asset "$bucket" "$old" --repo "$GITHUB_REPOSITORY" --yes </dev/null || true ;; esac
  done
  parts=("$f")
  if [ "$(stat -c%s "$f")" -gt "$MAX" ]; then
    split -b "$MAX" -a 2 "$f" "$f.part"
    parts=("$f".part??)
  fi
  saved=true
  for p in "${parts[@]}"; do upload "$bucket" "$p" || { saved=false; break; }; done
  if [ "$saved" = false ]; then echo "::warning::$name was not uploaded"; continue; fi
  key=${name#cache-}
  BUCKET=$bucket PREFIX=$prefix CURRENT=${key%.tzst} KEEP=$keep bash "$here/prune_cache.sh" || echo "::warning::old $bucket keys were not pruned"
done
exit "$bad"
