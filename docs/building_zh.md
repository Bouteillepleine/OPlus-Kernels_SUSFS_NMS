# 构建

[English](building.md)

先 fork 本仓库，然后 Actions → 选择对应 root 的工作流 → Run workflow。内核 ZIP 位于该次运行的 Artifacts。

| Root | 工作流 |
|---|---|
| KernelSU Next | Build and Release OnePlus Kernels (KernelSU Next) |
| SukiSU Nova | Build and Release OnePlus Kernels (SukiSU) |
| BakaSU | Build and Release OnePlus Kernels (BakaSU) |
| FinaSU | Build and Release OnePlus Kernels (FinaSU) |
| KernelSU | Build and Release OnePlus Kernels (KernelSU) |

首次运行需勾选 `mirror_toolchains`，以填充本仓库的工具链缓存。

想在代码中尝试其他编译参数？请让分支名以 `test` 开头：它会读取构建缓存，但不会覆盖。

发布 Release：勾选 `make_release`。在某个管理器的工作流中勾选，发布该管理器的 Release；在 Build and Release OnePlus Kernels (all root managers) 中勾选，则发布一个包含所有已勾选管理器的 Release。

一加 16：在上述任一工作流的 `op_model` 中选择 `android17-6.18`，会构建原厂内核加 root，以及加 root 与 SUSFS 两个版本。目前还没有人反馈能开机。发布 Release 时至少还需包含一个其他内核。

发布前预览：对已完成的构建运行 Release dry run，发布说明与文件列表会写入该次运行的摘要，不会创建标签或 Release。
