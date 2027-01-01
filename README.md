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

One kernel per Android kernel line for OnePlus, OPPO and Realme phones and tablets, with the root manager you like.

> [!WARNING]
> Test builds. A custom kernel can break hardware key attestation, and unlocking the bootloader wipes your data. Save your stock `boot.img` and `uname -a` on a computer first, and again after every OTA.
>
> **Tried one? [Press here to tell us](https://github.com/Bouteillepleine/OPlus-Kernels_SUSFS_NMS/issues/new?template=test.yml)**, if it works and if it bootloops.

| ⬇️ Get a kernel | 📲 Install |
|---|---|
| 1. Find your phone and `uname -r` in [Kernels](#kernels)<br>2. Open the [latest release](https://github.com/Bouteillepleine/OPlus-Kernels_SUSFS_NMS/releases/latest)<br>3. Take the ZIP and the app of one root manager | 1. Flash the ZIP with [Kernel Flasher](https://github.com/fatalcoder524/KernelFlasher/releases)<br>2. Install the app<br>3. Reboot, open the app, reboot again |

OnePlus made for China, on ColorOS 17? [Check fastboot first](#coloros17-fastboot).

Phone does not start? Do not accept a data wipe. Run `fastboot flash boot boot.img` with your backup first.

Works well? A ⭐ star on this repo helps other people find these kernels. Thank you!

## Features

- 👑 **Root:** KernelSU, KernelSU Next, SukiSU Nova, BakaSU or FinaSU
- 🫥 **Hiding:** SUSFS v2.4.0, and NoMount, which loads modules without mounts
- 🛡️ **Security:** 26 to 44 critical CVE fixes, and Google's kernel protections stay on
- 🔋 **Battery:** falls asleep sooner around alarms
- 🔌 **Charging:** 900 mA from a computer, 55 W PPS in every region, bypass charging on 5.10 and 5.15
- 🚀 **Speed:** BORE, ADIOS, BBRv3, OnePlus's own speed profile, AutoFDO, quicker memory cleanup
- 📦 **Apps:** Droidspaces, NTSync, WireGuard
- ✅ **Checked:** every kernel is compared with the stock drivers before release
- ⚙️ **Optional:** game controllers, big ISO boot, NTFS drives, KPM modules, USB internet and serial adapters, AmneziaWG, Re-Kernel, VPNHide, USB debugging only on a PC: [how to get them](#options)

Not every kernel has all of it: [full table](docs/features.md). The OnePlus 16 kernel is the stock one with root, or root and SUSFS.

## Kernels

Your phone and your `uname -r` both have to match.

<table>
<tr><td><h3>OPlus-5.10 · <code>5.10.*-android12-*</code></h3>OnePlus 10 Pro, 10T, 11R, 10R, Ace, Ace Pro, Ace Racing, Ace 2, Ace 2V, Nord 3, Pad (2023), Pad Go<br>OPPO Find X5 Pro, Find X5 Pro (Dimensity), Find N2, Find N2 Flip, Reno 8 Pro+, Reno 9 Pro, Reno 9 Pro+, Reno 10 Pro (PHV110), Reno 10 Pro+, Reno 11 Pro (PJJ110), Pad 2</td></tr>
<tr><td><h3>OPlus-5.15 · <code>5.15.*-android13-*</code></h3>OnePlus 11, 12R, Ace 2 Pro, Ace 3, Open, Nord CE4<br>OPPO Find N3, Find X6 Pro, K12, K12 Plus, PLL110</td></tr>
<tr><td><h3>OPlus-6.1 · <code>6.1.*-android14-*</code> (Snapdragon)</h3>OnePlus 12, 13R, Ace 3 Pro, Ace 3V, Ace 5, Nord 4, Nord 5, Nord CE6, Pad Pro, Pad 2, Turbo 6V<br>OPPO Find X7 Ultra, K12s, K13 5G, Pad 3 Pro<br>Realme GT5 Pro, GT6</td></tr>
<tr><td><h3>OPlus-6.1-MTK · <code>6.1.*-android14-*</code> (MediaTek)</h3>OnePlus Ace 5 Racing, Nord CE5, Turbo 6X (unverified), Pad (MT6897), Pad Go 2<br>OPPO Reno 16 F, K15<br>Realme 16 Pro, GT7 (RMX5061)</td></tr>
<tr><td><h3>OPlus-6.6 · <code>6.6.*-android15-*</code></h3>OnePlus 13, 13S, 13T, Ace 5 Pro, Ace 5 Ultra, Ace 6, Turbo 6, Nord 6, Pad 2 (MT6991, unverified), Pad 2 Pro, Pad 3<br>OPPO Find N5, Find X8, Find X8 Pro, Find X8 Ultra, Find X8s, Find X8s+, Find X9s, Reno 14 Pro, Reno 15 5G, Reno 15 Pro, Reno 15c, Reno 16, Reno 16 Pro, K13 Turbo, K13 Turbo Pro, K15 Pro, K15 Pro+, Pad 4 Pro, Pad 5 (OPD2506)<br>Realme 16 Pro+, GT7 (China, RMX6688, unverified), GT7 Pro, GT7T</td></tr>
<tr><td><h3>OPlus-6.12-GEN5 · <code>6.12.*-android16-5-*</code></h3>OnePlus 15, 15R, 15T, Ace 6T<br>OPPO Find N6, Find X9, Find X9 Pro<br>Realme GT8 Pro, Neo 8</td></tr>
<tr><td><h3>OPlus-6.12-GEN6 · <code>6.12.*-android16-6-*</code></h3>OnePlus 15, 15R, 15T, Ace 6T, Ace 6 Ultra, Pad 3 Pro, Pad 4<br>OPPO Find N6, Find X9, Find X9 Pro, Find X9 Ultra, Find X9s Pro, Pad 5 Pro, Pad Mini<br>Realme GT8 Pro, Neo 8</td></tr>
<tr><td><h3>OPlus-6.18 · <code>6.18.*-android17-*</code> (<a href="#oneplus-16-testers-wanted">testers wanted</a>)</h3>OnePlus 16<br></td></tr>
</table>

Phones under both 6.12 kernels: GEN5 is Android 16 up to 16.0.10.50x. GEN6 is Android 17 and the last global Android 16 builds, from 16.0.10.600 (GT8 Pro from 16.0.9.404).

<details>
<summary><b>POCO phones that may work</b></summary>

The stock drivers of these phones fit our kernels. The installer shows a warning. Stock kernel names: [docs/uname.md](docs/uname.md#poco).

- `OPlus-5.10`: F4 GT, F5, F5 Pro, X6 5G, M6 Pro 5G, Pad, Pad 5G
- `OPlus-5.15`: F6 Pro, Pad C1
- `OPlus-6.6`: F7, F7 Ultra, F8 Pro, X8, X8s, M7 5G, M8 5G, M8 Power 5G, C85x 5G
- `OPlus-6.12-GEN6`: F8 Ultra, F9 Pro, F9 Ultra

</details>

<a id="coloros17-fastboot"></a>

<details>
<summary><b>Chinese phones on ColorOS 17 with unapproved bootloader</b></summary>

ColorOS 17 blocks fastboot on phones made for China, unless OnePlus approved the bootloader unlock. Global, EU or Indian firmware on them doesn't change that. Phones made for other regions are fine.

Affected: OnePlus 11, 12, 13, 13T, Ace 3, Ace 3V, Ace 3 Pro, Ace 5, Ace 5 Pro, Pad Pro, Pad 2 Pro.

Without fastboot, you can't flash your stock `boot.img` back if a kernel doesn't start. Before you flash:

1. **Check:** run `adb reboot bootloader`. If the fastboot screen stays, you're done. If the phone restarts, go on.
2. **Get the old bootloader:** take `abl.img` from the last ColorOS 16 or OxygenOS 16 of the model shown in Settings. The [guide](https://github.com/yashaswee-exe/AndroidGuides/wiki/Fixing-bootloader-on-ColorOS17) shows how. An `abl` from another model can brick the phone.
3. **Flash it:** `adb reboot fastboot`, then `fastboot flash abl abl.img`, then `fastboot reboot`.
4. **Check again** with step 1, then flash the kernel.

You only need `abl`, not `engineering_cdt`. Repeat after each system update. The Chinese Ace 5 Racing and Pad (OPD2407) are blocked too, but this doesn't work on them.

</details>

### OnePlus 16: testers wanted

For the Chinese model (PYB110) on 17.0.2.301 or 302. Nobody has confirmed yet that it starts: read the [guide](docs/oneplus16.md) first, then [tell us](https://github.com/Bouteillepleine/OPlus-Kernels_SUSFS_NMS/issues/new?template=test.yml).

### Kernel name for Play Integrity

Play Integrity fails? Set the kernel name of your own firmware: [how to](docs/play-integrity.md).

## Building

Fork the repo, then Actions → the workflow for your root → Run workflow. Tick `mirror_toolchains` the first time. [More](docs/building.md)

### Options

These are off in our releases. Turn on what you want when you build.

| Option | What it does | Turn it on |
|---|---|---|
| [USB internet](docs/features.md#usb-internet) and [serial adapters](docs/features.md#usb-serial) | Internet from another Android phone or 4G stick, CH341 and CP210x adapters | tick `usb_tether_module` |
| [USB debugging only on a PC](docs/features.md#usb-debugging) | Turns it off when unplugged or on a charger | tick `usb_adb_module` |
| [AmneziaWG](https://github.com/amnezia-vpn/amneziawg-linux-kernel-module) | Kernel mode for the VPN app | tick `amneziawg_module` |
| [Re-Kernel](https://github.com/Sakion-Team/Re-Kernel) | Helps app freezers such as NoActive | tick `rekernel_module` |
| [VPNHide](https://github.com/soranerai/vpnhide_next) | Hides a VPN from apps, needs its own app | tick `enable_vpnhide` |
| [-O3](docs/features.md#optimization-level) | Stronger compiler optimization | `optimize_level` |
| [Game controllers](docs/features.md#game-controllers) | Rumble, Logitech wheels, Switch 2 controllers | `"controllers": true` |
| [Big ISO boot](docs/features.md#big-iso) | Start a PC from ISO files over 2.36 GB | `"big_iso": true` |
| [NTFS drives](docs/features.md#ntfs) | Read and write Windows drives as root, not on 5.10 | `"ntfs": true` |
| [KPM modules](docs/features.md#kpm) | Load kernel modules without patching the kernel on the phone | `"kpm": true` |

The ones you tick are in the Run workflow form. The last four go in your kernel's file in `configs/`. The OnePlus 16 kernel supports only the USB debugging module.

## Credits

<details>
<summary><b>Everyone whose work is in these kernels</b></summary>

- **Root:** [KernelSU](https://github.com/tiann/KernelSU) (tiann), [KernelSU Next](https://github.com/KernelSU-Next/KernelSU-Next), [SukiSU Nova](https://github.com/SukiSU-Nova/SukiSU-Nova), [BakaSU](https://github.com/Baka-SU/BakaSU), [FinaSU](https://github.com/LyraVoid/FinaSU) and their developers
- **Hiding:** [SUSFS](https://gitlab.com/simonpunk/susfs4ksu) (simonpunk) · [SUSFS module](https://github.com/sidex15/susfs4ksu-module) (sidex15) · [NoMount Suite](https://github.com/Bouteillepleine/NoMount-Suite) and contributors, built on [maxsteeel/nomount](https://github.com/maxsteeel/nomount) · [VPNHide Next](https://github.com/soranerai/vpnhide_next) and its [kernel backend](https://github.com/soranerai/vpnhide_next_backend) (soranerai), built on [VPNHide](https://github.com/okhsunrog/vpnhide) (okhsunrog)
- **Speed:** [BORE](https://github.com/firelzrd/bore-scheduler) and [ADIOS](https://github.com/firelzrd/adios) (Masahito Suzuki, firelzrd) · [BBRv3](https://github.com/google/bbr/tree/v3) (Google's BBR team: Neal Cardwell, Yuchung Cheng and others; backport by fatalcoder524) · patches by [Sultan Alsawaf](https://github.com/kerneltoast), [Panchajanya1999](https://github.com/Panchajanya1999), [ztc1997](https://github.com/ztc1997), Arjan van de Ven and others
- **Features:** [NTSync](https://docs.kernel.org/userspace-api/ntsync.html) (Elizabeth Figura, CodeWeavers; Android backport by [luigimak](https://github.com/luigimak)) · [Droidspaces](https://github.com/ravindu644/Droidspaces-OSS) (Ravindu Deshan, ravindu644; SYSVIPC patches by [nullptr-t-oss](https://github.com/nullptr-t-oss) and [lateautumn233](https://github.com/lateautumn233)) · [Baseband-guard](https://github.com/vc-teahouse/Baseband-guard) (vc-teahouse) · [Re-Kernel](https://github.com/Sakion-Team/Re-Kernel) (Sakion Team) · [KPatch-Next-EXP](https://github.com/741afb7/KPatch-Next-EXP) and [its module](https://github.com/741afb7/KPatch-Next-Module-EXP) (741afb7), based on [KPatch-Next](https://github.com/KernelSU-Next/KPatch-Next) and [its module](https://github.com/KernelSU-Next/KPatch-Next-Module) (rifsxd, KOWX712) and [KernelPatch](https://github.com/bmax121/KernelPatch) (bmax121, Admirepowered), and their contributors
- **Building:** [OnePlusOSS](https://github.com/OnePlusOSS) (kernel source) · [WildKernels/OnePlus_KernelSU_SUSFS](https://github.com/WildKernels/OnePlus_KernelSU_SUSFS) (fatalcoder524) · [AnyKernel3](https://github.com/osm0sis/AnyKernel3) (osm0sis and contributors) · [ZyC Clang](https://github.com/ZyCromerZ/Clang) (ZyCromerZ), the base of [our Clang fork](https://github.com/Bouteillepleine/Clang) · [ccache-ECS](https://github.com/cctv18/ccache-ECS) (cctv18)
- **Testing:** community testers and contributors

</details>

## License

[GPL-2.0](LICENSE), the same license as the kernel. NoMount Suite is a separate project with [its own license](https://github.com/Bouteillepleine/NoMount-Suite).
