# OnePlus 16

[中文](oneplus16_zh.md)

Nobody has confirmed yet that these kernels start on a phone, so we need your help. They are the stock kernel with root, or with root and SUSFS, and nothing else: no NoMount, no CVE fixes.

Only for the Chinese model (PYB110) on 17.0.2.301 or 17.0.2.302. `uname -r` must be `6.18.21-android17-5-g5489049a8442-ab16881216-4k`.

## Before you flash

- You need an unlocked bootloader and a computer with fastboot.
- Back up your data and your own `boot.img`.
- Rooted with AERA, Magisk or KernelSU LKM before? Flash the stock `init_boot` of your firmware first.
- Once on 302, never go back to 301 or older firmware. With gbl-root-hawi, stay on 301.

## Files

Take them from the newest [release](https://github.com/Bouteillepleine/OPlus-Kernels_SUSFS_NMS/releases) that lists the OnePlus 16.

| File | What it is |
|---|---|
| `AK3_OPlus-6.18_<manager>_….zip` | Root only, for Kernel Flasher. **Start with this one** |
| `AK3_OPlus-6.18-SUSFS_<manager>_….zip` | Root and SUSFS (without SUS_MAP and OPEN_REDIRECT), once the root only one starts |
| `boot_…_<manager>_….img` | The same kernels as a boot.img: `fastboot flash boot <file>` |
| `OP16_PYB110_17.0.2.301_CN01_stock_boot.img` | The original kernel, to go back. It's the same file in 301 and 302, so it is safe on both |

## Stuck on the logo?

Hold Vol Down + Power, then:

```sh
fastboot flash boot OP16_PYB110_17.0.2.301_CN01_stock_boot.img
fastboot reboot
```

## Tell us

[Report](https://github.com/Bouteillepleine/OPlus-Kernels_SUSFS_NMS/issues/new?template=test.yml) if it starts or not, with your firmware version, root manager and the file you used. Both answers help.
