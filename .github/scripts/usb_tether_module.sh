#!/usr/bin/env bash
# Builds rndis_host.ko for the kernel in $COMMON_KERNEL_FOLDER and packs it as a KernelSU module.
# The stock CDC Ethernet code is compiled without RNDIS, so it turns every RNDIS device down, and
# some firmwares do not export it. The driver gets its own copy and imports from usbnet only.
# usage: usb_tether_module.sh OUT_ZIP
set -euo pipefail
: "${COMMON_KERNEL_FOLDER:?}" "${RUNNER_TEMP:?}" "${OP_MODEL:?}"
here=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
zip_out=$1
k=$COMMON_KERNEL_FOLDER out=$COMMON_KERNEL_FOLDER/out net=$COMMON_KERNEL_FOLDER/drivers/net
w=$RUNNER_TEMP/usb_tether_build mod=$RUNNER_TEMP/usb_tether_module
rm -rf "$w" "$mod"; mkdir -p "$w" "$mod"

cp "$net/usb/rndis_host.c" "$w/rndis.c"
grep -q check_add_overflow "$w/rndis.c" \
  || patch -s -F0 "$w/rndis.c" < "$here/../../patches/common/rndis_host_overflow.patch"
end='^\/\* Communications Device Class, Ethernet Control model'
grep -q "$end" "$net/usb/cdc_ether.c" || { echo "::error::cdc_ether.c layout changed"; exit 1; }
sed "/$end/,\$d" "$net/usb/cdc_ether.c" > "$w/cdc.c"
if grep -q usbnet_cdc_zte_rx_fixup "$w/rndis.c"; then
  sed -n '/^int usbnet_cdc_zte_rx_fixup(/,/^}/p' "$net/usb/cdc_ether.c" >> "$w/cdc.c"
fi
sed -i '/^EXPORT_SYMBOL/d' "$w/rndis.c" "$w/cdc.c"
cat > "$w/Kbuild" <<'EOF'
obj-m := rndis_host.o
rndis_host-y := rndis.o cdc.o
ccflags-y := -DCONFIG_USB_NET_RNDIS_HOST_MODULE=1
EOF

ld=(); if [ -x "$k/ld-wrapper" ]; then ld=(LD="$k/ld-wrapper" HOSTLD="$k/ld-wrapper"); fi
syms=()
if [ -s "$out/Module.symvers" ]; then
  have=$out/Module.symvers
else
  have=$out/vmlinux.symvers
  syms=(KBUILD_EXTRA_SYMBOLS="$have")
  make "${ld[@]}" -C "$k" O="$out" modules_prepare
fi
# On 6.1 and newer usbnet is a stock module. Compiling it here gives the symbol versions, it is not shipped.
if ! grep -q $'\tusbnet_probe\t' "$have"; then
  cp "$net/usb/usbnet.c" "$net/mii.c" "$w/"
  echo 'obj-m += usbnet.o mii.o' >> "$w/Kbuild"
fi
make "${ld[@]}" -C "$k" O="$out" M="$w" "${syms[@]}" modules
[ -f "$w/rndis_host.ko" ] || { echo "::error::rndis_host.ko was not produced"; exit 1; }
if llvm-nm "$w/rndis_host.ko" | grep -E ' U usbnet_(generic_)?cdc_| __ksymtab_'; then
  echo "::error::rndis_host.ko must not import from cdc_ether or export anything"; exit 1
fi
if ! grep -q $'\tusbnet_probe\tvmlinux\t' "$have"; then
  modprobe --dump-modversions "$w/rndis_host.ko" | python3 -I "$here/usbnet_versions.py" "$OP_MODEL"
fi
llvm-strip --strip-debug "$w/rndis_host.ko" -o "$mod/rndis_host.ko"

cat "$out/include/config/kernel.release" > "$mod/kernel.release"
[ -z "${OP_STOCK_RELEASE:-}" ] || printf '%s\n' "$OP_STOCK_RELEASE" > "$mod/kernel.release"
cat > "$mod/module.prop" <<'EOF'
id=usb_tether_host
name=Internet over USB
version=v1
versionCode=1
author=XxxY
description=[⏳ reboot] Internet from another Android phone or 4G stick over USB (RNDIS). Sharing this phone's own internet does not need it. This phone normally needs Android 15 or newer
EOF
cat > "$mod/customize.sh" <<'EOF'
ui_print "- Built for: $(cat "$MODPATH/kernel.release")"
ui_print "- Running:   $(uname -r)"
set_perm "$MODPATH/rndis_host.ko" 0 0 0644
EOF
cat > "$mod/service.sh" <<'EOF'
#!/system/bin/sh
MODDIR=${0%/*}
# Built in on 5.10 and 5.15, a stock module on newer kernels
if [ ! -d /sys/module/usbnet ]; then
  for m in mii usbnet; do
    ko=$(find /system_dlkm/lib/modules /vendor_dlkm/lib/modules -name $m.ko 2>/dev/null | head -n 1)
    [ -n "$ko" ] && insmod "$ko" 2>/dev/null
  done
fi
grep -q '^rndis_host ' /proc/modules || err=$(insmod "$MODDIR/rndis_host.ko" 2>&1)
# insmod only says "Invalid argument", the kernel log names the symbol
why=$(dmesg | sed -nE 's/.*rndis_host: (disagrees .*|Unknown symbol .* \(err -2\))/\1/p' | tail -n 1)
until [ "$(getprop sys.boot_completed)" = 1 ]; do sleep 2; done
if grep -q '^rndis_host ' /proc/modules; then st="✅"
elif [ "${why#Unknown symbol usbnet_}" != "$why" ]; then st="❌ not loaded, this phone's usbnet.ko is missing or did not load. Nothing else is affected"
else st="❌ not loaded, made for another kernel. Nothing else is affected: ${why:-$err}"; fi
st=$(printf %s "$st" | tr '\n|&\\]' '     ')
sed -i "s|^description=\[[^]]*\]|description=[$st]|" "$MODDIR/module.prop"
EOF
mkdir -p "$(dirname "$zip_out")"
rm -f "$zip_out"
(cd "$mod" && zip -qr9 "$zip_out" .)
echo "✅ $(basename "$zip_out") ($(stat -c%s "$zip_out") bytes)"
