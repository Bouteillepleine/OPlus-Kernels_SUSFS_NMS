# What each feature does

Short explanations for the features in the [feature table](../README.md#features) that have no project page of their own. [中文](features_zh.md)

## Security

<a id="protections"></a>

### Google's kernel protections

These are Google's own protections and they stay on in every kernel here. CFI stops the kernel from jumping to a wrong function. The shadow call stack keeps return addresses in a separate place, so overwriting the normal stack does not change them. Bounds checks stop the kernel from going past the end of an array whose size is known.

More: [Clang, CFI](https://clang.llvm.org/docs/ControlFlowIntegrity.html) and [shadow call stack](https://clang.llvm.org/docs/ShadowCallStack.html)

<a id="usb-debugging"></a>

### USB debugging only on a PC

USB debugging goes off 10 to 15 seconds after you unplug the phone and stays off on a wall charger. It comes back on a PC, but only if you had it on before. Wireless debugging is not touched. It is a module for your root manager and works with every kernel here. Tick `usb_adb_module` when you build.

Source: [modules/usb_adb_gate](../modules/usb_adb_gate)

## Performance

<a id="speed-profile"></a>

### OnePlus speed profile (PGO)

A profile tells the compiler which parts of the kernel run most, so it can make those faster. OnePlus builds its own 5.15 and 6.1 kernels with one and ships it with the source. We use the same profile.

More: [Clang, profile-guided optimization](https://clang.llvm.org/docs/UsersManual.html#profile-guided-optimization)

<a id="oryon"></a>

### Oryon CPU tuning

The 6.12 kernels are compiled for Qualcomm's Oryon cores, which the OnePlus 15 and other recent Snapdragon phones have. The compiler then picks and orders the instructions to suit these cores.

More: [LLVM, support for Oryon](https://github.com/llvm/llvm-project/pull/91022)

<a id="memory-cleanup"></a>

### Quicker memory cleanup

When an app closes, the CPU cores have to forget the addresses of its memory. Because of a bug in some Arm cores, the kernel did every one of these steps twice. Repeating it once for a whole batch is enough, and that is what these kernels do.

Source: [Linux a8f78680ee6b](https://github.com/torvalds/linux/commit/a8f78680ee6b)

<a id="f2fs"></a>

### Fewer storage stalls (f2fs)

Apps and their data are stored on f2fs. A new folder anywhere could make the next saved file wait for a checkpoint, a slow write of the file system's state. This happens a lot while installing or unpacking. Now only the folder the file is in counts. 5.10 and 5.15 had half of this fix, we add the rest.

Source: [Linux aaf8c0b9ae04](https://github.com/torvalds/linux/commit/aaf8c0b9ae04)

<a id="dm-verity"></a>

### System files are checked with priority (dm-verity)

Everything read from the system partitions is checked, so nobody can change it unnoticed. The stock kernel gives this check priority, so apps wait less for it. The 5.10 source lacked that part and we add it. The 5.15 and 6.1 sources have it.

More: [Linux docs, dm-verity](https://docs.kernel.org/admin-guide/device-mapper/verity.html)

<a id="rcu"></a>

### Shorter waits inside the kernel (RCU)

Before it frees some data, the kernel has to wait until no CPU core uses it any more. Urgent waits now have their own real-time thread, so a busy phone does not hold them up. In Google's test on 5.10 the longest wait fell from 373 to 2.3 ms.

Source: [Linux 9621fbee44df](https://github.com/torvalds/linux/commit/9621fbee44df)

<a id="recent-files"></a>

### Notes on recently used files

The kernel keeps a small note about each piece of a file it drops from memory. If that piece is soon needed again, the note tells it to keep it longer. With the settings these phones start with, most notes were thrown away too early. The notes take at most about 2 % of the memory.

Source: [Linux 7f93ac88ee3b](https://github.com/torvalds/linux/commit/7f93ac88ee3b)

<a id="erofs"></a>

### Quicker app start when memory is nearly full (erofs)

System files are stored compressed. Unpacking them needs a little free memory, and with many apps open the phone had to look for it first. These kernels keep 256 KB ready. In the original test, with 16 apps opened in turn, the camera app started 150 ms faster.

Source: [Linux 0f6273ab4637](https://github.com/torvalds/linux/commit/0f6273ab4637)

<a id="optimization-level"></a>

### -O2 and -O3

How far the compiler goes to make the code fast. -O2 is the usual level for Linux and Android. -O3 makes bigger code, which can be faster in some places and slower in others. Choose it with `optimize_level` when you build.

More: [Clang, optimization levels](https://clang.llvm.org/docs/CommandGuide/clang.html#cmdoption-O0)

## Battery and heat

<a id="sleep"></a>

### Sleep without waking every app

Before the phone sleeps, the kernel pauses all programs. It used to wake every waiting program just to pause it. Now they are paused where they are. On a OnePlus 15, pausing and waking up went from about 115 to 40 ms.

Source: Linux [d10e136e6614](https://github.com/torvalds/linux/commit/d10e136e6614) and [54407465bca2](https://github.com/torvalds/linux/commit/54407465bca2)

<a id="alarms"></a>

### Falls asleep sooner around alarms

If an alarm was due in less than 2 seconds, the phone stayed awake for 2 full seconds. Now it only stays awake until that alarm.

Source: [patch by Andrzej Perczak](../patches/common/alarmtimer_wakeup_time.patch), with our fix for late alarms

<a id="kfence"></a>

### Idle CPU cores are left alone (KFENCE)

KFENCE looks for memory errors inside the kernel. With one of its settings, every switch between on and off also woke the sleeping CPU cores. That setting is off here, and the check itself keeps running. It saved 1 to 4 % power in some audio, video and display tests.

Source: [Android 511c84d766c0](https://android.googlesource.com/kernel/common/+/511c84d766c0) · More: [Linux docs, KFENCE](https://docs.kernel.org/dev-tools/kfence.html)

<a id="throttling"></a>

### Throttles no longer than needed

A hot phone slows down to cool off. A sensor that had cooled down could leave its limit in place, so the phone stayed slower than it had to. These kernels drop that limit.

Source: Linux [ec0d89150a93](https://github.com/torvalds/linux/commit/ec0d89150a93) and [aa2079c8e0e8](https://github.com/torvalds/linux/commit/aa2079c8e0e8)

## Network

<a id="ip-sets"></a>

### IP sets, IPv6 NAT and TTL target

Extra options for firewall apps and root scripts. IP sets match thousands of addresses with one rule. IPv6 NAT rewrites IPv6 addresses, for example to share a connection. TTL target sets the TTL of outgoing packets.

More: [ipset](https://ipset.netfilter.org/) · [iptables extensions](https://man7.org/linux/man-pages/man8/iptables-extensions.8.html)

<a id="usb-internet"></a>

### Internet from another phone over USB (RNDIS)

Lets your phone use the internet of another Android phone or a 4G stick, connected with a USB cable. It does not work with an iPhone as the source, and you do not need it to share your own phone's internet. Tick `usb_tether_module` when you build.

Source: [Linux driver rndis_host](https://github.com/torvalds/linux/blob/master/drivers/net/usb/rndis_host.c)

## Charging

<a id="bypass-charging"></a>

### Bypass charging

The charger powers the phone directly and the battery rests, so it stays cooler in long games. The 5.10 and 5.15 drivers can do it, but on many phones it was never switched on. These kernels switch it on. You find it in the battery settings and in the game panel.

Source: [oplus_plc.patch](../patches/common/oplus_plc.patch)

<a id="usb-900ma"></a>

### 900 mA from a computer

A normal computer port charges at 500 mA. These kernels ask for 900 mA, the limit of a USB 3 port, and let the battery take more as well, but never more than the maker allows on a charging port. Phones whose charging chip has no 900 mA step use 1000 mA. On a OnePlus 15 the battery got about twice the current.

Source: [oplus_usb900.patch](../patches/common/oplus_usb900.patch)

<a id="pps-55w"></a>

### 55 W PPS in every region

Some phones give USB-C PPS chargers the full 55 W only in certain regions, and 33 W or no PPS elsewhere. Only a list in the phone's data differs, not the parts. These kernels use the full list everywhere. You need a PPS charger with at least 55 W.

Source: [oplus_pps.patch](../patches/common/oplus_pps.patch)

## Game controllers

<a id="xbox"></a>

### Xbox controller rumble

Turns on rumble and the light in the Xbox button for controllers connected by USB. On 5.10 the rumble is always on.

More: [Linux docs, xpad](https://docs.kernel.org/input/devices/xpad.html)

<a id="logitech"></a>

### Logitech racing wheels

Makes wheels such as the G25, G27 and G29 work, with force feedback, and also the RumblePad 2. Without this option the kernel does not accept them at all.

Source: [Linux driver hid-lg4ff](https://github.com/torvalds/linux/blob/master/drivers/hid/hid-lg4ff.c)

<a id="switch"></a>

### Switch Pro and Joy-Con rumble

Turns on rumble for the Nintendo Switch Pro Controller and the Joy-Cons.

Source: [Linux driver hid-nintendo](https://github.com/torvalds/linux/blob/master/drivers/hid/hid-nintendo.c)

<a id="stadia"></a>

### Google Stadia controller rumble

Turns on rumble for the Google Stadia controller.

Source: [Linux driver hid-google-stadiaff](https://github.com/torvalds/linux/blob/master/drivers/hid/hid-google-stadiaff.c)

<a id="switch-2"></a>

### Nintendo Switch 2 controllers

Adds the new Linux driver for the Joy-Con 2, the Switch 2 Pro Controller and the Switch 2 GameCube controller, with rumble. It works over a USB cable, not over Bluetooth.

Source: [Linux 9417132df63e](https://github.com/torvalds/linux/commit/9417132df63e) by Vicki Pfau

## Apps and containers

<a id="big-iso"></a>

### Boot a PC from big ISO files

Some apps can show an ISO file to a computer as a CD in a USB drive, so the computer starts from it. The kernel cut such a CD off at 2.36 GB, which is too small for Windows. With this option bigger files appear as a DVD. Turn it on with `"big_iso": true` in the model's file in `configs/`.

Source: [usb_big_iso.patch](../patches/common/usb_big_iso.patch), based on [PiKVM](https://docs.pikvm.org/msd/)

## Compatibility

<a id="kmi-check"></a>

### KMI check

The phone's own drivers are made for the stock kernel, so ours has to fit them exactly. Every build checks that all functions those drivers use are there and unchanged, or it fails. The few drivers known not to load are listed in [kmi_not_loadable.tsv](../.github/scripts/kmi_not_loadable.tsv).

More: [Android docs, stable KMI](https://source.android.com/docs/core/architecture/kernel/stable-kmi)

<a id="magisk-warning"></a>

### Magisk warning in the installer

The installer looks for Magisk before it writes anything, because flashing over it can keep the phone from starting. Volume up stops: nothing is flashed and the flasher app shows a failed install. Volume down continues.

Source: [AnyKernel3](https://github.com/Bouteillepleine/AnyKernel3)
