# Kernel name for Play Integrity

[中文](play-integrity_zh.md)

Each kernel carries the stock name and build date of its base firmware. If your phone runs another version, Play Integrity can fail DEVICE and STRONG. Set the values of your own firmware:

1. Use the stock `uname -a` you saved before flashing. If you have none, find your exact firmware in luigimak's [web table](https://luigimak.github.io/oem-kernel-build-version/) or your phone in [uname.md](uname.md).
2. Install the [SUSFS module](https://github.com/sidex15/susfs4ksu-module) (also attached to each release) while online, so it gets the current SUSFS tool, and reboot. On BakaSU, first turn off SUSFS manager in the app's settings: otherwise the module overwrites `ksud` and `su` stops working.
3. Open the module's page, go to **Kernel Uname**, paste the two values into **Spoof Kernel Version** and **Spoof Kernel Build**, tick both boxes and **Spoof on boot**, then tap **Make it SuS**.
4. Check with `uname -rv`, then test Play Integrity again.

Change the values after each system update. To try them without the page, run this as root; it lasts until the next reboot:

```sh
/data/adb/ksu/bin/ksu_susfs set_uname '<Release>' '<Version>'
```

It covers `uname`, `/proc/version` and `kernel.osrelease`/`kernel.version`. If the version you set (such as 6.12.58) differs from the kernel's, apps can still read the real one through the vDSO.
