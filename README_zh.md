<div align="center">

# OnePlus / OPPO / Realme / POCO Kernels
## KSU / KSU_Next / BakaSU / SukiSU / FinaSU / SUSFS 2.4

[English](README.md) | **简体中文**

[![Latest Release](https://img.shields.io/github/v/release/Bouteillepleine/OPlus-Kernels_SUSFS_NMS?include_prereleases&filter=nm*&style=for-the-badge&logo=github&label=Latest%20Release&color=6C4AB6)](https://github.com/Bouteillepleine/OPlus-Kernels_SUSFS_NMS/releases)
[![Downloads](https://img.shields.io/github/downloads/Bouteillepleine/OPlus-Kernels_SUSFS_NMS/total?style=for-the-badge&logo=icloud&logoColor=white&label=Downloads&color=2E8B57)](https://github.com/Bouteillepleine/OPlus-Kernels_SUSFS_NMS/releases)
[![Build](https://img.shields.io/github/actions/workflow/status/Bouteillepleine/OPlus-Kernels_SUSFS_NMS/build-kernel-all.yml?style=for-the-badge&logo=githubactions&logoColor=white&label=Build)](https://github.com/Bouteillepleine/OPlus-Kernels_SUSFS_NMS/actions)
[![SUSFS](https://img.shields.io/badge/SUSFS-v2.4.0-C2410C?style=for-the-badge)](https://gitlab.com/simonpunk/susfs4ksu)
[![Stars](https://img.shields.io/github/stars/Bouteillepleine/OPlus-Kernels_SUSFS_NMS?style=for-the-badge&logo=github&color=E3B341)](https://github.com/Bouteillepleine/OPlus-Kernels_SUSFS_NMS/stargazers)
[![Website](https://img.shields.io/badge/Website-bouteillepleine.github.io-0A7EA4?style=for-the-badge&logo=googlechrome&logoColor=white)](https://bouteillepleine.github.io/)

</div>

七个内核覆盖下列一加、OPPO 与 Realme 手机与平板，每个 KMI 代一个，6.1 分高通与联发科两个，与按机型构建的仓库使用相同组件：SUSFS、BORE、ADIOS、BBRv3 与 NoMount，root 可选 KernelSU、KernelSU Next、SukiSU Nova、BakaSU 或 FinaSU。

> [!WARNING]
> 测试构建。自定义内核可能导致硬件密钥认证失效，解锁 Bootloader 会**清除全部数据**。刷入前请先备份原厂 `boot.img`。
>
> **刷过了吗？[点此反馈](https://github.com/Bouteillepleine/OPlus-Kernels_SUSFS_NMS/issues/new?template=test.yml)**，无论正常还是无限重启。请写明机型、完整系统版本号、root 管理器和 ZIP 文件名。

| ⬇️ 获取内核 | 📲 安装 |
|---|---|
| 1. 打开 [Releases](https://github.com/Bouteillepleine/OPlus-Kernels_SUSFS_NMS/releases)，选择最新的以 `nm` 开头的版本<br>2. 在其 Downloads 表中找到你的机型<br>3. 下载同一 root 管理器的 ZIP 与 APK | 1. 确认该内核的 `uname -r` 与你的一致（[内核](#内核)）<br>2. 将原厂 `boot.img` 与 `uname -a` 保存到电脑<br>3. 用 [Kernel Flasher](https://github.com/fatalcoder524/KernelFlasher/releases) 刷入 ZIP<br>4. 安装管理器 APK<br>5. 重启，打开管理器，再重启一次<br>6. 用 `ksu_susfs set_uname` 设置原厂版本信息 |

`boot.img` 备份只适用于对应的固件版本：每次 OTA 后请重新备份。若手机无法启动，请在 Bootloader 中用 `fastboot flash boot boot.img` 恢复，在此之前不要同意清除数据。

如果这些内核在你的手机上运行良好，欢迎给本仓库点个 ⭐ Star，让更多人能找到它们。推荐给朋友也很有帮助。谢谢！

## 内核

| 内核 | 你的 `uname -r` | 机型 |
|---|---|---|
| `OPlus-5.10` | `5.10.*-android12-*` | OnePlus 10 Pro, 10T, 11R, 10R, Ace, Ace Pro, Ace Racing, Ace 2, Ace 2V, Nord 3, Pad (2023), Pad Go<br>OPPO Find X5 Pro, Find X5 Pro (Dimensity), Find N2, Find N2 Flip, Reno 8 Pro+, Reno 9 Pro, Reno 9 Pro+, Reno 10 Pro (PHV110), Reno 10 Pro+, Reno 11 Pro (PJJ110), Pad 2 |
| `OPlus-5.15` | `5.15.*-android13-*` | OnePlus 11, 12R, Ace 2 Pro, Ace 3, Open, Nord CE4<br>OPPO Find N3, Find X6 Pro, K12, K12 Plus, PLL110 |
| `OPlus-6.1` | `6.1.*-android14-*`（高通） | OnePlus 12, 13R, Ace 3 Pro, Ace 3V, Ace 5, Nord 4, Nord 5, Nord CE6, Pad Pro, Pad 2, Turbo 6V<br>OPPO Find X7 Ultra, K12s, K13 5G, Pad 3 Pro<br>Realme GT5 Pro, GT6 |
| `OPlus-6.1-MTK` | `6.1.*-android14-*`（联发科） | OnePlus Ace 5 Racing, Nord CE5, Turbo 6X (unverified), Pad (MT6897), Pad Go 2<br>OPPO Reno 16 F, K15<br>Realme 16 Pro, GT7 (RMX5061) |
| `OPlus-6.6` | `6.6.*-android15-*` | OnePlus 13, 13S, 13T, Ace 5 Pro, Ace 5 Ultra, Ace 6, Turbo 6, Nord 6, Pad 2 (MT6991, unverified), Pad 2 Pro, Pad 3<br>OPPO Find N5, Find X8, Find X8 Pro, Find X8 Ultra, Find X8s, Find X8s+, Find X9s, Reno 14 Pro, Reno 15 5G, Reno 15 Pro, Reno 15c, Reno 16, Reno 16 Pro, K13 Turbo, K13 Turbo Pro, K15 Pro, K15 Pro+, Pad 4 Pro, Pad 5 (OPD2506)<br>Realme 16 Pro+, GT7 (China, RMX6688, unverified), GT7 Pro, GT7T |
| `OPlus-6.12-GEN5` | `6.12.*-android16-5-*` | OnePlus 15, 15R, 15T, Ace 6T<br>OPPO Find N6, Find X9, Find X9 Pro<br>Realme GT8 Pro, Neo 8 |
| `OPlus-6.12-GEN6` | `6.12.*-android16-6-*` | OnePlus 15, 15R, 15T, Ace 6T, Ace 6 Ultra, Pad 3 Pro, Pad 4<br>OPPO Find N6, Find X9, Find X9 Pro, Find X9 Ultra, Find X9s Pro, Pad 5 Pro, Pad Mini<br>Realme GT8 Pro, Neo 8 |
| `OPlus-6.18` | `6.18.*-android17-*`（[招募测试者](#一加-16招募测试者)） | OnePlus 16 |

> [!NOTE]
> 同时出现在两行 6.12 中的机型：GEN5 对应 16.0.10.50x 及更早的 Android 16；GEN6 对应 Android 17，以及 16.0.10.600 起的最后几版国际版 Android 16（GT8 Pro 为 16.0.9.404 起）。

> [!NOTE]
> **POCO：** 以下机型的原厂驱动与我们的内核匹配，因此可能可用。刷入时安装程序会显示警告。请保留原厂 `boot.img`。
>
> - `OPlus-5.10`：F4 GT、F5、F5 Pro、X6 5G、M6 Pro 5G、Pad、Pad 5G
> - `OPlus-5.15`：F6 Pro、Pad C1
> - `OPlus-6.6`：F7、F7 Ultra、F8 Pro、X8、X8s、M7 5G、M8 5G、M8 Power 5G、C85x 5G
> - `OPlus-6.12-GEN6`：F8 Ultra、F9 Pro、F9 Ultra
>
> 原厂内核名称：[docs/uname.md](docs/uname.md#poco)。如果你试用了，请[提交 issue](https://github.com/Bouteillepleine/OPlus-Kernels_SUSFS_NMS/issues/new?template=test.yml)。

### 一加 16：招募测试者

目前还没有人确认一加 16 的内核能在手机上启动，我们需要你的帮助。这些内核是原厂内核加 root，或加 root 与 SUSFS，仅适用于国行 PYB110，系统 17.0.2.301 或 302。

1. 需要已解锁的 Bootloader 和装有 fastboot 的电脑。请先备份数据和自己的 `boot.img`。
2. 打开最新的[内核发布](https://github.com/Bouteillepleine/OPlus-Kernels_SUSFS_NMS/releases?q=NMS)（点击标题），先阅读其中的一加 16 部分，再刷入仅 root 的内核：用 Kernel Flasher 刷 `AK3_OPlus-6.18_….zip`，或用 fastboot 刷 `boot_OPlus-6.18_….img`。
3. 卡在开机画面？同一发布中附有用于恢复的原厂 `boot.img`，步骤见发布说明。
4. 无论能否启动，都请[告诉我们](https://github.com/Bouteillepleine/OPlus-Kernels_SUSFS_NMS/issues/new?template=test.yml)，并附上系统版本、root 管理器和所用文件。

### Play Integrity 与内核名称

每个内核都带有其基准固件的原厂名称与构建日期。如果你的手机运行其他版本，Play Integrity 的 DEVICE 和 STRONG 可能无法通过。请设置你自己固件的值：

1. 使用刷入前保存的原厂 `uname -a`。如果没有保存，请在 luigimak 的[在线表格](https://luigimak.github.io/oem-kernel-build-version/)中查找你的固件版本，或在 [docs/uname.md](docs/uname.md) 中查找你的机型。
2. 安装 [SUSFS 模块](https://github.com/sidex15/susfs4ksu-module)（每个 Release 也附带）并重启。安装时请保持联网，以获取最新的 SUSFS 工具。使用 BakaSU 时，请先在应用设置中关闭 SUSFS 管理：否则该模块会覆盖 `ksud`，`su` 将失效。
3. 打开模块页面，在 **Kernel Uname** 中把两个值分别填入 **Spoof Kernel Version** 和 **Spoof Kernel Build**，勾选这两项和 **Spoof on boot**，然后点击 **Make it SuS**。
4. 用 `uname -rv` 检查，再重新测试 Play Integrity。

每次系统更新后都要更新这两个值。如果想不通过页面先试用，请以 root 身份运行以下命令，重启后失效：

```sh
/data/adb/ksu/bin/ksu_susfs set_uname '<Release>' '<Version>'
```

它覆盖 `uname`、`/proc/version` 以及 `kernel.osrelease`/`kernel.version`。如果设置的版本号（例如 6.12.58）与内核不同，应用仍可通过 vDSO 读到真实版本号。

## 功能

✅ 所有构建 · ⚙️ 可选 · – 不可用

<table>
<tr><td colspan="7" align="center"><h3>Root 与隐藏</h3></td></tr>
<tr><th>功能</th><th>5.10</th><th>5.15</th><th>6.1</th><th>6.6</th><th>6.12</th><th>6.18</th></tr>
<tr><td>Root：<a href="https://github.com/tiann/KernelSU">KernelSU</a>、<a href="https://github.com/KernelSU-Next/KernelSU-Next">KernelSU Next</a>、<a href="https://github.com/SukiSU-Nova/SukiSU-Nova">SukiSU Nova</a>、<a href="https://github.com/Baka-SU/BakaSU">BakaSU</a> 或 <a href="https://github.com/LyraVoid/FinaSU">FinaSU</a></td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td></tr>
<tr><td><a href="https://gitlab.com/simonpunk/susfs4ksu">SUSFS v2.4.0</a></td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">⚙️</td></tr>
<tr><td><a href="https://github.com/Bouteillepleine/NoMount-Suite">NoMount Suite</a></td><td align="center">⚙️</td><td align="center">⚙️</td><td align="center">⚙️</td><td align="center">⚙️</td><td align="center">⚙️</td><td align="center">–</td></tr>
<tr><td><a href="https://github.com/soranerai/vpnhide_next">VPNHide</a></td><td align="center">⚙️</td><td align="center">⚙️</td><td align="center">⚙️</td><td align="center">⚙️</td><td align="center">⚙️</td><td align="center">–</td></tr>
<tr><td colspan="7" align="center"><h3>安全</h3></td></tr>
<tr><th>功能</th><th>5.10</th><th>5.15</th><th>6.1</th><th>6.6</th><th>6.12</th><th>6.18</th></tr>
<tr><td><a href="https://github.com/Bouteillepleine/kernel_patches">高危 CVE 修复</a></td><td align="center">25</td><td align="center">32</td><td align="center">42</td><td align="center">43</td><td align="center">43</td><td align="center">–</td></tr>
<tr><td><a href="https://github.com/vc-teahouse/Baseband-guard">BBG LSM</a></td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">⚙️</td><td align="center">–</td></tr>
<tr><td><a href="docs/features_zh.md#protections">谷歌内核防护</a>（CFI、影子调用栈、边界检查）</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td></tr>
<tr><td><a href="docs/features_zh.md#usb-debugging">拔线或接充电器时关闭 USB 调试</a>，接回电脑后若原先开启则自动恢复；可选模块，不影响无线调试</td><td align="center">⚙️</td><td align="center">⚙️</td><td align="center">⚙️</td><td align="center">⚙️</td><td align="center">⚙️</td><td align="center">⚙️</td></tr>
<tr><td colspan="7" align="center"><h3>性能</h3></td></tr>
<tr><th>功能</th><th>5.10</th><th>5.15</th><th>6.1</th><th>6.6</th><th>6.12</th><th>6.18</th></tr>
<tr><td><a href="https://github.com/firelzrd/bore-scheduler">BORE CPU 调度器</a></td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">–</td></tr>
<tr><td><a href="https://github.com/firelzrd/adios">ADIOS I/O 调度器</a></td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">–</td></tr>
<tr><td><a href="docs/features_zh.md#speed-profile">一加官方性能配置（PGO）</a></td><td align="center">–</td><td align="center">✅</td><td align="center">✅</td><td align="center">–</td><td align="center">–</td><td align="center">–</td></tr>
<tr><td><a href="https://github.com/google/autofdo">AutoFDO</a></td><td align="center">–</td><td align="center">–</td><td align="center">–</td><td align="center">–</td><td align="center">✅</td><td align="center">✅</td></tr>
<tr><td><a href="https://github.com/google/ml-compiler-opt">MLGO 寄存器分配</a></td><td align="center">–</td><td align="center">–</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">–</td></tr>
<tr><td><a href="docs/features_zh.md#oryon">Oryon CPU 调优</a>（<code>-mcpu=oryon-1</code>）</td><td align="center">–</td><td align="center">–</td><td align="center">–</td><td align="center">–</td><td align="center">✅</td><td align="center">–</td></tr>
<tr><td><a href="docs/features_zh.md#memory-cleanup">更快的内存清理</a>，例如关闭应用时</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td></tr>
<tr><td><a href="docs/features_zh.md#f2fs">安装和解压时存储卡顿更少（f2fs）</a></td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td></tr>
<tr><td><a href="docs/features_zh.md#dm-verity">与原厂一样优先校验系统文件（dm-verity）</a></td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">–</td><td align="center">–</td><td align="center">–</td></tr>
<tr><td><a href="docs/features_zh.md#rcu">内核内部等待更短（RCU）</a></td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td></tr>
<tr><td><a href="docs/features_zh.md#recent-files">不再过早丢弃最近使用文件的记录</a></td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">–</td></tr>
<tr><td><a href="docs/features_zh.md#erofs">内存快满时应用启动更快（erofs）</a></td><td align="center">–</td><td align="center">–</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">–</td></tr>
<tr><td><a href="docs/features_zh.md#optimization-level">-O2 编译</a>（默认）</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td></tr>
<tr><td><a href="docs/features_zh.md#optimization-level">-O3 编译</a></td><td align="center">⚙️</td><td align="center">⚙️</td><td align="center">⚙️</td><td align="center">⚙️</td><td align="center">⚙️</td><td align="center">–</td></tr>
<tr><td colspan="7" align="center"><h3>电池与发热</h3></td></tr>
<tr><th>功能</th><th>5.10</th><th>5.15</th><th>6.1</th><th>6.6</th><th>6.12</th><th>6.18</th></tr>
<tr><td><a href="docs/features_zh.md#sleep">休眠和唤醒时不再叫醒所有等待中的应用</a></td><td align="center">–</td><td align="center">–</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">–</td></tr>
<tr><td><a href="docs/features_zh.md#alarms">临近闹钟时更快休眠</a></td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">–</td></tr>
<tr><td><a href="docs/features_zh.md#kfence">内存检查（KFENCE）不再打扰空闲的 CPU 核心</a></td><td align="center">不需要</td><td align="center">不需要</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">不需要</td></tr>
<tr><td><a href="docs/features_zh.md#throttling">过热时降频不会超过必要的时间</a></td><td align="center">不需要</td><td align="center">不需要</td><td align="center">不需要</td><td align="center">不需要</td><td align="center">✅</td><td align="center">–</td></tr>
<tr><td colspan="7" align="center"><h3>网络</h3></td></tr>
<tr><th>功能</th><th>5.10</th><th>5.15</th><th>6.1</th><th>6.6</th><th>6.12</th><th>6.18</th></tr>
<tr><td><a href="https://github.com/google/bbr">BBRv3 (TCP)</a>，需手动选用</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">–</td></tr>
<tr><td><a href="https://www.wireguard.com/">WireGuard</a>，手机休眠时保持连接</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td></tr>
<tr><td><a href="https://github.com/amnezia-vpn/amneziawg-linux-kernel-module">AmneziaWG VPN</a>，供其应用使用的可选模块；尚未在真机上测试</td><td align="center">⚙️</td><td align="center">⚙️</td><td align="center">⚙️</td><td align="center">⚙️</td><td align="center">⚙️</td><td align="center">–</td></tr>
<tr><td><a href="docs/features_zh.md#ip-sets">IP sets、IPv6 NAT、TTL target</a></td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">–</td></tr>
<tr><td><a href="https://github.com/bol-van/zapret">zapret</a> 所需的 <code>connbytes</code> 匹配</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td></tr>
<tr><td><a href="docs/features_zh.md#usb-internet">通过 USB 使用其他安卓手机或 4G 网卡的网络（RNDIS）</a>，可选模块</td><td align="center">⚙️</td><td align="center">⚙️</td><td align="center">⚙️</td><td align="center">⚙️</td><td align="center">⚙️</td><td align="center">–</td></tr>
<tr><td colspan="7" align="center"><h3>充电</h3></td></tr>
<tr><th>功能</th><th>5.10</th><th>5.15</th><th>6.1</th><th>6.6</th><th>6.12</th><th>6.18</th></tr>
<tr><td><a href="docs/features_zh.md#bypass-charging">旁路充电</a>（大部分机型），由充电器直接供电而不给电池充电；6.1 及更新的机型出厂已自带</td><td align="center">✅</td><td align="center">✅</td><td align="center">不需要</td><td align="center">不需要</td><td align="center">不需要</td><td align="center">不需要</td></tr>
<tr><td><a href="docs/features_zh.md#usb-900ma">电脑 USB 口充电 900 mA</a>（原为 500 mA）；OnePlus 11、Open、Ace 2 Pro 与 OPPO Find N3、Find X6 Pro 为 1000 mA</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">–</td></tr>
<tr><td><a href="docs/features_zh.md#pps-55w">部分机型仅在某些地区提供满 55 W 的 USB-C PPS</a>，现所有地区均可用；6.12 机型已自带</td><td align="center">不需要</td><td align="center">不需要</td><td align="center">✅</td><td align="center">✅</td><td align="center">不需要</td><td align="center">–</td></tr>
<tr><td colspan="7" align="center"><h3>游戏手柄</h3>默认关闭，在 <code>configs/</code> 中对应机型的文件里设置 <code>"controllers": true</code> 即可开启</td></tr>
<tr><th>功能</th><th>5.10</th><th>5.15</th><th>6.1</th><th>6.6</th><th>6.12</th><th>6.18</th></tr>
<tr><td><a href="docs/features_zh.md#xbox">Xbox 手柄震动</a></td><td align="center">✅</td><td align="center">⚙️</td><td align="center">⚙️</td><td align="center">⚙️</td><td align="center">⚙️</td><td align="center">–</td></tr>
<tr><td><a href="docs/features_zh.md#logitech">罗技方向盘</a></td><td align="center">⚙️</td><td align="center">⚙️</td><td align="center">⚙️</td><td align="center">⚙️</td><td align="center">⚙️</td><td align="center">–</td></tr>
<tr><td><a href="docs/features_zh.md#switch">Switch Pro 与 Joy-Con 震动</a></td><td align="center">–</td><td align="center">–</td><td align="center">⚙️</td><td align="center">⚙️</td><td align="center">⚙️</td><td align="center">–</td></tr>
<tr><td><a href="docs/features_zh.md#stadia">Google Stadia 手柄震动</a></td><td align="center">–</td><td align="center">–</td><td align="center">–</td><td align="center">⚙️</td><td align="center">⚙️</td><td align="center">–</td></tr>
<tr><td><a href="docs/features_zh.md#switch-2">任天堂 Switch 2 手柄</a>，仅支持 USB 有线</td><td align="center">⚙️</td><td align="center">⚙️</td><td align="center">⚙️</td><td align="center">⚙️</td><td align="center">⚙️</td><td align="center">–</td></tr>
<tr><td colspan="7" align="center"><h3>应用与容器</h3></td></tr>
<tr><th>功能</th><th>5.10</th><th>5.15</th><th>6.1</th><th>6.6</th><th>6.12</th><th>6.18</th></tr>
<tr><td><a href="https://github.com/ravindu644/Droidspaces-OSS/releases">Droidspaces</a></td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">–</td></tr>
<tr><td><a href="https://docs.kernel.org/userspace-api/ntsync.html">NTSync</a></td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">–</td></tr>
<tr><td><a href="docs/features_zh.md#big-iso">用超过 2.36 GB 的 ISO 文件启动电脑</a>，以 DVD 形式呈现；默认关闭，在 <code>configs/</code> 中对应机型的文件里设置 <code>"big_iso": true</code> 即可开启</td><td align="center">⚙️</td><td align="center">⚙️</td><td align="center">⚙️</td><td align="center">⚙️</td><td align="center">⚙️</td><td align="center">–</td></tr>
<tr><td><a href="https://github.com/Sakion-Team/Re-Kernel">Re-Kernel 模块</a></td><td align="center">⚙️</td><td align="center">⚙️</td><td align="center">⚙️</td><td align="center">⚙️</td><td align="center">⚙️</td><td align="center">–</td></tr>
<tr><td colspan="7" align="center"><h3>兼容性</h3></td></tr>
<tr><th>功能</th><th>5.10</th><th>5.15</th><th>6.1</th><th>6.6</th><th>6.12</th><th>6.18</th></tr>
<tr><td><a href="docs/features_zh.md#kmi-check">KMI 检查</a>（对比源码树 ABI 与原厂驱动）</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td></tr>
<tr><td><a href="docs/features_zh.md#magisk-warning">安装程序检测到 Magisk 时会警告</a>；此时取消不会刷入任何内容，并报告为安装失败</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td></tr>
</table>

## 构建

先 fork 本仓库，然后 Actions → 选择对应 root 的工作流 → Run workflow。内核 ZIP 位于该次运行的 Artifacts。

| Root | 工作流 |
|---|---|
| KernelSU Next | Build and Release OnePlus Kernels (KernelSU Next) |
| SukiSU Nova | Build and Release OnePlus Kernels (SukiSU) |
| BakaSU | Build and Release OnePlus Kernels (BakaSU) |
| FinaSU | Build and Release OnePlus Kernels (FinaSU) |
| KernelSU | Build and Release OnePlus Kernels (KernelSU) |

首次运行需勾选 `mirror_toolchains`，以填充本仓库的工具链缓存。

发布 Release：勾选 `make_release`。在某个管理器的工作流中勾选，发布该管理器的 Release；在 Build and Release OnePlus Kernels (all root managers) 中勾选，则发布一个包含所有已勾选管理器的 Release。

OnePlus 16：在上述任一工作流的 `op_model` 中选择 `android17-6.18`，会构建原厂内核加 root，以及加 root 与 SUSFS 两个版本。目前还没有人反馈能开机。发布 Release 时至少还需包含一个其他内核。

发布前预览：对已完成的构建运行 Release dry run，发布说明与文件列表会写入该次运行的摘要，不会创建标签或 Release。

## 致谢

- **Root：** [KernelSU](https://github.com/tiann/KernelSU)（tiann）、[KernelSU Next](https://github.com/KernelSU-Next/KernelSU-Next)、[SukiSU Nova](https://github.com/SukiSU-Nova/SukiSU-Nova)、[BakaSU](https://github.com/Baka-SU/BakaSU)、[FinaSU](https://github.com/LyraVoid/FinaSU) 及其开发者
- **隐藏：** [SUSFS](https://gitlab.com/simonpunk/susfs4ksu)（simonpunk）· [SUSFS 模块](https://github.com/sidex15/susfs4ksu-module)（sidex15）· [NoMount Suite](https://github.com/Bouteillepleine/NoMount-Suite) 及贡献者，基于 [maxsteeel/nomount](https://github.com/maxsteeel/nomount) · [VPNHide Next](https://github.com/soranerai/vpnhide_next) 及其[内核后端](https://github.com/soranerai/vpnhide_next_backend)（soranerai），基于 [VPNHide](https://github.com/okhsunrog/vpnhide)（okhsunrog）
- **性能：** [BORE](https://github.com/firelzrd/bore-scheduler) 与 [ADIOS](https://github.com/firelzrd/adios)（Masahito Suzuki，firelzrd）· [BBRv3](https://github.com/google/bbr/tree/v3)（Google BBR 团队：Neal Cardwell、Yuchung Cheng 等；由 fatalcoder524 移植）· 补丁来自 [Sultan Alsawaf](https://github.com/kerneltoast)、[Panchajanya1999](https://github.com/Panchajanya1999)、[ztc1997](https://github.com/ztc1997)、Arjan van de Ven 等
- **功能：** [NTSync](https://docs.kernel.org/userspace-api/ntsync.html)（Elizabeth Figura，CodeWeavers；Android 移植由 [luigimak](https://github.com/luigimak) 完成）· [Droidspaces](https://github.com/ravindu644/Droidspaces-OSS)（Ravindu Deshan，ravindu644；SYSVIPC 补丁由 [nullptr-t-oss](https://github.com/nullptr-t-oss) 与 [lateautumn233](https://github.com/lateautumn233) 提供）· [Baseband-guard](https://github.com/vc-teahouse/Baseband-guard)（vc-teahouse）· [Re-Kernel](https://github.com/Sakion-Team/Re-Kernel)（Sakion Team）
- **构建：** [OnePlusOSS](https://github.com/OnePlusOSS)（内核源码）· [WildKernels/OnePlus_KernelSU_SUSFS](https://github.com/WildKernels/OnePlus_KernelSU_SUSFS)（fatalcoder524）· [AnyKernel3](https://github.com/osm0sis/AnyKernel3)（osm0sis 及贡献者）· [ZyC Clang](https://github.com/ZyCromerZ/Clang)（ZyCromerZ），[我们的 Clang 分支](https://github.com/Bouteillepleine/Clang)以其为基础 · [ccache-ECS](https://github.com/cctv18/ccache-ECS)（cctv18）
- **测试：** 社区测试者与贡献者

## 许可证

[GPL-2.0](LICENSE)，与内核相同。NoMount Suite 是独立项目，使用[其自己的许可证](https://github.com/Bouteillepleine/NoMount-Suite)。
