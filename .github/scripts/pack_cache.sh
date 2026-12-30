#!/usr/bin/env bash
# Pack a cache folder into cache-out/, where the save job picks it up.
# usage: pack_cache.sh FOLDER KEY ZSTD_LEVEL
set -euo pipefail
dir=$1 name="cache-$2.tzst"
cd "${GITHUB_WORKSPACE:?}"
[ -d "$dir" ] && [ -n "$(find "$dir" -type f -print -quit)" ] || { echo "$dir is empty, nothing to save"; exit 0; }
mkdir -p cache-out
# A full disk here must not fail a kernel that is already built.
if ! tar --posix -h -I "zstd -T0 -$3" -cf "cache-out/$name" -C "$dir" .; then
  echo "::warning::Could not pack $name. Cache save skipped."
  rm -f "cache-out/${name:?}"
  exit 0
fi
echo "CACHE_PACKED=true" >> "$GITHUB_ENV"
echo "packed $name ($(du -h "cache-out/$name" | cut -f1))"
