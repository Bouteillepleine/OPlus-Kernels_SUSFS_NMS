# 一加 16

[English](oneplus16.md)

目前还没有人确认这些内核能在手机上启动，我们需要你的帮助。它们是原厂内核加 root，或加 root 与 SUSFS，不含其他内容：没有 NoMount，也没有 CVE 修复。

仅适用于国行 PYB110，系统 17.0.2.301 或 17.0.2.302。`uname -r` 必须为 `6.18.21-android17-5-g5489049a8442-ab16881216-4k`。

## 刷入前

- 需要已解锁的 Bootloader 和装有 fastboot 的电脑。
- 请先备份数据和自己的 `boot.img`。
- 曾用 AERA、Magisk 或 KernelSU LKM 获取 root？请先刷入你固件的原厂 `init_boot`。
- 升级到 302 后切勿降级到 301 或更早的系统。使用 gbl-root-hawi 时请停留在 301。

## 文件

请从列有一加 16 的最新 [Release](https://github.com/Bouteillepleine/OPlus-Kernels_SUSFS_NMS/releases) 下载。

| 文件 | 说明 |
|---|---|
| `AK3_OPlus-6.18_<管理器>_….zip` | 仅 root，用 Kernel Flasher 刷入。**请先刷这个** |
| `AK3_OPlus-6.18-SUSFS_<管理器>_….zip` | root 与 SUSFS（不含 SUS_MAP 与 OPEN_REDIRECT），仅 root 版能启动后再刷 |
| `boot_…_<管理器>_….img` | 相同内核的 boot.img：`fastboot flash boot <文件>` |
| `OP16_PYB110_17.0.2.301_CN01_stock_boot.img` | 原厂内核，用于恢复。301 与 302 的该文件完全相同，两个版本均可刷入 |

## 卡在开机画面？

按住音量下 + 电源键，然后执行：

```sh
fastboot flash boot OP16_PYB110_17.0.2.301_CN01_stock_boot.img
fastboot reboot
```

## 反馈

无论能否启动，都请[告诉我们](https://github.com/Bouteillepleine/OPlus-Kernels_SUSFS_NMS/issues/new?template=test.yml)，并附上系统版本、root 管理器和所用文件。
