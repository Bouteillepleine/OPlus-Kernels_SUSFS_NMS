#!/system/bin/sh
DATA=/data/adb/usb_adb_gate
[ -e "$DATA/was_on" ] || { rm -rf "$DATA"; exit; }
(
  until [ "$(getprop sys.boot_completed)" = 1 ]; do sleep 2; done
  # Nobody tries again after this
  n=0
  until settings put global adb_enabled 1; do
    [ "$((n += 1))" -lt 60 ] || exit
    sleep 2
  done
  rm -rf "$DATA"
) &
