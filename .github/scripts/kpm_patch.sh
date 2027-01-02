#!/usr/bin/env bash
# Adds KPM to a built Image, in place. Its module finds it at boot, so nobody has to patch
# the kernel on the phone.
# usage: kpm_patch.sh IMAGE PATCHES
set -euo pipefail
img=$(realpath "$1") patches=$(realpath "$2")
w=$(mktemp -d)
trap 'rm -rf "$w"' EXIT

bash "$(dirname "${BASH_SOURCE[0]}")/kpm_core.sh" "$patches" "$w"
"$w/kptools" -p -i "$img" -k "$w/kpimg" -o "$w/Image" > "$w/patch.log" 2>&1 ||
  { tail -n 40 "$w/patch.log"; echo "::error::KPM: this kernel cannot be patched"; exit 1; }
grep -aq KP2026 "$w/Image" || { echo "::error::KPM: the patched kernel has no KPM mark"; exit 1; }
cat "$w/Image" > "$img"
echo "KPM: it is in the kernel"
