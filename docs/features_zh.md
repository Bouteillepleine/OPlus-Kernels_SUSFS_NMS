# 各项功能说明

先列出各内核的功能，再简短说明没有自己项目页面的功能。 [English](features.md)

✅ 所有构建 · ⚙️ 可选 · – 不可用

<table>
<tr><td colspan="7" align="center"><h3>Root 与隐藏</h3></td></tr>
<tr><th>功能</th><th>5.10</th><th>5.15</th><th>6.1</th><th>6.6</th><th>6.12</th><th>6.18</th></tr>
<tr><td>Root：<a href="https://github.com/tiann/KernelSU">KernelSU</a>、<a href="https://github.com/KernelSU-Next/KernelSU-Next">KernelSU Next</a>、<a href="https://github.com/SukiSU-Nova/SukiSU-Nova">SukiSU Nova</a>、<a href="https://github.com/Baka-SU/BakaSU">BakaSU</a> 或 <a href="https://github.com/LyraVoid/FinaSU">FinaSU</a></td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td></tr>
<tr><td><a href="https://gitlab.com/simonpunk/susfs4ksu">SUSFS v2.4.0</a></td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">⚙️</td></tr>
<tr><td><a href="https://github.com/Bouteillepleine/NoMount-Suite">NoMount Suite</a></td><td align="center">⚙️</td><td align="center">⚙️</td><td align="center">⚙️</td><td align="center">⚙️</td><td align="center">⚙️</td><td align="center">–</td></tr>
<tr><td><a href="https://github.com/soranerai/vpnhide_next">VPNHide</a></td><td align="center">⚙️</td><td align="center">⚙️</td><td align="center">⚙️</td><td align="center">⚙️</td><td align="center">⚙️</td><td align="center">–</td></tr>
<tr><td><a href="#kpm">KPM 内核模块</a>；默认关闭，在 <code>configs/</code> 中对应机型的文件里设置 <code>"kpm": true</code> 即可开启</td><td align="center">⚙️</td><td align="center">⚙️</td><td align="center">⚙️</td><td align="center">⚙️</td><td align="center">⚙️</td><td align="center">–</td></tr>
<tr><td colspan="7" align="center"><h3>安全</h3></td></tr>
<tr><th>功能</th><th>5.10</th><th>5.15</th><th>6.1</th><th>6.6</th><th>6.12</th><th>6.18</th></tr>
<tr><td><a href="https://github.com/Bouteillepleine/kernel_patches">高危 CVE 修复</a></td><td align="center">26</td><td align="center">33</td><td align="center">43</td><td align="center">44</td><td align="center">44</td><td align="center">–</td></tr>
<tr><td><a href="https://github.com/vc-teahouse/Baseband-guard">BBG LSM</a></td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">⚙️</td><td align="center">–</td></tr>
<tr><td><a href="#protections">谷歌内核防护</a>（CFI、影子调用栈、边界检查）</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td></tr>
<tr><td><a href="#usb-debugging">拔线或接充电器时关闭 USB 调试</a>，接回电脑后若原先开启则自动恢复；可选模块，不影响无线调试</td><td align="center">⚙️</td><td align="center">⚙️</td><td align="center">⚙️</td><td align="center">⚙️</td><td align="center">⚙️</td><td align="center">⚙️</td></tr>
<tr><td colspan="7" align="center"><h3>性能</h3></td></tr>
<tr><th>功能</th><th>5.10</th><th>5.15</th><th>6.1</th><th>6.6</th><th>6.12</th><th>6.18</th></tr>
<tr><td><a href="https://github.com/firelzrd/bore-scheduler">BORE CPU 调度器</a></td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">–</td></tr>
<tr><td><a href="https://github.com/firelzrd/adios">ADIOS I/O 调度器</a></td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">–</td></tr>
<tr><td><a href="#speed-profile">一加官方性能配置（PGO）</a></td><td align="center">–</td><td align="center">✅</td><td align="center">✅</td><td align="center">–</td><td align="center">–</td><td align="center">–</td></tr>
<tr><td><a href="https://github.com/google/autofdo">AutoFDO</a></td><td align="center">–</td><td align="center">–</td><td align="center">–</td><td align="center">–</td><td align="center">✅</td><td align="center">✅</td></tr>
<tr><td><a href="https://github.com/google/ml-compiler-opt">MLGO 寄存器分配</a></td><td align="center">–</td><td align="center">–</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">–</td></tr>
<tr><td><a href="#oryon">Oryon CPU 调优</a>（<code>-mcpu=oryon-1</code>）</td><td align="center">–</td><td align="center">–</td><td align="center">–</td><td align="center">–</td><td align="center">✅</td><td align="center">–</td></tr>
<tr><td><a href="#memory-cleanup">更快的内存清理</a>，例如关闭应用时</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td></tr>
<tr><td><a href="#f2fs">安装和解压时存储卡顿更少（f2fs）</a></td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td></tr>
<tr><td><a href="#dm-verity">与原厂一样优先校验系统文件（dm-verity）</a></td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">–</td><td align="center">–</td><td align="center">–</td></tr>
<tr><td><a href="#rcu">内核内部等待更短（RCU）</a></td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td></tr>
<tr><td><a href="#recent-files">不再过早丢弃最近使用文件的记录</a></td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">–</td></tr>
<tr><td><a href="#erofs">内存快满时应用启动更快（erofs）</a></td><td align="center">–</td><td align="center">–</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">–</td></tr>
<tr><td><a href="#optimization-level">-O2 编译</a>（默认）</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td></tr>
<tr><td><a href="#optimization-level">-O3 编译</a></td><td align="center">⚙️</td><td align="center">⚙️</td><td align="center">⚙️</td><td align="center">⚙️</td><td align="center">⚙️</td><td align="center">–</td></tr>
<tr><td colspan="7" align="center"><h3>电池与发热</h3></td></tr>
<tr><th>功能</th><th>5.10</th><th>5.15</th><th>6.1</th><th>6.6</th><th>6.12</th><th>6.18</th></tr>
<tr><td><a href="#sleep">休眠和唤醒时不再叫醒所有等待中的应用</a></td><td align="center">–</td><td align="center">–</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">–</td></tr>
<tr><td><a href="#alarms">临近闹钟时更快休眠</a></td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">–</td></tr>
<tr><td><a href="#kfence">内存检查（KFENCE）不再打扰空闲的 CPU 核心</a></td><td align="center">不需要</td><td align="center">不需要</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">不需要</td></tr>
<tr><td><a href="#throttling">过热时降频不会超过必要的时间</a></td><td align="center">不需要</td><td align="center">不需要</td><td align="center">不需要</td><td align="center">不需要</td><td align="center">✅</td><td align="center">–</td></tr>
<tr><td colspan="7" align="center"><h3>网络</h3></td></tr>
<tr><th>功能</th><th>5.10</th><th>5.15</th><th>6.1</th><th>6.6</th><th>6.12</th><th>6.18</th></tr>
<tr><td><a href="https://github.com/google/bbr">BBRv3 (TCP)</a>，需手动选用</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">–</td></tr>
<tr><td><a href="https://www.wireguard.com/">WireGuard</a>，手机休眠时保持连接</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td></tr>
<tr><td><a href="https://github.com/amnezia-vpn/amneziawg-linux-kernel-module">AmneziaWG VPN</a>，供其应用使用的可选模块；尚未在真机上测试</td><td align="center">⚙️</td><td align="center">⚙️</td><td align="center">⚙️</td><td align="center">⚙️</td><td align="center">⚙️</td><td align="center">–</td></tr>
<tr><td><a href="#ip-sets">IP sets、IPv6 NAT、TTL target</a></td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">–</td></tr>
<tr><td><a href="https://github.com/bol-van/zapret">zapret</a> 所需的 <code>connbytes</code> 匹配</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td></tr>
<tr><td><a href="#usb-internet">通过 USB 使用其他安卓手机或 4G 网卡的网络（RNDIS）</a>，可选模块</td><td align="center">⚙️</td><td align="center">⚙️</td><td align="center">⚙️</td><td align="center">⚙️</td><td align="center">⚙️</td><td align="center">–</td></tr>
<tr><td><a href="#usb-serial">CH341 和 CP210x USB 串口适配器</a>，包含在同一个可选模块中；供 root 工具使用</td><td align="center">⚙️</td><td align="center">⚙️</td><td align="center">⚙️</td><td align="center">⚙️</td><td align="center">⚙️</td><td align="center">–</td></tr>
<tr><td colspan="7" align="center"><h3>充电</h3></td></tr>
<tr><th>功能</th><th>5.10</th><th>5.15</th><th>6.1</th><th>6.6</th><th>6.12</th><th>6.18</th></tr>
<tr><td><a href="#bypass-charging">旁路充电</a>（大部分机型），由充电器直接供电而不给电池充电；6.1 及更新的机型出厂已自带</td><td align="center">✅</td><td align="center">✅</td><td align="center">不需要</td><td align="center">不需要</td><td align="center">不需要</td><td align="center">不需要</td></tr>
<tr><td><a href="#usb-900ma">电脑 USB 口充电 900 mA</a>（原为 500 mA）；一加 11、Open、Ace 2 Pro 与 OPPO Find N3、Find X6 Pro 为 1000 mA</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">–</td></tr>
<tr><td><a href="#pps-55w">部分机型仅在某些地区提供满 55 W 的 USB-C PPS</a>，现所有地区均可用；6.12 机型已自带</td><td align="center">不需要</td><td align="center">不需要</td><td align="center">✅</td><td align="center">✅</td><td align="center">不需要</td><td align="center">–</td></tr>
<tr><td colspan="7" align="center"><h3>游戏手柄</h3>默认关闭，在 <code>configs/</code> 中对应机型的文件里设置 <code>"controllers": true</code> 即可开启</td></tr>
<tr><th>功能</th><th>5.10</th><th>5.15</th><th>6.1</th><th>6.6</th><th>6.12</th><th>6.18</th></tr>
<tr><td><a href="#xbox">Xbox 手柄震动</a></td><td align="center">✅</td><td align="center">⚙️</td><td align="center">⚙️</td><td align="center">⚙️</td><td align="center">⚙️</td><td align="center">–</td></tr>
<tr><td><a href="#logitech">罗技方向盘</a></td><td align="center">⚙️</td><td align="center">⚙️</td><td align="center">⚙️</td><td align="center">⚙️</td><td align="center">⚙️</td><td align="center">–</td></tr>
<tr><td><a href="#switch">Switch Pro 与 Joy-Con 震动</a></td><td align="center">–</td><td align="center">–</td><td align="center">⚙️</td><td align="center">⚙️</td><td align="center">⚙️</td><td align="center">–</td></tr>
<tr><td><a href="#stadia">Google Stadia 手柄震动</a></td><td align="center">–</td><td align="center">–</td><td align="center">–</td><td align="center">⚙️</td><td align="center">⚙️</td><td align="center">–</td></tr>
<tr><td><a href="#switch-2">任天堂 Switch 2 手柄</a>，仅支持 USB 有线</td><td align="center">⚙️</td><td align="center">⚙️</td><td align="center">⚙️</td><td align="center">⚙️</td><td align="center">⚙️</td><td align="center">–</td></tr>
<tr><td colspan="7" align="center"><h3>应用与容器</h3></td></tr>
<tr><th>功能</th><th>5.10</th><th>5.15</th><th>6.1</th><th>6.6</th><th>6.12</th><th>6.18</th></tr>
<tr><td><a href="https://github.com/ravindu644/Droidspaces-OSS/releases">Droidspaces</a></td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">–</td></tr>
<tr><td><a href="https://docs.kernel.org/userspace-api/ntsync.html">NTSync</a></td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">–</td></tr>
<tr><td><a href="#big-iso">用超过 2.36 GB 的 ISO 文件启动电脑</a>，以 DVD 形式呈现；默认关闭，在 <code>configs/</code> 中对应机型的文件里设置 <code>"big_iso": true</code> 即可开启</td><td align="center">⚙️</td><td align="center">⚙️</td><td align="center">⚙️</td><td align="center">⚙️</td><td align="center">⚙️</td><td align="center">–</td></tr>
<tr><td><a href="#ntfs">NTFS 磁盘</a>，需 root；默认关闭，在 <code>configs/</code> 中对应机型的文件里设置 <code>"ntfs": true</code> 即可开启</td><td align="center">–</td><td align="center">⚙️</td><td align="center">⚙️</td><td align="center">⚙️</td><td align="center">⚙️</td><td align="center">–</td></tr>
<tr><td><a href="https://github.com/Sakion-Team/Re-Kernel">Re-Kernel 模块</a></td><td align="center">⚙️</td><td align="center">⚙️</td><td align="center">⚙️</td><td align="center">⚙️</td><td align="center">⚙️</td><td align="center">–</td></tr>
<tr><td colspan="7" align="center"><h3>兼容性</h3></td></tr>
<tr><th>功能</th><th>5.10</th><th>5.15</th><th>6.1</th><th>6.6</th><th>6.12</th><th>6.18</th></tr>
<tr><td><a href="#kmi-check">KMI 检查</a>（对比源码树 ABI 与原厂驱动）</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td></tr>
<tr><td><a href="#magisk-warning">安装程序检测到 Magisk 时会警告</a>；此时取消不会刷入任何内容，并报告为安装失败</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td><td align="center">✅</td></tr>
</table>

