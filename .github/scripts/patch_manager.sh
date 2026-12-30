#!/usr/bin/env bash
# Usage: patch_manager.sh <manager checkout> <name>...
# Applies patches/managers/<name>.patch to the root manager. Stops the build when one no longer fits.
set -euo pipefail
dir="$(cd "$(dirname "${BASH_SOURCE[0]}")/../../patches/managers" && pwd)"
cd "$1"; shift
for name; do
  p="$dir/$name.patch"
  [ -f "$p" ] || { echo "::error::patches/managers/$name.patch is missing"; exit 1; }
  if patch -p1 -l -R -f -s -F0 --dry-run < "$p" >/dev/null 2>&1; then
    echo "$name: already present"
  elif patch -p1 -l -f -F0 --no-backup-if-mismatch < "$p"; then
    echo "$name: applied"
  else
    echo "::error::$name.patch no longer applies to this manager version. Refresh it, or drop it if upstream fixed the problem."
    exit 1
  fi
done
