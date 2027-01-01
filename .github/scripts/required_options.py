#!/usr/bin/env python3
"""Fail when Kconfig dropped an option that a feature of this config needs.

olddefconfig drops an option with an unmet dependency without a word, so the kernel
would build and ship without the feature the release notes list.

usage: required_options.py KERNEL_CONFIG   (features come from the OP_* environment)
Exit 0 when every option is on, 3 when one is not, 2 when the config cannot be read.
"""
import os
import sys

ALWAYS = "NET_SCH_FQ NET_SCH_FQ_CODEL NET_SCH_CAKE TMPFS_XATTR TMPFS_POSIX_ACL NETFILTER_XT_MATCH_CONNBYTES"
STOCK_DATA = "F2FS_FS_DEDUP F2FS_FS_COMPRESSION_FIXED_OUTPUT"  # without them stock /data is unreadable
STOCK_DATA_KERNELS = ("5.10", "5.15", "6.1")
STOCK_XBOX = "JOYSTICK_XPAD_FF JOYSTICK_XPAD_LEDS"  # on in 5.10 without the controllers setting
TWEAKS = {"5.10": "RCU_EXP_KTHREAD BLOCKIO_UX_OPT", "5.15": "RCU_EXP_KTHREAD BLOCKIO_UX_OPT", "6.1": "RCU_EXP_KTHREAD BLOCKIO_UX_OPT",
          "6.6": "PM_USERSPACE_AUTOSLEEP", "6.12": "PM_USERSPACE_AUTOSLEEP"}
CONTROLLERS_NEWER = {"6.1": "NINTENDO_FF", "6.6": "NINTENDO_FF HID_GOOGLE_STADIA_FF", "6.12": "NINTENDO_FF HID_GOOGLE_STADIA_FF"}
FEATURES = {
    "OP_BBR": ("BBR", "TCP_CONG_ADVANCED TCP_CONG_BBR"),
    "OP_BBR3": ("BBRv3", "TCP_CONG_ADVANCED TCP_CONG_BBR3"),
    "OP_BBG": ("BBG", "BBG"),
    "OP_NTSYNC": ("NTSync", "NTSYNC"),
    "OP_CONTROLLERS": ("controllers",
                       "JOYSTICK_XPAD_FF JOYSTICK_XPAD_LEDS LOGITECH_FF LOGIRUMBLEPAD2_FF LOGIG940_FF LOGIWHEELS_FF "
                       "NINTENDO_SWITCH2_USB"),
    "OP_NTFS": ("NTFS", "NTFS3_FS NTFS3_LZX_XPRESS"),
    "OP_TTL": ("TTL", "IP_NF_TARGET_TTL IP6_NF_TARGET_HL IP6_NF_MATCH_HL"),
    "OP_IP_SET": ("IP_SET and IPv6 NAT",
                  "IP_SET IP_SET_BITMAP_IP IP_SET_BITMAP_IPMAC IP_SET_BITMAP_PORT IP_SET_HASH_IP "
                  "IP_SET_HASH_IPMARK IP_SET_HASH_IPPORT IP_SET_HASH_IPPORTIP IP_SET_HASH_IPPORTNET "
                  "IP_SET_HASH_IPMAC IP_SET_HASH_MAC IP_SET_HASH_NETPORTNET IP_SET_HASH_NET "
                  "IP_SET_HASH_NETNET IP_SET_HASH_NETPORT IP_SET_HASH_NETIFACE IP_SET_LIST_SET "
                  "NETFILTER_XT_MATCH_ADDRTYPE NETFILTER_XT_SET IP6_NF_NAT IP6_NF_TARGET_MASQUERADE"),
    "OP_DS": ("Droidspaces",
              "SYSVIPC POSIX_MQUEUE IPC_NS PID_NS DEVTMPFS NETFILTER_XT_MATCH_ADDRTYPE IP6_NF_NAT "
              "IP6_NF_TARGET_MASQUERADE MACVLAN IP_NF_TARGET_REJECT IP6_NF_TARGET_REJECT "
              "NETFILTER_XT_TARGET_LOG NETFILTER_XT_MATCH_RECENT"),
}


def main():
    if len(sys.argv) != 2:
        print(__doc__, file=sys.stderr)
        return 2
    try:
        conf = dict(line.rstrip("\n").split("=", 1) for line in open(sys.argv[1], encoding="utf-8")
                    if line.startswith("CONFIG_") and "=" in line)
    except OSError as e:
        print(f"::error::required_options: {e}")
        return 2
    # A bare kernel is the stock one plus a root manager.
    want = [] if os.environ.get("OP_BARE") == "true" else [("every kernel", ALWAYS)]
    want += [v for k, v in FEATURES.items() if os.environ.get(k) == "true"]
    if os.environ.get("OP_CONTROLLERS") == "true" and os.environ.get("KERNEL_VER") in CONTROLLERS_NEWER:
        want.append(("newer controllers", CONTROLLERS_NEWER[os.environ["KERNEL_VER"]]))
    if os.environ.get("KERNEL_VER") in STOCK_DATA_KERNELS:
        want.append(("stock /data", STOCK_DATA))
    if os.environ.get("KERNEL_VER") == "5.10":
        want.append(("stock Xbox rumble", STOCK_XBOX))
    if os.environ.get("KERNEL_VER") in TWEAKS:
        want.append(("tweaks", TWEAKS[os.environ["KERNEL_VER"]]))
    bad = []
    # On 6.x every switch of this key wakes all cores.
    if os.environ.get("KERNEL_VER") in ("6.1", "6.6", "6.12") and conf.get("CONFIG_KFENCE_STATIC_KEYS") == "y":
        bad.append("KFENCE_STATIC_KEYS has to be off")
    for name, opts in want:
        off = [o for o in opts.split() if conf.get("CONFIG_" + o) != "y"]
        if name == "BBG" and "baseband_guard" not in conf.get("CONFIG_LSM", ""):
            off.append("LSM (no baseband_guard in the list)")
        print(f"{'❌' if off else '✅'} {name}: {', '.join(off) + ' not on' if off else 'all options on'}")
        if off:
            bad.append(f"{name} needs {', '.join(off)}")
    if bad:
        print(f"::error::Kconfig dropped options on {os.environ.get('OP_MODEL') or 'this device'}: {'; '.join(bad)}")
        return 3
    return 0


if __name__ == "__main__":
    sys.exit(main())
