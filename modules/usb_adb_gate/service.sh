#!/system/bin/sh
MODDIR=${0%/*}
export MODDIR
say() { sed -i "s|^description=\[[^]]*\]|description=[$1]|" "$MODDIR/module.prop"; }

until [ "$(getprop sys.boot_completed)" = 1 ]; do sleep 2; done
say "✅"
tries=0
while :; do
  UDC=/sys/class/udc/$(getprop sys.usb.controller)
  [ -e "$UDC/state" ] || for UDC in /sys/class/udc/*; do break; done
  id=$(ls -di "$UDC/state" 2>/dev/null)
  if [ -n "$id" ]; then
    export UDC
    tries=
    /system/bin/inotifyd "$MODDIR/gate.sh" "$UDC/state:c" "$MODDIR:nd" &
    # First check, once inotifyd listens
    sleep 2; touch "$MODDIR/start"; rm -f "$MODDIR/start"
    # The controller can be replaced, for example after the phone was a USB host. inotifyd may never hear of it.
    while sleep 60; kill -0 $! 2>/dev/null && [ "$(ls -di "$UDC/state" 2>/dev/null)" = "$id" ]; do :; done
    kill $! 2>/dev/null
  elif [ -n "$tries" ] && [ "$((tries += 1))" -gt 30 ]; then
    say "❌ no USB controller found, nothing is changed"
    exit
  fi
  sleep 10
done
