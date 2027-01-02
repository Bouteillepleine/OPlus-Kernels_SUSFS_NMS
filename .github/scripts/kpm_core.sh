#!/usr/bin/env bash
# Builds the KPM host pinned in .github/pins-kpm.json with our fixes, kernel_patches/kpm/core.
# Puts kpimg (the part in the kernel) and kptools (adds it to an Image) in OUT.
# usage: kpm_core.sh PATCHES OUT
set -euo pipefail
patches=$(realpath "$1") out=$(realpath -m "$2")
pin="$(dirname "${BASH_SOURCE[0]}")/../pins-kpm.json"
ref=$(jq -er .core.ref "$pin") sha=$(jq -er .core.sha "$pin")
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

bash "$(dirname "${BASH_SOURCE[0]}")/kpm_source.sh" KPatch-Next-EXP "$sha" "$patches/kpm/core" "$w/src"
have=$(awk '{ v = v s $3; s = "." } END { print v }' "$w/src/version")
[ "$have" = "$ref" ] || { echo "::error::KPM: $sha is version $have, the pin says $ref"; exit 1; }

# Ubuntu's GCC adds stack checks and calls that a payload without libc cannot have.
unset CFLAGS CPPFLAGS LDFLAGS MAKEFLAGS
export CCACHE_DISABLE=1
export TARGET_COMPILE=aarch64-linux-gnu-
cc="aarch64-linux-gnu-gcc -fno-stack-protector -fno-pie -mno-outline-atomics -fno-asynchronous-unwind-tables"
{ make -C "$w/src/kernel" hdr ANDROID=1 && make -C "$w/src/kernel" kpimg ANDROID=1 CC="$cc" -j"$(nproc)" &&
  make -C "$w/src/tools" CC=gcc -j"$(nproc)"; } > "$w/make.log" 2>&1 || { tail -n 40 "$w/make.log"; echo "::error::KPM: KPatch-Next-EXP did not build"; exit 1; }
mkdir -p "$out"
cp "$w/src/kernel/kpimg" "$w/src/tools/kptools" "$out/"
echo "KPM: built KPatch-Next-EXP $ref with our fixes"
