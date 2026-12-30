#!/usr/bin/env bash
# Builds the AmneziaWG module pinned in .github/pins.json against the kernel just built
# and packs it as a KernelSU module.
set -euo pipefail
here="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
sha="$(jq -r '.amneziawg.sha' "$here/pins.json")"
[[ "$sha" =~ ^[0-9a-f]{40}$ ]] || { echo "::error::.github/pins.json amneziawg.sha is not a commit sha"; exit 1; }
src="$RUNNER_TEMP/amneziawg_src"
rm -rf "$src"
git init -q "$src"
for i in 1 2 3; do
  git -C "$src" fetch -q --depth 1 https://github.com/amnezia-vpn/amneziawg-linux-kernel-module.git "$sha" && break
  [ "$i" -lt 3 ] || { echo "::error::could not fetch AmneziaWG $sha"; exit 1; }
  sleep $((i * 5))
done
git -C "$src" checkout -q "$sha"
for p in "$here"/../patches/amneziawg/*.patch; do
  patch -p1 -F0 --no-backup-if-mismatch -d "$src" < "$p"
done
ver="$(sed -nE 's/^#define WIREGUARD_VERSION "([0-9.]+-?[0-9]*)"$/\1/p' "$src/src/version.h")"
code="$(sed -nE 's/^[0-9]+\.[0-9]+\.([0-9]{8})(-.*)?$/\1/p' <<< "$ver")"
[ -n "$code" ] || { echo "::error::cannot read the AmneziaWG version"; exit 1; }

export LLVM=1 LLVM_IAS=1 ARCH=arm64 SUBARCH=arm64 CROSS_COMPILE=aarch64-linux-gnu-
export AR=llvm-ar NM=llvm-nm OBJCOPY=llvm-objcopy OBJDUMP=llvm-objdump STRIP=llvm-strip
export PAHOLE="$KERNEL_PLATFORM_FOLDER/prebuilts/kernel-build-tools/linux-x86/bin/pahole"
out="$COMMON_KERNEL_FOLDER/out"
kmake() { make LD="$COMMON_KERNEL_FOLDER/ld-wrapper" HOSTLD="$COMMON_KERNEL_FOLDER/ld-wrapper" -C "$COMMON_KERNEL_FOLDER" O="$out" "$@"; }
if [ -s "$out/Module.symvers" ]; then
  kmake M="$src/src" modules
else
  kmake modules_prepare
  kmake M="$src/src" KBUILD_EXTRA_SYMBOLS="$out/vmlinux.symvers" modules
fi
ko="$src/src/amneziawg.ko"
[ -f "$ko" ] || { echo "::error::amneziawg.ko was not produced"; exit 1; }
llvm-strip --strip-debug "$ko"

mod="$RUNNER_TEMP/amneziawg_module"
rm -rf "$mod"; mkdir -p "$mod"
cp "$ko" "$mod/"
printf '%s\n' "${OP_STOCK_RELEASE:-$(cat "$out/include/config/kernel.release")}" > "$mod/kernel.release"
# The app installs its own tools module as "amneziawg", so this one needs another id.
cat > "$mod/module.prop" <<EOF
id=amneziawg_lkm
name=AmneziaWG kernel module
version=v$ver
versionCode=$code
author=XxxY
description=[AmneziaWG: ⏳ reboot] Kernel mode for the AmneziaWG app 3.1 or newer
EOF
cat > "$mod/customize.sh" <<'EOF'
ui_print "- Built for: $(cat "$MODPATH/kernel.release")"
ui_print "- Running:   $(uname -r)"
ui_print "- After the reboot, turn on the kernel module in the app's settings"
set_perm "$MODPATH/amneziawg.ko" 0 0 0644
EOF
cat > "$mod/service.sh" <<'EOF'
#!/system/bin/sh
MODDIR=${0%/*}
grep -q '^amneziawg ' /proc/modules || err=$(insmod "$MODDIR/amneziawg.ko" 2>&1 | tr '\n|&\\' '    ')
until [ "$(getprop sys.boot_completed)" = 1 ]; do sleep 2; done
if grep -q '^amneziawg ' /proc/modules; then st="✅"
else st="❌ not loaded: ${err:-unknown error}"; fi
sed -i "s|^description=.*|description=[AmneziaWG: $st] Kernel mode for the AmneziaWG app 3.1 or newer|" "$MODDIR/module.prop"
EOF

zip="AmneziaWG_${OP_MODEL}_${ANDROID_VER}-${KERNEL_VER}.zip"
mkdir -p "$GITHUB_WORKSPACE/amneziawg_out"
rm -f "$GITHUB_WORKSPACE/amneziawg_out/$zip"
(cd "$mod" && zip -qr9 "$GITHUB_WORKSPACE/amneziawg_out/$zip" .)
echo "AWG_ZIP=$zip" >> "$GITHUB_ENV"
modinfo "$ko" 2>/dev/null | grep -E '^(version|vermagic|depends)' || true
echo "✅ $zip ($(stat -c%s "$GITHUB_WORKSPACE/amneziawg_out/$zip") bytes)"
