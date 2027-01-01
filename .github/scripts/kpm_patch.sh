#!/usr/bin/env bash
# Adds the KPM host pinned in .github/pins-kpm.json to a built Image, in place. Its module
# finds it at boot, so nobody has to patch the kernel on the phone.
# usage: kpm_patch.sh IMAGE
set -euo pipefail
img=$(realpath "$1")
ref=$(jq -er .core.ref "$(dirname "${BASH_SOURCE[0]}")/../pins-kpm.json")
sha=$(jq -er .core.sha "$(dirname "${BASH_SOURCE[0]}")/../pins-kpm.json")
w=$(mktemp -d)
trap 'rm -rf "$w"' EXIT

if ! command -v aarch64-linux-gnu-gcc > /dev/null || [ ! -e /usr/include/zlib.h ]; then
  for try in 1 2 3; do
    if sudo DEBIAN_FRONTEND=noninteractive timeout 300 apt-get install -y -qq --no-install-recommends gcc-aarch64-linux-gnu zlib1g-dev; then break; fi
    if [ "$try" = 3 ]; then echo "::error::KPM: the compiler could not be installed"; exit 1; fi
    sleep 10
    sudo timeout 300 apt-get update -qq || true
  done
fi

git init -q "$w/src"
for try in 1 2 3; do
  if git -C "$w/src" fetch -q --depth 1 https://github.com/741afb7/KPatch-Next-EXP "$sha"; then break; fi
  if [ "$try" = 3 ]; then echo "::error::KPM: could not fetch KPatch-Next-EXP $sha"; exit 1; fi
  sleep 15
done
git -C "$w/src" checkout -q FETCH_HEAD
have=$(awk '{ v = v s $3; s = "." } END { print v }' "$w/src/version")
[ "$have" = "$ref" ] || { echo "::error::KPM: $sha is version $have, the pin says $ref"; exit 1; }

# Ubuntu's GCC adds stack checks and calls that a payload without libc cannot have.
unset CFLAGS CPPFLAGS LDFLAGS MAKEFLAGS
export CCACHE_DISABLE=1
export TARGET_COMPILE=aarch64-linux-gnu-
cc="aarch64-linux-gnu-gcc -fno-stack-protector -fno-pie -mno-outline-atomics -fno-asynchronous-unwind-tables"
{ make -C "$w/src/kernel" hdr ANDROID=1 && make -C "$w/src/kernel" kpimg ANDROID=1 CC="$cc" -j"$(nproc)" &&
  make -C "$w/src/tools" CC=gcc -j"$(nproc)"; } > "$w/make.log" 2>&1 || { tail -n 40 "$w/make.log"; echo "::error::KPM: KPatch-Next-EXP did not build"; exit 1; }

"$w/src/tools/kptools" -p -i "$img" -k "$w/src/kernel/kpimg" -o "$w/Image" > "$w/patch.log" 2>&1 ||
  { tail -n 40 "$w/patch.log"; echo "::error::KPM: this kernel cannot be patched"; exit 1; }
grep -aq KP2026 "$w/Image" || { echo "::error::KPM: the patched kernel has no KPM mark"; exit 1; }
cat "$w/Image" > "$img"
echo "KPM: KPatch-Next-EXP $ref is in the kernel"
