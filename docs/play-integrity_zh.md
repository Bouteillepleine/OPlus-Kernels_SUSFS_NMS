# Play Integrity 与内核名称

[English](play-integrity.md)

每个内核都带有其基准固件的原厂名称与构建日期。如果你的手机运行其他版本，Play Integrity 的 DEVICE 和 STRONG 可能无法通过。请设置你自己固件的值：

1. 使用刷入前保存的原厂 `uname -a`。如果没有保存，请在 luigimak 的[在线表格](https://luigimak.github.io/oem-kernel-build-version/)中查找你的固件版本，或在 [uname.md](uname.md) 中查找你的机型。
2. 安装 [SUSFS 模块](https://github.com/sidex15/susfs4ksu-module)（每个 Release 也附带）并重启。安装时请保持联网，以获取最新的 SUSFS 工具。使用 BakaSU 时，请先在应用设置中关闭 SUSFS 管理：否则该模块会覆盖 `ksud`，`su` 将失效。
3. 打开模块页面，在 **Kernel Uname** 中把两个值分别填入 **Spoof Kernel Version** 和 **Spoof Kernel Build**，勾选这两项和 **Spoof on boot**，然后点击 **Make it SuS**。
4. 用 `uname -rv` 检查，再重新测试 Play Integrity。

每次系统更新后都要更新这两个值。如果想不通过页面先试用，请以 root 身份运行以下命令，重启后失效：

```sh
/data/adb/ksu/bin/ksu_susfs set_uname '<Release>' '<Version>'
```

它覆盖 `uname`、`/proc/version` 以及 `kernel.osrelease`/`kernel.version`。如果设置的版本号（例如 6.12.58）与内核不同，应用仍可通过 vDSO 读到真实版本号。
