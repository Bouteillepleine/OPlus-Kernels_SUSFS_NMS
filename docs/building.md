# Building

[中文](building_zh.md)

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
