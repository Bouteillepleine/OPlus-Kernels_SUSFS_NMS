# What each feature does

Which kernel has what, then a short explanation of the features that have no project page of their own. [中文](features_zh.md)

✅ every build · ⚙️ opt-in · – not available

<table>
<tr><td colspan="7" align="center"><h3>Root and hiding</h3></td></tr>
<tr><th>Feature</th><th>5.10</th><th>5.15</th><th>6.1</th><th>6.6</th><th>6.12</th><th>6.18</th></tr>
<tr><td>Root: <a href="https://github.com/tiann/KernelSU">KernelSU</a>, <a href="https://github.com/KernelSU-Next/KernelSU-Next">KernelSU Next</a>, <a href="https://github.com/SukiSU-Nova/SukiSU-Nova">SukiSU Nova</a>, <a href="https://github.com/Baka-SU/BakaSU">BakaSU</a> or <a href="https://github.com/LyraVoid/FinaSU">FinaSU</a></td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td></tr>
<tr><td><a href="https://gitlab.com/simonpunk/susfs4ksu">SUSFS v2.4.0</a></td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">⚙️</td></tr>
<tr><td><a href="https://github.com/Bouteillepleine/NoMount-Suite">NoMount Suite</a></td><td align="center">⚙️</td><td align="center">⚙️</td><td align="center">⚙️</td><td align="center">⚙️</td><td align="center">⚙️</td><td align="center">–</td></tr>
<tr><td><a href="https://github.com/soranerai/vpnhide_next">VPNHide</a></td><td align="center">⚙️</td><td align="center">⚙️</td><td align="center">⚙️</td><td align="center">⚙️</td><td align="center">⚙️</td><td align="center">–</td></tr>
<tr><td><a href="#kpm">KPM kernel modules</a>; off unless <code>"kpm": true</code> in the model's file in <code>configs/</code></td><td align="center">⚙️</td><td align="center">⚙️</td><td align="center">⚙️</td><td align="center">⚙️</td><td align="center">⚙️</td><td align="center">–</td></tr>
<tr><td colspan="7" align="center"><h3>Security</h3></td></tr>
<tr><th>Feature</th><th>5.10</th><th>5.15</th><th>6.1</th><th>6.6</th><th>6.12</th><th>6.18</th></tr>
<tr><td><a href="https://github.com/Bouteillepleine/kernel_patches">Critical CVE fixes</a></td><td align="center">26</td><td align="center">33</td><td align="center">43</td><td align="center">44</td><td align="center">44</td><td align="center">–</td></tr>
<tr><td><a href="https://github.com/vc-teahouse/Baseband-guard">BBG LSM</a></td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">⚙️</td><td align="center">–</td></tr>
<tr><td><a href="#protections">Google's kernel protections</a> (CFI, shadow call stack, bounds checks)</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td></tr>
<tr><td><a href="#usb-debugging">USB debugging off when unplugged or on a charger</a>, back on a PC if you had it on; optional module, wireless debugging is not touched</td><td align="center">⚙️</td><td align="center">⚙️</td><td align="center">⚙️</td><td align="center">⚙️</td><td align="center">⚙️</td><td align="center">⚙️</td></tr>
<tr><td colspan="7" align="center"><h3>Performance</h3></td></tr>
<tr><th>Feature</th><th>5.10</th><th>5.15</th><th>6.1</th><th>6.6</th><th>6.12</th><th>6.18</th></tr>
<tr><td><a href="https://github.com/firelzrd/bore-scheduler">BORE CPU scheduler</a></td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">–</td></tr>
<tr><td><a href="https://github.com/firelzrd/adios">ADIOS I/O scheduler</a></td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">–</td></tr>
<tr><td><a href="#speed-profile">OnePlus speed profile (PGO)</a></td><td align="center">–</td><td align="center">✅</td><td align="center">✅</td><td align="center">–</td><td align="center">–</td><td align="center">–</td></tr>
<tr><td><a href="https://github.com/google/autofdo">AutoFDO</a></td><td align="center">–</td><td align="center">–</td><td align="center">–</td><td align="center">–</td><td align="center">✅</td><td align="center">✅</td></tr>
<tr><td><a href="https://github.com/google/ml-compiler-opt">MLGO register allocation</a></td><td align="center">–</td><td align="center">–</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">–</td></tr>
<tr><td><a href="#oryon">Oryon CPU tuning</a> (<code>-mcpu=oryon-1</code>)</td><td align="center">–</td><td align="center">–</td><td align="center">–</td><td align="center">–</td><td align="center">✅</td><td align="center">–</td></tr>
<tr><td><a href="#memory-cleanup">Quicker memory cleanup</a>, for example when apps close</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td></tr>
<tr><td><a href="#f2fs">Fewer storage stalls</a> while installing and unpacking (f2fs)</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td></tr>
<tr><td><a href="#dm-verity">System files are checked with priority</a>, like on stock (dm-verity)</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">–</td><td align="center">–</td><td align="center">–</td></tr>
<tr><td><a href="#rcu">Shorter waits inside the kernel (RCU)</a></td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td></tr>
<tr><td><a href="#recent-files">Keeps its notes on recently used files</a> instead of dropping them too early</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">–</td></tr>
<tr><td><a href="#erofs">Quicker app start when memory is nearly full (erofs)</a></td><td align="center">–</td><td align="center">–</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">–</td></tr>
<tr><td><a href="#optimization-level">-O2 build</a>, the default</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td></tr>
<tr><td><a href="#optimization-level">-O3 build</a></td><td align="center">⚙️</td><td align="center">⚙️</td><td align="center">⚙️</td><td align="center">⚙️</td><td align="center">⚙️</td><td align="center">–</td></tr>
<tr><td colspan="7" align="center"><h3>Battery and heat</h3></td></tr>
<tr><th>Feature</th><th>5.10</th><th>5.15</th><th>6.1</th><th>6.6</th><th>6.12</th><th>6.18</th></tr>
<tr><td><a href="#sleep">Falls asleep and wakes up without waking every waiting app</a></td><td align="center">–</td><td align="center">–</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">–</td></tr>
<tr><td><a href="#alarms">Falls asleep sooner around alarms</a></td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">–</td></tr>
<tr><td><a href="#kfence">Idle CPU cores are left alone by a memory check (KFENCE)</a></td><td align="center">not needed</td><td align="center">not needed</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">not needed</td></tr>
<tr><td><a href="#throttling">Throttles no longer than needed when hot</a></td><td align="center">not needed</td><td align="center">not needed</td><td align="center">not needed</td><td align="center">not needed</td><td align="center">✅</td><td align="center">–</td></tr>
<tr><td colspan="7" align="center"><h3>Network</h3></td></tr>
<tr><th>Feature</th><th>5.10</th><th>5.15</th><th>6.1</th><th>6.6</th><th>6.12</th><th>6.18</th></tr>
<tr><td><a href="https://github.com/google/bbr">BBRv3 (TCP)</a>, off until you select it</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">–</td></tr>
<tr><td><a href="https://www.wireguard.com/">WireGuard</a>, keeps its connection while the phone sleeps</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td></tr>
<tr><td><a href="https://github.com/amnezia-vpn/amneziawg-linux-kernel-module">AmneziaWG VPN</a>, optional module for its app; not tested on a real phone yet</td><td align="center">⚙️</td><td align="center">⚙️</td><td align="center">⚙️</td><td align="center">⚙️</td><td align="center">⚙️</td><td align="center">–</td></tr>
<tr><td><a href="#ip-sets">IP sets, IPv6 NAT, TTL target</a></td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">–</td></tr>
<tr><td><code>connbytes</code> match for <a href="https://github.com/bol-van/zapret">zapret</a></td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td></tr>
<tr><td><a href="#usb-internet">Internet from another Android phone or 4G stick over USB (RNDIS)</a>, optional module</td><td align="center">⚙️</td><td align="center">⚙️</td><td align="center">⚙️</td><td align="center">⚙️</td><td align="center">⚙️</td><td align="center">–</td></tr>
<tr><td><a href="#usb-serial">CH341 and CP210x USB serial adapters</a>, in the same optional module; for root tools</td><td align="center">⚙️</td><td align="center">⚙️</td><td align="center">⚙️</td><td align="center">⚙️</td><td align="center">⚙️</td><td align="center">–</td></tr>
<tr><td colspan="7" align="center"><h3>Charging</h3></td></tr>
<tr><th>Feature</th><th>5.10</th><th>5.15</th><th>6.1</th><th>6.6</th><th>6.12</th><th>6.18</th></tr>
<tr><td><a href="#bypass-charging">Bypass charging</a> on most phones, runs from the charger without charging the battery; 6.1 and newer phones have it from the factory</td><td align="center">✅</td><td align="center">✅</td><td align="center">not needed</td><td align="center">not needed</td><td align="center">not needed</td><td align="center">not needed</td></tr>
<tr><td><a href="#usb-900ma">900 mA from a computer USB port</a> instead of 500 mA; 1000 mA on OnePlus 11, Open, Ace 2 Pro, OPPO Find N3 and Find X6 Pro</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">–</td></tr>
<tr><td><a href="#pps-55w">Full 55 W USB-C PPS power in every region</a>, on phones that only allow it in some; 6.12 phones already have it</td><td align="center">not needed</td><td align="center">not needed</td><td align="center">✅</td><td align="center">✅</td><td align="center">not needed</td><td align="center">–</td></tr>
<tr><td colspan="7" align="center"><h3>Game controllers</h3>Off unless <code>"controllers": true</code> in the model's file in <code>configs/</code></td></tr>
<tr><th>Feature</th><th>5.10</th><th>5.15</th><th>6.1</th><th>6.6</th><th>6.12</th><th>6.18</th></tr>
<tr><td><a href="#xbox">Xbox controller rumble</a></td><td align="center">✅</td><td align="center">⚙️</td><td align="center">⚙️</td><td align="center">⚙️</td><td align="center">⚙️</td><td align="center">–</td></tr>
<tr><td><a href="#logitech">Logitech racing wheels</a></td><td align="center">⚙️</td><td align="center">⚙️</td><td align="center">⚙️</td><td align="center">⚙️</td><td align="center">⚙️</td><td align="center">–</td></tr>
<tr><td><a href="#switch">Switch Pro and Joy-Con rumble</a></td><td align="center">–</td><td align="center">–</td><td align="center">⚙️</td><td align="center">⚙️</td><td align="center">⚙️</td><td align="center">–</td></tr>
<tr><td><a href="#stadia">Google Stadia controller rumble</a></td><td align="center">–</td><td align="center">–</td><td align="center">–</td><td align="center">⚙️</td><td align="center">⚙️</td><td align="center">–</td></tr>
<tr><td><a href="#switch-2">Nintendo Switch 2 controllers</a>, by USB cable only</td><td align="center">⚙️</td><td align="center">⚙️</td><td align="center">⚙️</td><td align="center">⚙️</td><td align="center">⚙️</td><td align="center">–</td></tr>
<tr><td colspan="7" align="center"><h3>Apps and containers</h3></td></tr>
<tr><th>Feature</th><th>5.10</th><th>5.15</th><th>6.1</th><th>6.6</th><th>6.12</th><th>6.18</th></tr>
<tr><td><a href="https://github.com/ravindu644/Droidspaces-OSS/releases">Droidspaces</a></td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">–</td></tr>
<tr><td><a href="https://docs.kernel.org/userspace-api/ntsync.html">NTSync</a></td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">–</td></tr>
<tr><td><a href="#big-iso">Boot a PC from ISO files over 2.36 GB</a>, shown as a DVD; off unless <code>"big_iso": true</code> in the model's file in <code>configs/</code></td><td align="center">⚙️</td><td align="center">⚙️</td><td align="center">⚙️</td><td align="center">⚙️</td><td align="center">⚙️</td><td align="center">–</td></tr>
<tr><td><a href="#ntfs">NTFS drives</a>, for root; off unless <code>"ntfs": true</code> in the model's file in <code>configs/</code></td><td align="center">–</td><td align="center">⚙️</td><td align="center">⚙️</td><td align="center">⚙️</td><td align="center">⚙️</td><td align="center">–</td></tr>
<tr><td><a href="https://github.com/Sakion-Team/Re-Kernel">Re-Kernel module</a></td><td align="center">⚙️</td><td align="center">⚙️</td><td align="center">⚙️</td><td align="center">⚙️</td><td align="center">⚙️</td><td align="center">–</td></tr>
<tr><td colspan="7" align="center"><h3>Compatibility</h3></td></tr>
<tr><th>Feature</th><th>5.10</th><th>5.15</th><th>6.1</th><th>6.6</th><th>6.12</th><th>6.18</th></tr>
<tr><td><a href="#kmi-check">KMI check</a> vs tree ABI and stock drivers</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td></tr>
<tr><td><a href="#magisk-warning">The installer warns when it finds Magisk</a>; cancelling there flashes nothing and is reported as failed</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td></tr>
</table>

