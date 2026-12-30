#!/system/bin/sh
# Run by inotifyd, one at a time: gate.sh EVENTS FILE [NAME]
DATA=/data/adb/usb_adb_gate

case "$1:$2:$3" in
  n:"$MODDIR":start | [nd]:"$MODDIR":disable | [nd]:"$MODDIR":remove) ;;
  x:* | *:"$MODDIR":*) exit ;;
esac

# "settings" can fail while the phone is busy
turn_on() {
  [ -e "$DATA/was_on" ] || return
  for _ in 1 2 3 4 5 6 7 8 9 10; do
    settings put global adb_enabled 1 && rm -f "$DATA/was_on" && cut -d. -f1 /proc/uptime > "$DATA/turned_on" && return
    sleep 2
  done
}

# A charger never configures the phone. It can suspend it, but then no speed was agreed on.
on_pc() {
  case "$(cat "$UDC/state" 2>/dev/null)" in
    configured) return 0 ;;
    suspended) [ "$(cat "$UDC/current_speed")" != UNKNOWN ] ;;
    *) return 1 ;;
  esac
}

cable_in() {
  for p in /sys/class/power_supply/*; do
    case "$(cat "$p/type" 2>/dev/null)" in USB*) [ "$(cat "$p/online" 2>/dev/null)" = 1 ] && return 0 ;; esac
  done
  return 1
}

# The state jumps while a cable goes in or a USB mode changes: 2 s without a change for on, 10 s for off
last="" n=0
while :; do
  # Turned on by hand meanwhile: from here on it is the user's choice again
  [ "$(settings get global adb_enabled)" = 1 ] && rm -f "$DATA/was_on"
  # The module was switched off or removed
  if [ -e "$MODDIR/disable" ] || [ -e "$MODDIR/remove" ]; then turn_on; exit; fi
  # Unplugged by hand: not a PC that lost the phone
  cable_in || rm -f "$DATA/turned_on" "$DATA/lost"
  on_pc && now=on || now=off
  [ "$now" = "$last" ] || { last=$now n=0; }
  case "$now" in on) [ "$n" -ge 2 ] && break ;; off) [ "$n" -ge 10 ] && break ;; esac
  n=$((n + 1))
  sleep 1
done

mkdir -p "$DATA"
if [ "$now" = on ]; then
  turn_on
elif [ "$(settings get global adb_enabled)" = 1 ]; then
  since=$(($(cut -d. -f1 /proc/uptime) - $(cat "$DATA/turned_on" 2>/dev/null || echo -60)))
  if [ "$since" -ge 0 ] && [ "$since" -lt 60 ]; then
    # Turning it on made the PC lose the phone, twice in a row: leave it on until the cable is out
    if [ -e "$DATA/lost" ]; then
      while cable_in && [ ! -e "$MODDIR/disable" ] && [ ! -e "$MODDIR/remove" ]; do sleep 2; done
      exec "$0" "$@"
    fi
    # Only a new turn_on can count as the second time
    mv "$DATA/turned_on" "$DATA/lost"
  fi
  touch "$DATA/was_on"
  settings put global adb_enabled 0 || rm -f "$DATA/was_on"
fi
