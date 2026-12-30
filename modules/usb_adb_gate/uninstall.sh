#!/system/bin/sh
DATA=/data/adb/usb_adb_gate
[ -e "$DATA/was_on" ] || { rm -rf "$DATA"; exit; }
(
  until [ "$(getprop sys.boot_completed)" = 1 ]; do sleep 2; done
  settings put global adb_enabled 1
  rm -rf "$DATA"
) &