## Root and hiding

<a id="kpm"></a>

### KPM kernel modules

KPMs are small modules that change the running kernel. With this option the kernel is already patched for them, and the release has the module that loads them: install it, restart, then add your KPMs in its page. Turn it on with `"kpm": true` in the model's file in `configs/`.

- Don't press Uninstall in the module's page: it takes the patch out of your kernel.
- In SukiSU leave KPM on "Follow Kernel". A kernel patched twice does not start, so our installer stops before that.
- Only add KPMs you trust: they can do anything, and a bad one can stop the phone from starting. If a start with KPMs does not finish, the module loads none on the next one, until you turn them on again in its page.
- Root detectors may notice it.

Source: [KPatch-Next-EXP](https://github.com/741afb7/KPatch-Next-EXP) and [its module](https://github.com/741afb7/KPatch-Next-Module-EXP), both with [our fixes](https://github.com/Bouteillepleine/kernel_patches/tree/main/kpm)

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

<a id="usb-serial"></a>

### CH341 and CP210x USB serial adapters

Many Arduino and ESP32 boards and repair cables for routers and TV boxes use these chips. Plugged into the phone they appear as `/dev/ttyUSB0`, for root tools, Termux with root or a Linux container. Many serial apps have their own driver and do not need this. It is part of the USB internet module: tick `usb_tether_module` when you build.

Source: Linux drivers [ch341](https://github.com/torvalds/linux/blob/master/drivers/usb/serial/ch341.c) and [cp210x](https://github.com/torvalds/linux/blob/master/drivers/usb/serial/cp210x.c)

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

<a id="ntfs"></a>

### NTFS drives

Lets the kernel read and write USB drives formatted by Windows. Android normally does not open them by itself, so you mount the drive as root. Not available on 5.10. Turn it on with `"ntfs": true` in the model's file in `configs/`.

Source: [Linux driver ntfs3](https://docs.kernel.org/filesystems/ntfs3.html)

## Compatibility

<a id="kmi-check"></a>

### KMI check

The phone's own drivers are made for the stock kernel, so ours has to fit them exactly. Every build checks that all functions those drivers use are there and unchanged, or it fails. The few drivers known not to load are listed in [kmi_not_loadable.tsv](../.github/scripts/kmi_not_loadable.tsv).

More: [Android docs, stable KMI](https://source.android.com/docs/core/architecture/kernel/stable-kmi)

<a id="magisk-warning"></a>

### Magisk warning in the installer

The installer looks for Magisk before it writes anything, because flashing over it can keep the phone from starting. Volume up stops: nothing is flashed and the flasher app shows a failed install. Volume down continues.

Source: [AnyKernel3](https://github.com/Bouteillepleine/AnyKernel3)
