<div align="center">

# OnePlus / OPPO / Realme / POCO Kernels
## KSU / KSU_Next / BakaSU / SukiSU / FinaSU / SUSFS 2.4

**English** | [简体中文](README_zh.md)

[![Latest Release](https://img.shields.io/github/v/release/Bouteillepleine/OPlus-Kernels_SUSFS_NMS?include_prereleases&filter=nm*&style=for-the-badge&logo=github&label=Latest%20Release&color=6C4AB6)](https://github.com/Bouteillepleine/OPlus-Kernels_SUSFS_NMS/releases)
[![Downloads](https://img.shields.io/github/downloads/Bouteillepleine/OPlus-Kernels_SUSFS_NMS/total?style=for-the-badge&logo=icloud&logoColor=white&label=Downloads&color=2E8B57)](https://github.com/Bouteillepleine/OPlus-Kernels_SUSFS_NMS/releases)
[![Build](https://img.shields.io/github/actions/workflow/status/Bouteillepleine/OPlus-Kernels_SUSFS_NMS/build-kernel-all.yml?style=for-the-badge&logo=githubactions&logoColor=white&label=Build)](https://github.com/Bouteillepleine/OPlus-Kernels_SUSFS_NMS/actions)
[![SUSFS](https://img.shields.io/badge/SUSFS-v2.4.0-C2410C?style=for-the-badge)](https://gitlab.com/simonpunk/susfs4ksu)
[![Stars](https://img.shields.io/github/stars/Bouteillepleine/OPlus-Kernels_SUSFS_NMS?style=for-the-badge&logo=github&color=E3B341)](https://github.com/Bouteillepleine/OPlus-Kernels_SUSFS_NMS/stargazers)
[![Website](https://img.shields.io/badge/Website-bouteillepleine.github.io-0A7EA4?style=for-the-badge&logo=googlechrome&logoColor=white)](https://bouteillepleine.github.io/)

</div>

Seven kernels cover the OnePlus, OPPO and Realme phones and tablets listed below, one for each KMI generation and two for 6.1 (Snapdragon and MediaTek), built with the same engines as the per-device builders: SUSFS, BORE, ADIOS, BBRv3 and NoMount, with KernelSU, KernelSU Next, SukiSU Nova, BakaSU or FinaSU for root.

> [!WARNING]
> Test builds. A custom kernel can break hardware key attestation, and unlocking the bootloader wipes your data. Back up your stock `boot.img` first.
>
> **Tried one? [Press here to tell us](https://github.com/Bouteillepleine/OPlus-Kernels_SUSFS_NMS/issues/new?template=test.yml)**, if it works and if it bootloops. Give your phone model, full firmware version, root manager and the name of the ZIP.

| ⬇️ Get a kernel | 📲 Install |
|---|---|
| 1. Open [Releases](https://github.com/Bouteillepleine/OPlus-Kernels_SUSFS_NMS/releases) and pick the newest one starting with `nm`<br>2. Find your phone in its Downloads table<br>3. Take the ZIP and the APK of one root manager | 1. Check that the kernel's `uname -r` matches yours ([Kernels](#kernels))<br>2. Save your stock `boot.img` and `uname -a` on a computer<br>3. Flash the ZIP with [Kernel Flasher](https://github.com/fatalcoder524/KernelFlasher/releases)<br>4. Install the manager APK<br>5. Reboot, open the manager, reboot again<br>6. Set your stock banner with `ksu_susfs set_uname` |

A `boot.img` backup only fits the firmware it came from: save a new one after every OTA. If the phone does not start, restore it from the bootloader with `fastboot flash boot boot.img`, and do not accept a data wipe before you have tried that.

If these kernels work well on your phone, a ⭐ star on this repo helps other people find them. Telling a friend helps too. Thank you!

## Kernels

Your phone and your `uname -r` both have to match.

<table>
<tr><th align="left"><code>OPlus-5.10</code> · <code>5.10.*-android12-*</code></th></tr>
<tr><td>OnePlus 10 Pro, 10T, 11R, 10R, Ace, Ace Pro, Ace Racing, Ace 2, Ace 2V, Nord 3, Pad (2023), Pad Go<br>OPPO Find X5 Pro, Find X5 Pro (Dimensity), Find N2, Find N2 Flip, Reno 8 Pro+, Reno 9 Pro, Reno 9 Pro+, Reno 10 Pro (PHV110), Reno 10 Pro+, Reno 11 Pro (PJJ110), Pad 2</td></tr>
<tr><th align="left"><code>OPlus-5.15</code> · <code>5.15.*-android13-*</code></th></tr>
<tr><td>OnePlus 11, 12R, Ace 2 Pro, Ace 3, Open, Nord CE4<br>OPPO Find N3, Find X6 Pro, K12, K12 Plus, PLL110</td></tr>
<tr><th align="left"><code>OPlus-6.1</code> · <code>6.1.*-android14-*</code> (Snapdragon)</th></tr>
<tr><td>OnePlus 12, 13R, Ace 3 Pro, Ace 3V, Ace 5, Nord 4, Nord 5, Nord CE6, Pad Pro, Pad 2, Turbo 6V<br>OPPO Find X7 Ultra, K12s, K13 5G, Pad 3 Pro<br>Realme GT5 Pro, GT6</td></tr>
<tr><th align="left"><code>OPlus-6.1-MTK</code> · <code>6.1.*-android14-*</code> (MediaTek)</th></tr>
<tr><td>OnePlus Ace 5 Racing, Nord CE5, Turbo 6X (unverified), Pad (MT6897), Pad Go 2<br>OPPO Reno 16 F, K15<br>Realme 16 Pro, GT7 (RMX5061)</td></tr>
<tr><th align="left"><code>OPlus-6.6</code> · <code>6.6.*-android15-*</code></th></tr>
<tr><td>OnePlus 13, 13S, 13T, Ace 5 Pro, Ace 5 Ultra, Ace 6, Turbo 6, Nord 6, Pad 2 (MT6991, unverified), Pad 2 Pro, Pad 3<br>OPPO Find N5, Find X8, Find X8 Pro, Find X8 Ultra, Find X8s, Find X8s+, Find X9s, Reno 14 Pro, Reno 15 5G, Reno 15 Pro, Reno 15c, Reno 16, Reno 16 Pro, K13 Turbo, K13 Turbo Pro, K15 Pro, K15 Pro+, Pad 4 Pro, Pad 5 (OPD2506)<br>Realme 16 Pro+, GT7 (China, RMX6688, unverified), GT7 Pro, GT7T</td></tr>
<tr><th align="left"><code>OPlus-6.12-GEN5</code> · <code>6.12.*-android16-5-*</code></th></tr>
<tr><td>OnePlus 15, 15R, 15T, Ace 6T<br>OPPO Find N6, Find X9, Find X9 Pro<br>Realme GT8 Pro, Neo 8</td></tr>
<tr><th align="left"><code>OPlus-6.12-GEN6</code> · <code>6.12.*-android16-6-*</code></th></tr>
<tr><td>OnePlus 15, 15R, 15T, Ace 6T, Ace 6 Ultra, Pad 3 Pro, Pad 4<br>OPPO Find N6, Find X9, Find X9 Pro, Find X9 Ultra, Find X9s Pro, Pad 5 Pro, Pad Mini<br>Realme GT8 Pro, Neo 8</td></tr>
<tr><th align="left"><code>OPlus-6.18</code> · <code>6.18.*-android17-*</code> (<a href="#oneplus-16-testers-wanted">testers wanted</a>)</th></tr>
<tr><td>OnePlus 16</td></tr>
</table>

> [!NOTE]
> Phones under both 6.12 kernels: GEN5 is Android 16 up to 16.0.10.50x. GEN6 is Android 17 and the last global Android 16 builds, from 16.0.10.600 (GT8 Pro from 16.0.9.404).

> [!NOTE]
> **POCO:** The stock drivers of these phones fit our kernels, so they may work. The installer shows a warning. Keep your stock `boot.img`.
>
> - `OPlus-5.10`: F4 GT, F5, F5 Pro, X6 5G, M6 Pro 5G, Pad, Pad 5G
> - `OPlus-5.15`: F6 Pro, Pad C1
> - `OPlus-6.6`: F7, F7 Ultra, F8 Pro, X8, X8s, M7 5G, M8 5G, M8 Power 5G, C85x 5G
> - `OPlus-6.12-GEN6`: F8 Ultra, F9 Pro, F9 Ultra
>
> Stock kernel names: [docs/uname.md](docs/uname.md#poco). Tried one? [Open an issue](https://github.com/Bouteillepleine/OPlus-Kernels_SUSFS_NMS/issues/new?template=test.yml).

### OnePlus 16: testers wanted

Nobody has confirmed yet that the OnePlus 16 kernels start on a phone, so we need your help. They are the stock kernel with root, or with root and SUSFS, for the Chinese model (PYB110) on 17.0.2.301 or 302.

1. You need an unlocked bootloader and a computer with fastboot. Back up your data and your own `boot.img` first.
2. Open the newest [kernel release](https://github.com/Bouteillepleine/OPlus-Kernels_SUSFS_NMS/releases?q=NMS) (click its title) and read its OnePlus 16 part, then flash the kernel with root only: `AK3_OPlus-6.18_….zip` with Kernel Flasher, or `boot_OPlus-6.18_….img` with fastboot.
3. Stuck on the logo? The same release has the stock `boot.img` to go back, and its notes show how.
4. [Tell us](https://github.com/Bouteillepleine/OPlus-Kernels_SUSFS_NMS/issues/new?template=test.yml) if it starts or not, with your firmware version, root manager and the file you used. Both answers help.

### Kernel name for Play Integrity

Each kernel carries the stock name and build date of its base firmware. If your phone runs another version, Play Integrity can fail DEVICE and STRONG. Set the values of your own firmware:

1. Use the stock `uname -a` you saved before flashing. If you have none, find your exact firmware in luigimak's [web table](https://luigimak.github.io/oem-kernel-build-version/) or your phone in [docs/uname.md](docs/uname.md).
2. Install the [SUSFS module](https://github.com/sidex15/susfs4ksu-module) (also attached to each release) while online, so it gets the current SUSFS tool, and reboot. On BakaSU, first turn off SUSFS manager in the app's settings: otherwise the module overwrites `ksud` and `su` stops working.
3. Open the module's page, go to **Kernel Uname**, paste the two values into **Spoof Kernel Version** and **Spoof Kernel Build**, tick both boxes and **Spoof on boot**, then tap **Make it SuS**.
4. Check with `uname -rv`, then test Play Integrity again.

Change the values after each system update. To try them without the page, run this as root; it lasts until the next reboot:

```sh
/data/adb/ksu/bin/ksu_susfs set_uname '<Release>' '<Version>'
```

It covers `uname`, `/proc/version` and `kernel.osrelease`/`kernel.version`. If the version you set (such as 6.12.58) differs from the kernel's, apps can still read the real one through the vDSO.

## Features

✅ every build · ⚙️ opt-in · – not available

<table>
<tr><td colspan="7" align="center"><h3>Root and hiding</h3></td></tr>
<tr><th>Feature</th><th>5.10</th><th>5.15</th><th>6.1</th><th>6.6</th><th>6.12</th><th>6.18</th></tr>
<tr><td>Root: <a href="https://github.com/tiann/KernelSU">KernelSU</a>, <a href="https://github.com/KernelSU-Next/KernelSU-Next">KernelSU Next</a>, <a href="https://github.com/SukiSU-Nova/SukiSU-Nova">SukiSU Nova</a>, <a href="https://github.com/Baka-SU/BakaSU">BakaSU</a> or <a href="https://github.com/LyraVoid/FinaSU">FinaSU</a></td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td></tr>
<tr><td><a href="https://gitlab.com/simonpunk/susfs4ksu">SUSFS v2.4.0</a></td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">⚙️</td></tr>
<tr><td><a href="https://github.com/Bouteillepleine/NoMount-Suite">NoMount Suite</a></td><td align="center">⚙️</td><td align="center">⚙️</td><td align="center">⚙️</td><td align="center">⚙️</td><td align="center">⚙️</td><td align="center">–</td></tr>
<tr><td><a href="https://github.com/soranerai/vpnhide_next">VPNHide</a></td><td align="center">⚙️</td><td align="center">⚙️</td><td align="center">⚙️</td><td align="center">⚙️</td><td align="center">⚙️</td><td align="center">–</td></tr>
<tr><td colspan="7" align="center"><h3>Security</h3></td></tr>
<tr><th>Feature</th><th>5.10</th><th>5.15</th><th>6.1</th><th>6.6</th><th>6.12</th><th>6.18</th></tr>
<tr><td><a href="https://github.com/Bouteillepleine/kernel_patches">Critical CVE fixes</a></td><td align="center">26</td><td align="center">33</td><td align="center">43</td><td align="center">44</td><td align="center">44</td><td align="center">–</td></tr>
<tr><td><a href="https://github.com/vc-teahouse/Baseband-guard">BBG LSM</a></td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">⚙️</td><td align="center">–</td></tr>
<tr><td><a href="docs/features.md#protections">Google's kernel protections</a> (CFI, shadow call stack, bounds checks)</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td></tr>
<tr><td><a href="docs/features.md#usb-debugging">USB debugging off when unplugged or on a charger</a>, back on a PC if you had it on; optional module, wireless debugging is not touched</td><td align="center">⚙️</td><td align="center">⚙️</td><td align="center">⚙️</td><td align="center">⚙️</td><td align="center">⚙️</td><td align="center">⚙️</td></tr>
<tr><td colspan="7" align="center"><h3>Performance</h3></td></tr>
<tr><th>Feature</th><th>5.10</th><th>5.15</th><th>6.1</th><th>6.6</th><th>6.12</th><th>6.18</th></tr>
<tr><td><a href="https://github.com/firelzrd/bore-scheduler">BORE CPU scheduler</a></td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">–</td></tr>
<tr><td><a href="https://github.com/firelzrd/adios">ADIOS I/O scheduler</a></td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">–</td></tr>
<tr><td><a href="docs/features.md#speed-profile">OnePlus speed profile (PGO)</a></td><td align="center">–</td><td align="center">✅</td><td align="center">✅</td><td align="center">–</td><td align="center">–</td><td align="center">–</td></tr>
<tr><td><a href="https://github.com/google/autofdo">AutoFDO</a></td><td align="center">–</td><td align="center">–</td><td align="center">–</td><td align="center">–</td><td align="center">✅</td><td align="center">✅</td></tr>
<tr><td><a href="https://github.com/google/ml-compiler-opt">MLGO register allocation</a></td><td align="center">–</td><td align="center">–</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">–</td></tr>
<tr><td><a href="docs/features.md#oryon">Oryon CPU tuning</a> (<code>-mcpu=oryon-1</code>)</td><td align="center">–</td><td align="center">–</td><td align="center">–</td><td align="center">–</td><td align="center">✅</td><td align="center">–</td></tr>
<tr><td><a href="docs/features.md#memory-cleanup">Quicker memory cleanup</a>, for example when apps close</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td></tr>
<tr><td><a href="docs/features.md#f2fs">Fewer storage stalls</a> while installing and unpacking (f2fs)</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td></tr>
<tr><td><a href="docs/features.md#dm-verity">System files are checked with priority</a>, like on stock (dm-verity)</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">–</td><td align="center">–</td><td align="center">–</td></tr>
<tr><td><a href="docs/features.md#rcu">Shorter waits inside the kernel (RCU)</a></td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td></tr>
<tr><td><a href="docs/features.md#recent-files">Keeps its notes on recently used files</a> instead of dropping them too early</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">–</td></tr>
<tr><td><a href="docs/features.md#erofs">Quicker app start when memory is nearly full (erofs)</a></td><td align="center">–</td><td align="center">–</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">–</td></tr>
<tr><td><a href="docs/features.md#optimization-level">-O2 build</a>, the default</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td></tr>
<tr><td><a href="docs/features.md#optimization-level">-O3 build</a></td><td align="center">⚙️</td><td align="center">⚙️</td><td align="center">⚙️</td><td align="center">⚙️</td><td align="center">⚙️</td><td align="center">–</td></tr>
<tr><td colspan="7" align="center"><h3>Battery and heat</h3></td></tr>
<tr><th>Feature</th><th>5.10</th><th>5.15</th><th>6.1</th><th>6.6</th><th>6.12</th><th>6.18</th></tr>
<tr><td><a href="docs/features.md#sleep">Falls asleep and wakes up without waking every waiting app</a></td><td align="center">–</td><td align="center">–</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">–</td></tr>
<tr><td><a href="docs/features.md#alarms">Falls asleep sooner around alarms</a></td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">–</td></tr>
<tr><td><a href="docs/features.md#kfence">Idle CPU cores are left alone by a memory check (KFENCE)</a></td><td align="center">not needed</td><td align="center">not needed</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">not needed</td></tr>
<tr><td><a href="docs/features.md#throttling">Throttles no longer than needed when hot</a></td><td align="center">not needed</td><td align="center">not needed</td><td align="center">not needed</td><td align="center">not needed</td><td align="center">✅</td><td align="center">–</td></tr>
<tr><td colspan="7" align="center"><h3>Network</h3></td></tr>
<tr><th>Feature</th><th>5.10</th><th>5.15</th><th>6.1</th><th>6.6</th><th>6.12</th><th>6.18</th></tr>
<tr><td><a href="https://github.com/google/bbr">BBRv3 (TCP)</a>, off until you select it</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">–</td></tr>
<tr><td><a href="https://www.wireguard.com/">WireGuard</a>, keeps its connection while the phone sleeps</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td></tr>
<tr><td><a href="https://github.com/amnezia-vpn/amneziawg-linux-kernel-module">AmneziaWG VPN</a>, optional module for its app; not tested on a real phone yet</td><td align="center">⚙️</td><td align="center">⚙️</td><td align="center">⚙️</td><td align="center">⚙️</td><td align="center">⚙️</td><td align="center">–</td></tr>
<tr><td><a href="docs/features.md#ip-sets">IP sets, IPv6 NAT, TTL target</a></td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">–</td></tr>
<tr><td><code>connbytes</code> match for <a href="https://github.com/bol-van/zapret">zapret</a></td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td></tr>
<tr><td><a href="docs/features.md#usb-internet">Internet from another Android phone or 4G stick over USB (RNDIS)</a>, optional module</td><td align="center">⚙️</td><td align="center">⚙️</td><td align="center">⚙️</td><td align="center">⚙️</td><td align="center">⚙️</td><td align="center">–</td></tr>
<tr><td colspan="7" align="center"><h3>Charging</h3></td></tr>
<tr><th>Feature</th><th>5.10</th><th>5.15</th><th>6.1</th><th>6.6</th><th>6.12</th><th>6.18</th></tr>
<tr><td><a href="docs/features.md#bypass-charging">Bypass charging</a> on most phones, runs from the charger without charging the battery; 6.1 and newer phones have it from the factory</td><td align="center">✅</td><td align="center">✅</td><td align="center">not needed</td><td align="center">not needed</td><td align="center">not needed</td><td align="center">not needed</td></tr>
<tr><td><a href="docs/features.md#usb-900ma">900 mA from a computer USB port</a> instead of 500 mA; 1000 mA on OnePlus 11, Open, Ace 2 Pro, OPPO Find N3 and Find X6 Pro</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">–</td></tr>
<tr><td><a href="docs/features.md#pps-55w">Full 55 W USB-C PPS power in every region</a>, on phones that only allow it in some; 6.12 phones already have it</td><td align="center">not needed</td><td align="center">not needed</td><td align="center">✅</td><td align="center">✅</td><td align="center">not needed</td><td align="center">–</td></tr>
<tr><td colspan="7" align="center"><h3>Game controllers</h3>Off unless <code>"controllers": true</code> in the model's file in <code>configs/</code></td></tr>
<tr><th>Feature</th><th>5.10</th><th>5.15</th><th>6.1</th><th>6.6</th><th>6.12</th><th>6.18</th></tr>
<tr><td><a href="docs/features.md#xbox">Xbox controller rumble</a></td><td align="center">✅</td><td align="center">⚙️</td><td align="center">⚙️</td><td align="center">⚙️</td><td align="center">⚙️</td><td align="center">–</td></tr>
<tr><td><a href="docs/features.md#logitech">Logitech racing wheels</a></td><td align="center">⚙️</td><td align="center">⚙️</td><td align="center">⚙️</td><td align="center">⚙️</td><td align="center">⚙️</td><td align="center">–</td></tr>
<tr><td><a href="docs/features.md#switch">Switch Pro and Joy-Con rumble</a></td><td align="center">–</td><td align="center">–</td><td align="center">⚙️</td><td align="center">⚙️</td><td align="center">⚙️</td><td align="center">–</td></tr>
<tr><td><a href="docs/features.md#stadia">Google Stadia controller rumble</a></td><td align="center">–</td><td align="center">–</td><td align="center">–</td><td align="center">⚙️</td><td align="center">⚙️</td><td align="center">–</td></tr>
<tr><td><a href="docs/features.md#switch-2">Nintendo Switch 2 controllers</a>, by USB cable only</td><td align="center">⚙️</td><td align="center">⚙️</td><td align="center">⚙️</td><td align="center">⚙️</td><td align="center">⚙️</td><td align="center">–</td></tr>
<tr><td colspan="7" align="center"><h3>Apps and containers</h3></td></tr>
<tr><th>Feature</th><th>5.10</th><th>5.15</th><th>6.1</th><th>6.6</th><th>6.12</th><th>6.18</th></tr>
<tr><td><a href="https://github.com/ravindu644/Droidspaces-OSS/releases">Droidspaces</a></td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">–</td></tr>
<tr><td><a href="https://docs.kernel.org/userspace-api/ntsync.html">NTSync</a></td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">–</td></tr>
<tr><td><a href="docs/features.md#big-iso">Boot a PC from ISO files over 2.36 GB</a>, shown as a DVD; off unless <code>"big_iso": true</code> in the model's file in <code>configs/</code></td><td align="center">⚙️</td><td align="center">⚙️</td><td align="center">⚙️</td><td align="center">⚙️</td><td align="center">⚙️</td><td align="center">–</td></tr>
<tr><td><a href="https://github.com/Sakion-Team/Re-Kernel">Re-Kernel module</a></td><td align="center">⚙️</td><td align="center">⚙️</td><td align="center">⚙️</td><td align="center">⚙️</td><td align="center">⚙️</td><td align="center">–</td></tr>
<tr><td colspan="7" align="center"><h3>Compatibility</h3></td></tr>
<tr><th>Feature</th><th>5.10</th><th>5.15</th><th>6.1</th><th>6.6</th><th>6.12</th><th>6.18</th></tr>
<tr><td><a href="docs/features.md#kmi-check">KMI check</a> vs tree ABI and stock drivers</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td></tr>
<tr><td><a href="docs/features.md#magisk-warning">The installer warns when it finds Magisk</a>; cancelling there flashes nothing and is reported as failed</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td></tr>
</table>

## Building

Fork the repo, then Actions → pick the workflow for your root → Run workflow. The kernel ZIPs are the run's artifacts.

| Root | Workflow |
|---|---|
| KernelSU Next | Build and Release OnePlus Kernels (KernelSU Next) |
| SukiSU Nova | Build and Release OnePlus Kernels (SukiSU) |
| BakaSU | Build and Release OnePlus Kernels (BakaSU) |
| FinaSU | Build and Release OnePlus Kernels (FinaSU) |
| KernelSU | Build and Release OnePlus Kernels (KernelSU) |

The first run needs `mirror_toolchains` ticked to fill this repo's toolchain cache.

Trying other compiler flags in the code? Start the branch name with `test`: it then reads the build caches but does not overwrite them.

To publish a release, tick `make_release`: on a manager's workflow for that manager's release, or on Build and Release OnePlus Kernels (all root managers) for one release with every ticked manager.

For the OnePlus 16, pick `android17-6.18` as `op_model` in any of these workflows: it builds the stock kernel with root, and with root and SUSFS. Nobody has reported booting it yet. A release needs at least one other kernel next to it.

To see a release before publishing it, run Release dry run on a finished build: it writes the notes and file list to the run's summary, without a tag or a release.

## Credits

- **Root:** [KernelSU](https://github.com/tiann/KernelSU) (tiann), [KernelSU Next](https://github.com/KernelSU-Next/KernelSU-Next), [SukiSU Nova](https://github.com/SukiSU-Nova/SukiSU-Nova), [BakaSU](https://github.com/Baka-SU/BakaSU), [FinaSU](https://github.com/LyraVoid/FinaSU) and their developers
- **Hiding:** [SUSFS](https://gitlab.com/simonpunk/susfs4ksu) (simonpunk) · [SUSFS module](https://github.com/sidex15/susfs4ksu-module) (sidex15) · [NoMount Suite](https://github.com/Bouteillepleine/NoMount-Suite) and contributors, built on [maxsteeel/nomount](https://github.com/maxsteeel/nomount) · [VPNHide Next](https://github.com/soranerai/vpnhide_next) and its [kernel backend](https://github.com/soranerai/vpnhide_next_backend) (soranerai), built on [VPNHide](https://github.com/okhsunrog/vpnhide) (okhsunrog)
- **Speed:** [BORE](https://github.com/firelzrd/bore-scheduler) and [ADIOS](https://github.com/firelzrd/adios) (Masahito Suzuki, firelzrd) · [BBRv3](https://github.com/google/bbr/tree/v3) (Google's BBR team: Neal Cardwell, Yuchung Cheng and others; backport by fatalcoder524) · patches by [Sultan Alsawaf](https://github.com/kerneltoast), [Panchajanya1999](https://github.com/Panchajanya1999), [ztc1997](https://github.com/ztc1997), Arjan van de Ven and others
- **Features:** [NTSync](https://docs.kernel.org/userspace-api/ntsync.html) (Elizabeth Figura, CodeWeavers; Android backport by [luigimak](https://github.com/luigimak)) · [Droidspaces](https://github.com/ravindu644/Droidspaces-OSS) (Ravindu Deshan, ravindu644; SYSVIPC patches by [nullptr-t-oss](https://github.com/nullptr-t-oss) and [lateautumn233](https://github.com/lateautumn233)) · [Baseband-guard](https://github.com/vc-teahouse/Baseband-guard) (vc-teahouse) · [Re-Kernel](https://github.com/Sakion-Team/Re-Kernel) (Sakion Team)
- **Building:** [OnePlusOSS](https://github.com/OnePlusOSS) (kernel source) · [WildKernels/OnePlus_KernelSU_SUSFS](https://github.com/WildKernels/OnePlus_KernelSU_SUSFS) (fatalcoder524) · [AnyKernel3](https://github.com/osm0sis/AnyKernel3) (osm0sis and contributors) · [ZyC Clang](https://github.com/ZyCromerZ/Clang) (ZyCromerZ), the base of [our Clang fork](https://github.com/Bouteillepleine/Clang) · [ccache-ECS](https://github.com/cctv18/ccache-ECS) (cctv18)
- **Testing:** community testers and contributors

## License

[GPL-2.0](LICENSE), the same license as the kernel. NoMount Suite is a separate project with [its own license](https://github.com/Bouteillepleine/NoMount-Suite).