## Root 与隐藏

<a id="kpm"></a>

### KPM 内核模块

KPM 是用于修改运行中内核的小型模块。启用此选项后，内核已预先打好补丁，发布页也会附带用于加载 KPM 的模块：安装模块并重启，然后在其页面中添加 KPM。在 `configs/` 中对应机型的文件里设置 `"kpm": true` 即可开启。

- 不要在该模块的页面中点击“卸载”：这会移除内核中的补丁。
- 在 SukiSU 中请将 KPM 保持为“跟随内核”。重复打补丁的内核无法启动，因此我们的安装程序会提前停止。
- 只添加你信任的 KPM：它们拥有全部权限，有问题的 KPM 可能导致手机无法启动。如果加载 KPM 的启动未能完成，下次启动时模块不会加载任何 KPM，直到你在其页面中重新启用。
- Root 检测工具可能会发现它。

来源：[KPatch-Next-EXP](https://github.com/741afb7/KPatch-Next-EXP) 及[其模块](https://github.com/741afb7/KPatch-Next-Module-EXP)，均包含[我们的修复](https://github.com/Bouteillepleine/kernel_patches/tree/main/kpm)

## 安全

<a id="protections"></a>

### 谷歌内核防护

这些是谷歌自带的防护，在这里的所有内核中都保持开启。CFI 阻止内核跳转到错误的函数。影子调用栈把返回地址另存一处，即使普通栈被改写，返回地址也不受影响。边界检查阻止内核越过已知大小的数组末尾。

更多：[Clang：CFI](https://clang.llvm.org/docs/ControlFlowIntegrity.html)和[影子调用栈](https://clang.llvm.org/docs/ShadowCallStack.html)

<a id="usb-debugging"></a>

### 仅在连接电脑时开启 USB 调试

拔线 10 至 15 秒后关闭 USB 调试，接充电器时保持关闭。接回电脑后，只有原先开启过才会恢复。不影响无线调试。这是由 root 管理器安装的模块，适用于这里的所有内核。编译时勾选 `usb_adb_module` 即可。

来源：[modules/usb_adb_gate](../modules/usb_adb_gate)

## 性能

<a id="speed-profile"></a>

### 一加官方性能配置（PGO）

性能配置告诉编译器内核中哪些部分运行最频繁，从而优先优化这些部分。一加用它编译自家的 5.15 和 6.1 内核，并随源码一起发布。我们使用同一份配置。

更多：[Clang：基于配置的优化](https://clang.llvm.org/docs/UsersManual.html#profile-guided-optimization)

<a id="oryon"></a>

### Oryon CPU 调优

6.12 内核针对高通 Oryon 核心编译，一加 15 等较新的骁龙手机使用这种核心。编译器会选用适合这些核心的指令和顺序。

更多：[LLVM 对 Oryon 的支持](https://github.com/llvm/llvm-project/pull/91022)

<a id="memory-cleanup"></a>

### 更快的内存清理

应用关闭时，CPU 核心需要清除其内存地址的记录。由于部分 Arm 核心存在缺陷，内核过去把每一步都做两次。其实整批只需重复一次，这些内核就是这样做的。

来源：[Linux a8f78680ee6b](https://github.com/torvalds/linux/commit/a8f78680ee6b)

<a id="f2fs"></a>

### 存储卡顿更少（f2fs）

应用及其数据存放在 f2fs 上。过去，任何位置新建文件夹都可能让下一个保存的文件等待检查点，也就是一次缓慢的文件系统状态写入。安装和解压时经常发生。现在只看该文件所在的文件夹。5.10 和 5.15 只有一半修复，我们补上了其余部分。

来源：[Linux aaf8c0b9ae04](https://github.com/torvalds/linux/commit/aaf8c0b9ae04)

<a id="dm-verity"></a>

### 优先校验系统文件（dm-verity）

从系统分区读取的所有内容都会经过校验，防止被悄悄篡改。原厂内核会优先执行这项校验，让应用少等待。5.10 源码缺少这一部分，由我们补上；5.15 和 6.1 源码已自带。

更多：[Linux 文档：dm-verity](https://docs.kernel.org/admin-guide/device-mapper/verity.html)

<a id="rcu"></a>

### 内核内部等待更短（RCU）

内核在释放某些数据之前，必须等到没有任何 CPU 核心再使用它。紧急等待现在有专用的实时线程，手机繁忙时也不会被拖慢。在 Google 的 5.10 测试中，最长等待从 373 毫秒降到 2.3 毫秒。

来源：[Linux 9621fbee44df](https://github.com/torvalds/linux/commit/9621fbee44df)

<a id="recent-files"></a>

### 最近使用文件的记录

内核从内存中丢弃文件的某一部分时，会留下一条小记录。如果这部分很快又被用到，记录会让内核把它保留得更久。按这些手机的启动设置，大多数记录过早被丢弃。这些记录最多占用约 2% 的内存。

来源：[Linux 7f93ac88ee3b](https://github.com/torvalds/linux/commit/7f93ac88ee3b)

<a id="erofs"></a>

### 内存快满时应用启动更快（erofs）

系统文件以压缩形式存放。解压需要少量空闲内存，打开很多应用时，手机得先腾出内存。这些内核会预留 256 KB。在原始测试中，依次打开 16 个应用时，相机启动快了 150 毫秒。

来源：[Linux 0f6273ab4637](https://github.com/torvalds/linux/commit/0f6273ab4637)

<a id="optimization-level"></a>

### -O2 与 -O3

编译器为提升速度而优化的程度。-O2 是 Linux 和 Android 的常用级别。-O3 生成的代码更大，有些地方更快，有些地方反而更慢。编译时用 `optimize_level` 选择。

更多：[Clang 优化级别](https://clang.llvm.org/docs/CommandGuide/clang.html#cmdoption-O0)

## 电池与发热

<a id="sleep"></a>

### 休眠时不再叫醒所有应用

手机休眠前，内核会暂停所有程序。过去，每个正在等待的程序都会先被叫醒再暂停。现在它们会原地暂停。在一加 15 上，暂停加唤醒的时间从约 115 毫秒降到约 40 毫秒。

来源：Linux [d10e136e6614](https://github.com/torvalds/linux/commit/d10e136e6614) 和 [54407465bca2](https://github.com/torvalds/linux/commit/54407465bca2)

<a id="alarms"></a>

### 临近闹钟时更快休眠

如果 2 秒内有闹钟，手机过去会保持唤醒整整 2 秒。现在只会等到该闹钟响起。

来源：[Andrzej Perczak 的补丁](../patches/common/alarmtimer_wakeup_time.patch)，并加入我们对迟到闹钟的修复

<a id="kfence"></a>

### 不再打扰空闲的 CPU 核心（KFENCE）

KFENCE 用于发现内核中的内存错误。启用某个选项时，它每次开关都会叫醒休眠中的 CPU 核心。这里关闭了该选项，检查本身照常运行。在部分音频、视频和显示测试中，可省电 1% 到 4%。

来源：[Android 511c84d766c0](https://android.googlesource.com/kernel/common/+/511c84d766c0) · 更多：[Linux 文档：KFENCE](https://docs.kernel.org/dev-tools/kfence.html)

<a id="throttling"></a>

### 降频不会超过必要的时间

手机过热时会降频散热。过去，某个传感器降温后，它的限制可能仍然保留，手机因此比必要的更慢。这些内核会取消该限制。

来源：Linux [ec0d89150a93](https://github.com/torvalds/linux/commit/ec0d89150a93) 和 [aa2079c8e0e8](https://github.com/torvalds/linux/commit/aa2079c8e0e8)

## 网络

<a id="ip-sets"></a>

### IP sets、IPv6 NAT 与 TTL target

供防火墙应用和 root 脚本使用的附加选项。IP sets 用一条规则匹配成千上万个地址。IPv6 NAT 改写 IPv6 地址，例如用于共享网络。TTL target 设置发出数据包的 TTL 值。

更多：[ipset](https://ipset.netfilter.org/) · [iptables 扩展](https://man7.org/linux/man-pages/man8/iptables-extensions.8.html)

<a id="usb-internet"></a>

### 通过 USB 使用其他手机的网络（RNDIS）

用 USB 线连接后，你的手机可以使用另一部安卓手机或 4G 网卡的网络。不支持以 iPhone 作为网络来源；共享自己手机的网络也不需要它。编译时勾选 `usb_tether_module` 即可。

来源：[Linux 驱动 rndis_host](https://github.com/torvalds/linux/blob/master/drivers/net/usb/rndis_host.c)

<a id="usb-serial"></a>

### CH341 和 CP210x USB 串口适配器

许多 Arduino、ESP32 开发板以及路由器、电视盒子的维修线都使用这些芯片。接到手机后会显示为 `/dev/ttyUSB0`，供 root 工具、带 root 的 Termux 或 Linux 容器使用。许多串口应用自带驱动，不需要它。它包含在 USB 网络模块中：编译时勾选 `usb_tether_module` 即可。

来源：Linux 驱动 [ch341](https://github.com/torvalds/linux/blob/master/drivers/usb/serial/ch341.c) 和 [cp210x](https://github.com/torvalds/linux/blob/master/drivers/usb/serial/cp210x.c)

## 充电

<a id="bypass-charging"></a>

### 旁路充电

由充电器直接为手机供电，电池得到休息，长时间游戏时温度更低。5.10 和 5.15 的驱动本来就支持，但很多机型从未启用。这些内核将其启用。可在电池设置和游戏面板中找到。

来源：[oplus_plc.patch](../patches/common/oplus_plc.patch)

<a id="usb-900ma"></a>

### 电脑 USB 口充电 900 mA

普通电脑 USB 口的充电电流为 500 mA。这些内核请求 900 mA，即 USB 3 口的上限，同时允许电池接收更多电流，但绝不超过厂商对充电端口的限制。充电芯片没有 900 mA 档位的机型使用 1000 mA。在一加 15 上，电池得到的电流约为原来的两倍。

来源：[oplus_usb900.patch](../patches/common/oplus_usb900.patch)

<a id="pps-55w"></a>

### 所有地区均支持 55 W PPS

部分机型仅在某些地区为 USB-C PPS 充电器提供满 55 W，其他地区只有 33 W 或不支持 PPS。不同的只是手机数据中的一份列表，而不是硬件。这些内核在所有地区都使用完整列表。需要至少 55 W 的 PPS 充电器。

来源：[oplus_pps.patch](../patches/common/oplus_pps.patch)

## 游戏手柄

<a id="xbox"></a>

### Xbox 手柄震动

为 USB 连接的手柄启用震动和 Xbox 按键灯。5.10 上震动始终可用。

更多：[Linux 文档：xpad](https://docs.kernel.org/input/devices/xpad.html)

<a id="logitech"></a>

### 罗技方向盘

让 G25、G27、G29 等方向盘可用并支持力反馈，同时支持 RumblePad 2。没有这个选项，内核完全不接受这些设备。

来源：[Linux 驱动 hid-lg4ff](https://github.com/torvalds/linux/blob/master/drivers/hid/hid-lg4ff.c)

<a id="switch"></a>

### Switch Pro 与 Joy-Con 震动

为任天堂 Switch Pro 手柄和 Joy-Con 启用震动。

来源：[Linux 驱动 hid-nintendo](https://github.com/torvalds/linux/blob/master/drivers/hid/hid-nintendo.c)

<a id="stadia"></a>

### Google Stadia 手柄震动

为 Google Stadia 手柄启用震动。

来源：[Linux 驱动 hid-google-stadiaff](https://github.com/torvalds/linux/blob/master/drivers/hid/hid-google-stadiaff.c)

<a id="switch-2"></a>

### 任天堂 Switch 2 手柄

加入新的 Linux 驱动，支持 Joy-Con 2、Switch 2 Pro 手柄和 Switch 2 GameCube 手柄，包括震动。通过 USB 线使用，不支持蓝牙。

来源：[Linux 9417132df63e](https://github.com/torvalds/linux/commit/9417132df63e)，作者 Vicki Pfau

## 应用与容器

<a id="big-iso"></a>

### 用大型 ISO 文件启动电脑

有些应用可以把 ISO 文件作为 USB 光驱中的 CD 提供给电脑，让电脑从中启动。内核会在 2.36 GB 处截断这样的 CD，对 Windows 来说太小。启用此选项后，更大的文件会以 DVD 形式呈现。在 `configs/` 中对应机型的文件里设置 `"big_iso": true` 即可开启。

来源：[usb_big_iso.patch](../patches/common/usb_big_iso.patch)，基于 [PiKVM](https://docs.pikvm.org/msd/)

<a id="ntfs"></a>

### NTFS 磁盘

让内核可以读写 Windows 格式化的 USB 磁盘。Android 一般不会自动打开它们，需要以 root 身份手动挂载。5.10 不支持。在 `configs/` 中对应机型的文件里设置 `"ntfs": true` 即可开启。

来源：[Linux 驱动 ntfs3](https://docs.kernel.org/filesystems/ntfs3.html)

## 兼容性

<a id="kmi-check"></a>

### KMI 检查

手机自带的驱动是为原厂内核编译的，我们的内核必须与它们完全匹配。每次编译都会检查这些驱动用到的函数是否都存在且未改变，否则编译失败。已知无法加载的少数驱动列在 [kmi_not_loadable.tsv](../.github/scripts/kmi_not_loadable.tsv) 中。

更多：[Android 文档：稳定的 KMI](https://source.android.com/docs/core/architecture/kernel/stable-kmi)

<a id="magisk-warning"></a>

### 安装程序的 Magisk 警告

安装程序在写入任何内容之前会检查 Magisk，因为在有 Magisk 的情况下刷入可能导致手机无法启动。音量上键停止：不会刷入任何内容，刷机应用显示安装失败。音量下键继续。

来源：[AnyKernel3](https://github.com/Bouteillepleine/AnyKernel3)
