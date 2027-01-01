<div align="center">

# 欧加真通用内核：一加 / OPPO / 真我 / POCO
## KernelSU / KernelSU Next / SukiSU / BakaSU / FinaSU + SUSFS 2.4

[English](README.md) | **简体中文**

[![Latest Release](https://img.shields.io/github/v/release/Bouteillepleine/OPlus-Kernels_SUSFS_NMS?include_prereleases&filter=nm*&style=for-the-badge&logo=github&label=Latest%20Release&color=6C4AB6)](https://github.com/Bouteillepleine/OPlus-Kernels_SUSFS_NMS/releases)
[![Downloads](https://img.shields.io/github/downloads/Bouteillepleine/OPlus-Kernels_SUSFS_NMS/total?style=for-the-badge&logo=icloud&logoColor=white&label=Downloads&color=2E8B57)](https://github.com/Bouteillepleine/OPlus-Kernels_SUSFS_NMS/releases)
[![Build](https://img.shields.io/github/actions/workflow/status/Bouteillepleine/OPlus-Kernels_SUSFS_NMS/build-kernel-all.yml?style=for-the-badge&logo=githubactions&logoColor=white&label=Build)](https://github.com/Bouteillepleine/OPlus-Kernels_SUSFS_NMS/actions)
[![SUSFS](https://img.shields.io/badge/SUSFS-v2.4.0-C2410C?style=for-the-badge)](https://gitlab.com/simonpunk/susfs4ksu)
[![Stars](https://img.shields.io/github/stars/Bouteillepleine/OPlus-Kernels_SUSFS_NMS?style=for-the-badge&logo=github&color=E3B341)](https://github.com/Bouteillepleine/OPlus-Kernels_SUSFS_NMS/stargazers)
[![Website](https://img.shields.io/badge/Website-bouteillepleine.github.io-0A7EA4?style=for-the-badge&logo=googlechrome&logoColor=white)](https://bouteillepleine.github.io/)

</div>

适用于一加、OPPO 与真我手机和平板（ColorOS、OxygenOS、realme UI），每个 KMI 代一个内核，root 管理器任选。

> [!WARNING]
> 招募测试者：必须备有自己系统版本的原厂 `boot.img`，并能使用 fastboot。自定义内核可能导致硬件密钥认证失效，解锁 Bootloader 会**清除全部数据**。
>
> **刷过了吗？[点此反馈](https://github.com/Bouteillepleine/OPlus-Kernels_SUSFS_NMS/issues/new?template=test.yml)**，无论正常还是无限重启。

| ⬇️ 获取内核 | 📲 安装 |
|---|---|
| 1. 在[内核](#内核)中找到你的机型并核对 `uname -r`<br>2. 打开[最新 Release](https://github.com/Bouteillepleine/OPlus-Kernels_SUSFS_NMS/releases/latest)<br>3. 下载同一 root 管理器的 ZIP 与应用 | 1. 将原厂 `boot.img` 与 `uname -a` 保存到电脑，每次 OTA 后重新保存<br>2. 用 [Kernel Flasher](https://github.com/fatalcoder524/KernelFlasher/releases) 刷入 ZIP<br>3. 安装管理器应用<br>4. 重启，打开管理器，再重启一次 |

国行一加，系统是 ColorOS 17？[请先检查 fastboot](#coloros17-fastboot)。

手机无法启动？不要同意清除数据，请先用备份执行 `fastboot flash boot boot.img`。

运行良好？欢迎给本仓库点个 ⭐ Star，让更多人能找到它们。谢谢！

## 功能

- 👑 **Root：** KernelSU、KernelSU Next、SukiSU Nova、BakaSU 或 FinaSU
- 🫥 **隐藏：** SUSFS v2.4.0，以及无需挂载即可加载模块的 NoMount
- 🛡️ **安全：** 26 至 44 个高危 CVE 修复，并保留谷歌的内核防护
- 🔋 **续航：** 临近闹钟时更快休眠
- 🔌 **充电：** 电脑 USB 口 900 mA，所有地区均支持 55 W PPS，5.10 与 5.15 支持旁路充电
- 🚀 **性能：** BORE、ADIOS、BBRv3、一加官方性能配置、AutoFDO、更快的内存清理
- 📦 **应用：** Droidspaces、NTSync、WireGuard
- ✅ **检查：** 发布前每个内核都与原厂驱动对比
- ⚙️ **可选：** 游戏手柄、大型 ISO 启动、NTFS 磁盘、KPM 模块、USB 网络与串口适配器、AmneziaWG、Re-Kernel、VPNHide、仅在连接电脑时开启 USB 调试：[如何开启](#可选功能)

并非每个内核都包含全部功能：[完整功能表](docs/features_zh.md)。一加 16 的内核是原厂内核加 root，或加 root 与 SUSFS。

## 内核

先确认机型，再用 `uname -r` 核对内核版本，两项都对应才能刷入。括号内为国行型号。

<table>
<tr><td><h3>OPlus-5.10 · <code>5.10.*-android12-*</code></h3>一加 10 Pro（NE2210）、一加 Ace（PGKM10）、一加 Ace Pro（PGP110）、一加 Ace 竞速版（PGZ110）、一加 Ace 2（PHK110）、一加 Ace 2V（PHP110）<br>OPPO Find X5 Pro 天玑版（PFFM20）、OPPO Find N2（PGU110）、OPPO Find N2 Flip（PGT110）、OPPO Reno8 Pro+（PFZM10）、OPPO Reno9 Pro（PGX110）、OPPO Reno9 Pro+（PGW110）、OPPO Reno10 Pro（PHV110）、OPPO Reno10 Pro+（PHU110）、OPPO Reno11 Pro（PJJ110）、OPPO Pad 2（OPD2201）<br>海外版：一加 10T、一加 11R、一加 10R、一加 Nord 3、一加平板（2023）、一加 Pad Go、OPPO Find X5 Pro</td></tr>
<tr><td><h3>OPlus-5.15 · <code>5.15.*-android13-*</code></h3>一加 11（PHB110）、一加 Ace 2 Pro（PJA110）、一加 Ace 3（PJE110）<br>OPPO Find N3（PHN110）、OPPO Find X6 Pro（PGEM10）、OPPO K12（PJR110）、OPPO K12 Plus（PKS110）、OPPO PLL110<br>海外版：一加 12R、一加 Open、一加 Nord CE4</td></tr>
<tr><td><h3>OPlus-6.1 · <code>6.1.*-android14-*</code>（高通）</h3>一加 12（PJD110）、一加 Ace 3 Pro（PJX110）、一加 Ace 3V（PJF110）、一加 Ace 5（PKG110）、一加平板 Pro（OPD2404）、一加 Turbo 6V（PLY110）<br>OPPO Find X7 Ultra（PHY110）、OPPO K12s（PLD110）、OPPO Pad 3 Pro（OPD2401）<br>真我 GT5 Pro（RMX3888）、真我 GT6（RMX3800）<br>海外版：一加 13R、一加 Nord 4、一加 Nord 5、一加 Nord CE6、一加平板 2（骁龙版）、OPPO K13 5G</td></tr>
<tr><td><h3>OPlus-6.1-MTK · <code>6.1.*-android14-*</code>（联发科）</h3>一加 Ace 5 竞速版（PLF110）、一加 Turbo 6X（未验证）、一加平板（OPD2407）<br>OPPO K15（PYD110）<br>海外版：一加 Nord CE5、一加 Pad Go 2、OPPO Reno16 F、真我 16 Pro、真我 GT7（RMX5061）</td></tr>
<tr><td><h3>OPlus-6.6 · <code>6.6.*-android15-*</code></h3>一加 13（PJZ110）、一加 13T（PKX110）、一加 Ace 5 Pro（PKR110）、一加 Ace 5 至尊版（PLC110）、一加 Ace 6（PLQ110）、一加 Turbo 6（PLU110）、一加平板 2（天玑版，未验证）、一加平板 2 Pro（OPD2413）<br>OPPO Find N5（PKH110）、OPPO Find X8（PKB110）、OPPO Find X8 Pro（PKC110）、OPPO Find X8 Ultra（PKJ110）、OPPO Find X8s（PKT110）、OPPO Find X8s+（PLB110）、OPPO Reno14 Pro（PKZ110）、OPPO Reno15 Pro（PLV110）、OPPO Reno15c（PMD110）、OPPO Reno16（PMM110）、OPPO Reno16 Pro（PMK110）、OPPO K13 Turbo（PLM110）、OPPO K13 Turbo Pro（PLE110）、OPPO K15 Pro（PMH110）、OPPO K15 Pro+（PMG110）、OPPO Pad 4 Pro（OPD2409）、OPPO Pad 5（OPD2506）<br>真我 GT7（RMX6688，未验证）、真我 GT7 Pro（RMX5010）<br>海外版：一加 13S、一加 Nord 6、一加平板 3、OPPO Find X9s、OPPO Reno15 5G、真我 16 Pro+、真我 GT7T</td></tr>
<tr><td><h3>OPlus-6.12-GEN5 · <code>6.12.*-android16-5-*</code></h3>一加 15（PLK110）、一加 15T（PLZ110）、一加 Ace 6T（PLR110）<br>OPPO Find N6（PLP110）、OPPO Find X9（PLJ110）、OPPO Find X9 Pro（PLG110）<br>真我 GT8 Pro（RMX5200）、真我 Neo8（RMX8899）<br>海外版：一加 15R</td></tr>
<tr><td><h3>OPlus-6.12-GEN6 · <code>6.12.*-android16-6-*</code></h3>一加 15（PLK110）、一加 15T（PLZ110）、一加 Ace 6T（PLR110）、一加 Ace 6 至尊版（PMB110）、一加平板 3 Pro（OPD2513）<br>OPPO Find N6（PLP110）、OPPO Find X9（PLJ110）、OPPO Find X9 Pro（PLG110）、OPPO Find X9 Ultra（PMA110）、OPPO Find X9s Pro（PME110）、OPPO Pad 5 Pro（OPD2511）、OPPO Pad Mini（OPD2515）<br>真我 GT8 Pro（RMX5200）、真我 Neo8（RMX8899）<br>海外版：一加 15R、一加平板 4</td></tr>
<tr><td><h3>OPlus-6.18 · <code>6.18.*-android17-*</code>（<a href="#一加-16招募测试者">招募测试者</a>）</h3>一加 16（PYB110）<br></td></tr>
</table>

同时列在两个 6.12 内核下的机型：GEN5 对应 16.0.10.50x 及更早的 Android 16；GEN6 对应 Android 17，以及 16.0.10.600 起的最后几版国际版 Android 16（GT8 Pro 为 16.0.9.404 起）。

<details>
<summary><b>可能可用的 POCO 机型</b></summary>

这些机型的原厂驱动与我们的内核匹配。刷入时安装程序会显示警告。原厂内核名称：[docs/uname.md](docs/uname.md#poco)。

- `OPlus-5.10`：F4 GT、F5、F5 Pro、X6 5G、M6 Pro 5G、Pad、Pad 5G
- `OPlus-5.15`：F6 Pro、Pad C1
- `OPlus-6.6`：F7、F7 Ultra、F8 Pro、X8、X8s、M7 5G、M8 5G、M8 Power 5G、C85x 5G
- `OPlus-6.12-GEN6`：F8 Ultra、F9 Pro、F9 Ultra

</details>

<a id="coloros17-fastboot"></a>

<details>
<summary><b>Bootloader 未经批准的 ColorOS 17 国行机型</b></summary>

ColorOS 17 会阻止国行机型进入 fastboot，除非 Bootloader 是经一加官方批准解锁的。刷入国际版、欧版或印度版固件也一样。非国行机型不受影响。

受影响机型：一加 11、12、13、13T、Ace 3、Ace 3V、Ace 3 Pro、Ace 5、Ace 5 Pro、平板 Pro、平板 2 Pro。

没有 fastboot，内核无法启动时就无法刷回原厂 `boot.img`。刷入内核前：

1. **检查：** 执行 `adb reboot bootloader`。停留在 fastboot 界面则无需处理；手机自动重启则继续。
2. **获取旧版 Bootloader：** 按系统设置中显示的型号，从其最后一版 ColorOS 16 或 OxygenOS 16 固件中提取 `abl.img`，方法见[指南](https://github.com/yashaswee-exe/AndroidGuides/wiki/Fixing-bootloader-on-ColorOS17)。其他型号的 `abl` 可能导致变砖。
3. **刷入：** 依次执行 `adb reboot fastboot`、`fastboot flash abl abl.img`、`fastboot reboot`。
4. **再次检查：** 重复第 1 步，然后刷入内核。

只需刷入 `abl`，不需要 `engineering_cdt`。每次系统更新后都要重做。国行 Ace 5 竞速版和一加平板（OPD2407）同样受限，但此方法对它们无效。

</details>

### 一加 16：招募测试者

仅适用于国行 PYB110，系统 17.0.2.301 或 302。目前还没有人确认能启动：请先阅读[指南](docs/oneplus16_zh.md)，再[告诉我们](https://github.com/Bouteillepleine/OPlus-Kernels_SUSFS_NMS/issues/new?template=test.yml)结果。

### Play Integrity 与内核名称

Play Integrity 无法通过？设置你自己固件的内核名称：[方法](docs/play-integrity_zh.md)。

## 构建

先 fork 本仓库，然后 Actions → 选择对应 root 的工作流 → Run workflow。首次运行需勾选 `mirror_toolchains`。[更多](docs/building_zh.md)

### 可选功能

我们发布的版本默认不包含这些功能，构建时按需开启。

| 功能 | 作用 | 开启方法 |
|---|---|---|
| [USB 网络](docs/features_zh.md#usb-internet)与[串口适配器](docs/features_zh.md#usb-serial) | 使用其他安卓手机或 4G 网卡的网络，支持 CH341 和 CP210x 适配器 | 勾选 `usb_tether_module` |
| [仅在连接电脑时开启 USB 调试](docs/features_zh.md#usb-debugging) | 拔线或接充电器时自动关闭 | 勾选 `usb_adb_module` |
| [AmneziaWG](https://github.com/amnezia-vpn/amneziawg-linux-kernel-module) | 为其 VPN 应用提供内核模式 | 勾选 `amneziawg_module` |
| [Re-Kernel](https://github.com/Sakion-Team/Re-Kernel) | 配合 NoActive 等墓碑应用 | 勾选 `rekernel_module` |
| [VPNHide](https://github.com/soranerai/vpnhide_next) | 对应用隐藏 VPN，需安装其应用 | 勾选 `enable_vpnhide` |
| [-O3](docs/features_zh.md#optimization-level) | 更强的编译优化 | `optimize_level` |
| [游戏手柄](docs/features_zh.md#游戏手柄) | 手柄震动、罗技方向盘、Switch 2 手柄 | `"controllers": true` |
| [大型 ISO 启动](docs/features_zh.md#big-iso) | 用超过 2.36 GB 的 ISO 文件启动电脑 | `"big_iso": true` |
| [NTFS 磁盘](docs/features_zh.md#ntfs) | 以 root 读写 Windows 磁盘，5.10 不支持 | `"ntfs": true` |
| [KPM 模块](docs/features_zh.md#kpm) | 加载内核模块，无需在手机上修补内核 | `"kpm": true` |

需勾选的选项在 Run workflow 表单中，最后四项写在 `configs/` 中对应内核的文件里。一加 16 仅支持 USB 调试模块。

## 致谢

<details>
<summary><b>这些内核用到的所有项目与作者</b></summary>

- **Root：** [KernelSU](https://github.com/tiann/KernelSU)（tiann）、[KernelSU Next](https://github.com/KernelSU-Next/KernelSU-Next)、[SukiSU Nova](https://github.com/SukiSU-Nova/SukiSU-Nova)、[BakaSU](https://github.com/Baka-SU/BakaSU)、[FinaSU](https://github.com/LyraVoid/FinaSU) 及其开发者
- **隐藏：** [SUSFS](https://gitlab.com/simonpunk/susfs4ksu)（simonpunk）· [SUSFS 模块](https://github.com/sidex15/susfs4ksu-module)（sidex15）· [NoMount Suite](https://github.com/Bouteillepleine/NoMount-Suite) 及贡献者，基于 [maxsteeel/nomount](https://github.com/maxsteeel/nomount) · [VPNHide Next](https://github.com/soranerai/vpnhide_next) 及其[内核后端](https://github.com/soranerai/vpnhide_next_backend)（soranerai），基于 [VPNHide](https://github.com/okhsunrog/vpnhide)（okhsunrog）
- **性能：** [BORE](https://github.com/firelzrd/bore-scheduler) 与 [ADIOS](https://github.com/firelzrd/adios)（Masahito Suzuki，firelzrd）· [BBRv3](https://github.com/google/bbr/tree/v3)（Google BBR 团队：Neal Cardwell、Yuchung Cheng 等；由 fatalcoder524 移植）· 补丁来自 [Sultan Alsawaf](https://github.com/kerneltoast)、[Panchajanya1999](https://github.com/Panchajanya1999)、[ztc1997](https://github.com/ztc1997)、Arjan van de Ven 等
- **功能：** [NTSync](https://docs.kernel.org/userspace-api/ntsync.html)（Elizabeth Figura，CodeWeavers；Android 移植由 [luigimak](https://github.com/luigimak) 完成）· [Droidspaces](https://github.com/ravindu644/Droidspaces-OSS)（Ravindu Deshan，ravindu644；SYSVIPC 补丁由 [nullptr-t-oss](https://github.com/nullptr-t-oss) 与 [lateautumn233](https://github.com/lateautumn233) 提供）· [Baseband-guard](https://github.com/vc-teahouse/Baseband-guard)（vc-teahouse）· [Re-Kernel](https://github.com/Sakion-Team/Re-Kernel)（Sakion Team）· [KPatch-Next-EXP](https://github.com/741afb7/KPatch-Next-EXP) 及[其模块](https://github.com/741afb7/KPatch-Next-Module-EXP)（741afb7），基于 [KPatch-Next](https://github.com/KernelSU-Next/KPatch-Next) 及[其模块](https://github.com/KernelSU-Next/KPatch-Next-Module)（rifsxd，KOWX712）与 [KernelPatch](https://github.com/bmax121/KernelPatch)（bmax121，Admirepowered），以及各项目的贡献者
- **构建：** [OnePlusOSS](https://github.com/OnePlusOSS)（内核源码）· [WildKernels/OnePlus_KernelSU_SUSFS](https://github.com/WildKernels/OnePlus_KernelSU_SUSFS)（fatalcoder524）· [AnyKernel3](https://github.com/osm0sis/AnyKernel3)（osm0sis 及贡献者）· [ZyC Clang](https://github.com/ZyCromerZ/Clang)（ZyCromerZ），[我们的 Clang 分支](https://github.com/Bouteillepleine/Clang)以其为基础 · [ccache-ECS](https://github.com/cctv18/ccache-ECS)（cctv18）
- **测试：** 社区测试者与贡献者

</details>

## 许可证

[GPL-2.0](LICENSE)，与内核相同。NoMount Suite 是独立项目，使用[其自己的许可证](https://github.com/Bouteillepleine/NoMount-Suite)。
