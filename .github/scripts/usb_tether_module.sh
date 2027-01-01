#!/usr/bin/env bash
# Builds rndis_host.ko, ch341.ko and cp210x.ko for the kernel in $COMMON_KERNEL_FOLDER and packs
# them as a KernelSU module.
# The stock CDC Ethernet code is compiled without RNDIS, so it turns every RNDIS device down, and
# some firmwares do not export it. The driver gets its own copy and imports from usbnet only.
# usage: usb_tether_module.sh OUT_ZIP
set -euo pipefail
: "${COMMON_KERNEL_FOLDER:?}" "${RUNNER_TEMP:?}" "${OP_MODEL:?}"
here=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
zip_out=$1
k=$COMMON_KERNEL_FOLDER out=$COMMON_KERNEL_FOLDER/out net=$COMMON_KERNEL_FOLDER/drivers/net
serial=$COMMON_KERNEL_FOLDER/drivers/usb/serial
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

# Without it 6.12 gives the serial drivers versions that the stock usbserial.ko does not have.
export KBUILD_GENDWARFKSYMS_STABLE=1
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
# usbserial is a stock module on 6.1 and newer. Older kernels have none, there it is shipped.
cp "$serial"/{ch341,cp210x,usb-serial,generic,bus}.c "$w/"
cat >> "$w/Kbuild" <<'EOF'
obj-m += usbserial.o ch341.o cp210x.o
usbserial-y := usb-serial.o generic.o bus.o
EOF
make "${ld[@]}" -C "$k" O="$out" M="$w" "${syms[@]}" modules
for m in rndis_host ch341 cp210x; do
  [ -f "$w/$m.ko" ] || { echo "::error::$m.ko was not produced"; exit 1; }
done
if llvm-nm "$w/rndis_host.ko" | grep -E ' U usbnet_(generic_)?cdc_| __ksymtab_'; then
  echo "::error::rndis_host.ko must not import from cdc_ether or export anything"; exit 1
fi
if ! grep -q $'\tusbnet_probe\tvmlinux\t' "$have"; then
  modprobe --dump-modversions "$w/rndis_host.ko" | python3 -I "$here/usb_versions.py" "$OP_MODEL" usbnet
fi
ship=(rndis_host ch341 cp210x)
if grep -q '^CONFIG_USB_SERIAL=m' "$out/.config"; then
  for m in ch341 cp210x; do
    modprobe --dump-modversions "$w/$m.ko" | python3 -I "$here/usb_versions.py" "$OP_MODEL" usbserial
  done
else
  ship+=(usbserial)
fi
for m in "${ship[@]}"; do llvm-strip --strip-debug "$w/$m.ko" -o "$mod/$m.ko"; done

cat "$out/include/config/kernel.release" > "$mod/kernel.release"
[ -z "${OP_STOCK_RELEASE:-}" ] || printf '%s\n' "$OP_STOCK_RELEASE" > "$mod/kernel.release"
cat > "$mod/module.prop" <<'EOF'
id=usb_tether_host
name=USB internet and serial
version=v2
versionCode=2
author=XxxY
description=[⏳ reboot] Internet from another Android phone or 4G stick over USB (RNDIS), normally needs Android 15 or newer. CH341 and CP210x serial adapters as /dev/ttyUSB0, for root
EOF
cat > "$mod/customize.sh" <<'EOF'
ui_print "- Built for: $(cat "$MODPATH/kernel.release")"
ui_print "- Running:   $(uname -r)"
for f in "$MODPATH"/*.ko; do set_perm "$f" 0 0 0644; done
EOF
cat > "$mod/service.sh" <<'EOF'
#!/system/bin/sh
MODDIR=${0%/*}
stock() {
  ko=$(find /system_dlkm/lib/modules /vendor_dlkm/lib/modules -name $1.ko 2>/dev/null | head -n 1)
  [ -n "$ko" ] && insmod "$ko" 2>/dev/null
}
# Built in on 5.10 and 5.15, a stock module on newer kernels
[ -d /sys/module/usbnet ] || { stock mii; stock usbnet; }
grep -q '^rndis_host ' /proc/modules || err=$(insmod "$MODDIR/rndis_host.ko" 2>&1)
# insmod only says "Invalid argument", the kernel log names the symbol
why=$(dmesg | sed -nE 's/.*rndis_host: (disagrees .*|Unknown symbol .* \(err -2\))/\1/p' | tail -n 1)
if [ ! -d /sys/module/usbserial ]; then
  if [ -f "$MODDIR/usbserial.ko" ]; then insmod "$MODDIR/usbserial.ko" 2>/dev/null; else stock usbserial; fi
fi
ser=
for m in ch341 cp210x; do
  [ -d /sys/module/$m ] || insmod "$MODDIR/$m.ko" 2>/dev/null || ser="$ser $m"
done
until [ "$(getprop sys.boot_completed)" = 1 ]; do sleep 2; done
if grep -q '^rndis_host ' /proc/modules; then st="✅ internet"
elif [ "${why#Unknown symbol usbnet_}" != "$why" ]; then st="❌ internet not loaded, this phone's usbnet.ko is missing or did not load. Nothing else is affected"
else st="❌ internet not loaded, made for another kernel. Nothing else is affected: ${why:-$err}"; fi
if [ -z "$ser" ]; then st="$st, ✅ serial"; else st="$st, ❌ serial not loaded:$ser"; fi
st=$(printf %s "$st" | tr '\n|&\\]' '     ')
sed -i "s|^description=\[[^]]*\]|description=[$st]|" "$MODDIR/module.prop"
EOF
mkdir -p "$(dirname "$zip_out")"
rm -f "$zip_out"
(cd "$mod" && zip -qr9 "$zip_out" .)
echo "✅ $(basename "$zip_out") ($(stat -c%s "$zip_out") bytes)"
