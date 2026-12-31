# Release and Version strings

Each kernel's per-device stock values for `ksu_susfs set_uname '<Release>' '<Version>'`.

OPPO and Realme rows are untested.

Each string belongs to one firmware build, the newest one when the row was added. On any other build use your own stock `uname -a`, read before flashing. If the version in it (such as 6.12.58) differs from the kernel's, apps can still read the real one through the vDSO.

For older or newer firmware, or a device not listed here, look up the stock strings in luigimak's [web table](https://luigimak.github.io/oem-kernel-build-version/) or [OEM-kbv app](https://github.com/luigimak/oem-kernel-build-version/releases). They are read from the OTA packages.

## OPlus-5.10

android12-5.10 · OnePlus 10 Pro, 10T, 11R, 10R, Ace, Ace Pro, Ace Racing, Ace 2, Ace 2V, Nord 3, Pad (2023), Pad Go · OPPO Find X5 Pro, Find X5 Pro (Dimensity), Find N2, Find N2 Flip, Reno 8 Pro+, Reno 9 Pro, Reno 9 Pro+, Reno 10 Pro (PHV110), Reno 10 Pro+, Reno 11 Pro (PJJ110), Pad 2

| Devices | Release | Version |
|---|---|---|
| OPPO Find X5 Pro A15 EU | <code>5.10.226-android12-9-o-g38c767cb66ac</code> | <code>#1 SMP PREEMPT Fri Oct 10 09:46:07 UTC 2025</code> |
| OnePlus 10 Pro A16 CN | <code>5.10.236-android12-9-o-g3317261f9fa1</code> | <code>#1 SMP PREEMPT Thu May 21 09:44:57 UTC 2026</code> |
| OnePlus Ace Racing A15 CN | <code>5.10.236-android12-9-o-g38e2c85bc7af</code> | <code>#1 SMP PREEMPT Mon Jan 12 09:35:58 UTC 2026</code> |
| OnePlus 10T A15 EU/IN<br>OnePlus Ace Pro A15 CN | <code>5.10.236-android12-9-o-g55571f3ffcfa</code> | <code>#1 SMP PREEMPT Sat Feb 28 09:56:13 UTC 2026</code> |
| OPPO Find X5 Pro (Dimensity) A16 CN | <code>5.10.236-android12-9-o-g5d0c9c9ae7b5</code> | <code>#1 SMP PREEMPT Wed Mar 25 10:43:00 UTC 2026</code> |
| OnePlus Ace A15 CN | <code>5.10.236-android12-9-o-g6973d81cd2ac</code> | <code>#1 SMP PREEMPT Tue Feb 10 13:50:12 UTC 2026</code> |
| OPPO Find N2 A16 CN | <code>5.10.236-android12-9-o-g74d132f4467a</code> | <code>#1 SMP PREEMPT Fri Apr 10 03:27:19 UTC 2026</code> |
| OnePlus 10 Pro A16 EU/GLO/IN | <code>5.10.236-android12-9-o-g9cbeeefc70f0</code> | <code>#1 SMP PREEMPT Fri May 22 10:05:00 UTC 2026</code> |
| OnePlus Nord 3 A16 EU/GLO/IN | <code>5.10.246-android12-9-o-g1de846f1c878-dirty</code> | <code>#1 SMP PREEMPT Mon Nov 23 09:26:30 UTC 2026</code> |
| OnePlus 11R A16 IN | <code>5.10.246-android12-9-o-g21d44ecba6e6</code> | <code>#1 SMP PREEMPT Sat Oct 31 11:44:20 UTC 2026</code> |
| OnePlus Ace 2V A16 CN | <code>5.10.246-android12-9-o-g288c2c3287ed</code> | <code>#1 SMP PREEMPT Fri Sep 4 02:12:31 UTC 2026</code> |
| OnePlus Ace 2 A16 CN | <code>5.10.246-android12-9-o-g374dd24caf16</code> | <code>#1 SMP PREEMPT Tue Oct 20 10:24:13 UTC 2026</code> |
| OPPO Reno 8 Pro+ A15 CN | <code>5.10.246-android12-9-o-g4d535811ba4c</code> | <code>#1 SMP PREEMPT Mon Aug 24 07:16:31 UTC 2026</code> |
| OPPO Reno 9 Pro A15 CN | <code>5.10.246-android12-9-o-g69d30bbb393e</code> | <code>#1 SMP PREEMPT Thu Sep 24 07:09:22 UTC 2026</code> |
| OPPO Reno 9 Pro+ A16 CN | <code>5.10.246-android12-9-o-g7504b29fb4db</code> | <code>#1 SMP PREEMPT Wed Oct 14 07:33:42 UTC 2026</code> |
| OnePlus 10R A15 IN | <code>5.10.246-android12-9-o-g700a50cc12e8-dirty</code> | <code>#1 SMP PREEMPT Mon Oct 12 06:15:19 UTC 2026</code> |
| OnePlus Pad A16 GLO | <code>5.10.246-android12-9-o-g7f5875ef8cc9-dirty</code> | <code>#1 SMP PREEMPT Tue Nov 10 12:45:08 UTC 2026</code> |
| OnePlus Pad Go A14 IN | <code>5.10.246-android12-9-o-g91bb76791cb7</code> | <code>#1 SMP PREEMPT Tue Oct 20 12:42:22 UTC 2026</code> |
| OPPO Reno 10 Pro+ A16 CN | <code>5.10.246-android12-9-o-g931a7e2ba585</code> | <code>#1 SMP PREEMPT Thu Aug 13 10:46:39 UTC 2026</code> |
| OPPO Reno 11 Pro (PJJ110) A16 CN | <code>5.10.246-android12-9-o-gb00bae9944f9</code> | <code>#1 SMP PREEMPT Thu Oct 15 02:36:52 UTC 2026</code> |
| OPPO Pad 2 A16 CN | <code>5.10.246-android12-9-o-gbaf80bf828c2-dirty</code> | <code>#1 SMP PREEMPT Wed Nov 4 06:27:52 UTC 2026</code> |
| OPPO Reno 10 Pro (PHV110) A15 CN | <code>5.10.246-android12-9-o-gd1b5abfb5655</code> | <code>#1 SMP PREEMPT Wed Sep 16 08:39:47 UTC 2026</code> |
| OPPO Find N2 Flip A16 CN | <code>5.10.246-android12-9-o-gfadec6f4f731</code> | <code>#1 SMP PREEMPT Fri Sep 4 03:40:43 UTC 2026</code> |

## OPlus-5.15

android13-5.15 · OnePlus 11, 12R, Ace 2 Pro, Ace 3, Open, Nord CE4 · OPPO Find N3, Find X6 Pro, K12, K12 Plus, PLL110

| Devices | Release | Version |
|---|---|---|
| OPPO Find N3 A16 CN | <code>5.15.180-android13-8-o-01179-g408877dae2c9</code> | <code>#1 SMP PREEMPT Tue Jun 9 13:04:38 UTC 2026</code> |
| OnePlus 11 A16 CN<br>OnePlus Ace 3 A16 CN<br>OnePlus Open A16 IN<br>OPPO K12 A16 CN<br>OPPO K12 Plus A16 CN | <code>5.15.197-android13-8-o-01214-gbee5b6ef6244</code> | <code>#1 SMP PREEMPT Fri Aug 7 06:32:56 UTC 2026</code> |
| OnePlus 11 A16 EU/GLO/IN | <code>5.15.197-android13-8-o-01215-g1a4a9c50eb26</code> | <code>#1 SMP PREEMPT Mon Nov 16 14:31:51 UTC 2026</code> |
| OnePlus Nord CE4 A16 IN | <code>5.15.197-android13-8-o-01215-gc8a5240b534c</code> | <code>#1 SMP PREEMPT Thu Nov 5 01:41:16 UTC 2026</code> |
| OnePlus Open A16 EU | <code>5.15.197-android13-8-o-01215-gdd3606e4852a</code> | <code>#1 SMP PREEMPT Fri Nov 13 11:11:04 UTC 2026</code> |
| OnePlus Ace 2 Pro A16 CN<br>OPPO Find X6 Pro A16 CN | <code>5.15.197-android13-8-o-01215-gebb3f44fc108</code> | <code>#1 SMP PREEMPT Thu Nov 12 10:10:56 UTC 2026</code> |
| OnePlus 12R A16 EU/GLO/IN | <code>5.15.197-android13-8-o-01215-gf9f4c5f8e15a</code> | <code>#1 SMP PREEMPT Thu Nov 5 14:57:43 UTC 2026</code> |
| OnePlus 11 A17 CN/EU/GLO/IN<br>OnePlus 12R A17 IN<br>OnePlus Ace 3 A17 CN<br>OPPO Find X6 Pro A17 CN | <code>5.15.197-android13-8-o-01222-g5db9a745ae6b</code> | <code>#1 SMP PREEMPT Mon Sep 14 03:10:26 UTC 2026</code> |
| OnePlus Open A17 IN | <code>5.15.197-android13-8-o-01222-g94e548fab035</code> | <code>#1 SMP PREEMPT Thu Oct 22 03:09:59 UTC 2026</code> |
| OPPO PLL110 A16 CN | <code>5.15.197-android13-8-o-01328-g85a48af44353</code> | <code>#1 SMP PREEMPT Fri Aug 7 08:35:48 UTC 2026</code> |

## OPlus-6.1

android14-6.1 · OnePlus 12, 13R, Ace 3 Pro, Ace 3V, Ace 5, Nord 4, Nord 5, Nord CE6, Pad Pro, Pad 2, Turbo 6V · OPPO Find X7 Ultra, K12s, K13 5G, Pad 3 Pro · Realme GT5 Pro, GT6

| Devices | Release | Version |
|---|---|---|
| OnePlus Ace 5 A16 CN | <code>6.1.141-android14-11-o-g41d58e50fc53</code> | <code>#1 SMP PREEMPT Wed Jul 29 08:14:47 UTC 2026</code> |
| OnePlus Pad Pro A16 CN<br>OPPO Pad 3 Pro A16 CN | <code>6.1.141-android14-11-o-g5cdab3b518c1</code> | <code>#1 SMP PREEMPT Tue Jun 30 05:53:43 UTC 2026</code> |
| OnePlus 12 A16 CN | <code>6.1.141-android14-11-o-g659d588fa0da</code> | <code>#1 SMP PREEMPT Thu Aug  6 07:53:55 UTC 2026</code> |
| Realme GT5 Pro A16 CN | <code>6.1.141-android14-11-o-g6ed3e67335d5</code> | <code>#1 SMP PREEMPT Mon Aug 10 17:46:19 UTC 2026</code> |
| Realme GT6 A16 CN | <code>6.1.141-android14-11-o-g7598c3221214</code> | <code>#1 SMP PREEMPT Tue Aug 11 06:33:03 UTC 2026</code> |
| OPPO Find X7 Ultra A16 CN | <code>6.1.141-android14-11-o-gb6893081c037</code> | <code>#1 SMP PREEMPT Fri Aug  7 09:08:59 UTC 2026</code> |
| OnePlus 12 A16 EU/GLO/IN<br>OnePlus 13R A16 EU/GLO/IN<br>OnePlus Ace 3 Pro A16 CN<br>OnePlus Ace 3V A16 CN<br>OnePlus Nord 5 A16 EU<br>OnePlus Nord CE6 A16 GLO/IN<br>OnePlus Turbo 6V A16 CN<br>OPPO K12s A16 CN | <code>6.1.157-android14-11-o-g00d81d97d759</code> | <code>#1 SMP PREEMPT Fri Aug  7 09:40:54 UTC 2026</code> |
| OnePlus Pad Pro A17 CN | <code>6.1.157-android14-11-o-g0b12acfd4d40</code> | <code>#1 SMP PREEMPT Tue Nov  3 15:19:08 UTC 2026</code> |
| OnePlus Nord 5 A16 GLO/IN | <code>6.1.157-android14-11-o-g1928d4729d64</code> | <code>#1 SMP PREEMPT Mon Nov 16 14:34:53 UTC 2026</code> |
| OnePlus 12 A17 EU | <code>6.1.157-android14-11-o-g3d5d51510424</code> | <code>#1 SMP PREEMPT Tue Oct 27 08:38:28 UTC 2026</code> |
| OnePlus Pad 2 A17 EU/IN | <code>6.1.157-android14-11-o-g3ea239305afa</code> | <code>#1 SMP PREEMPT Tue Nov  3 15:20:46 UTC 2026</code> |
| OnePlus Turbo 6V A17 CN | <code>6.1.157-android14-11-o-g5f64f501685f</code> | <code>#1 SMP PREEMPT Fri Oct 30 14:36:21 UTC 2026</code> |
| OPPO K13 5G A16 IN | <code>6.1.157-android14-11-o-g7cf434e42070</code> | <code>#1 SMP PREEMPT Mon Nov  9 10:09:32 UTC 2026</code> |
| OnePlus Pad 2 A16 EU/IN | <code>6.1.157-android14-11-o-g8c36d0738894</code> | <code>#1 SMP PREEMPT Tue Nov 10 12:50:10 UTC 2026</code> |
| OnePlus 12 A17 GLO/IN | <code>6.1.157-android14-11-o-g8d67660c4543</code> | <code>#1 SMP PREEMPT Wed Nov 18 15:47:37 UTC 2026</code> |
| OnePlus Nord 4 A16 EU/GLO/IN | <code>6.1.157-android14-11-o-gc8e1ec6e08ae</code> | <code>#1 SMP PREEMPT Fri Nov 13 10:48:48 UTC 2026</code> |
| Realme GT5 Pro A17 CN | <code>6.1.157-android14-11-o-gdb34703cc893</code> | <code>#1 SMP PREEMPT Tue Oct 20 14:12:10 UTC 2026</code> |
| OnePlus Ace 5 A17 CN | <code>6.1.157-android14-11-o-gdc612721d560</code> | <code>#1 SMP PREEMPT Wed Dec  2 03:09:36 UTC 2026</code> |
| OnePlus 12 A17 CN | <code>6.1.157-android14-11-o-ge6e1b4945763</code> | <code>#1 SMP PREEMPT Tue Oct 27 04:05:48 UTC 2026</code> |
| OnePlus 13R A17 EU/GLO/IN | <code>6.1.157-android14-11-o-gf068d80bf43b</code> | <code>#1 SMP PREEMPT Wed Dec  2 09:36:08 UTC 2026</code> |
| OnePlus Nord CE6 A17 GLO/IN | <code>6.1.157-android14-11-o-gf5ec2d744f81</code> | <code>#1 SMP PREEMPT Fri Oct 30 14:35:32 UTC 2026</code> |
| OnePlus Ace 3 Pro A17 CN<br>OnePlus Ace 3V A17 CN<br>OnePlus Nord 5 A17 IN<br>Realme GT6 A17 CN | <code>6.1.157-android14-11-o-gfa18a61ca1b1</code> | <code>#1 SMP PREEMPT Sun Oct 18 09:41:36 UTC 2026</code> |

## OPlus-6.1-MTK

android14-6.1 · MediaTek · OnePlus Ace 5 Racing, Nord CE5, Turbo 6X (unverified), Pad (MT6897), Pad Go 2 · OPPO Reno 16 F, K15 · Realme 16 Pro, GT7 (RMX5061)

| Devices | Release | Version |
|---|---|---|
| Realme 16 Pro A16 EU | <code>6.1.157-android14-11-o-g323014439daa</code> | <code>#1 SMP PREEMPT Thu Nov  5 11:07:27 UTC 2026</code> |
| OPPO Reno 16 F A17 EU/ID/IN/MY/SG/TH/TW/VN | <code>6.1.157-android14-11-o-g480d2ac7ac4f</code> | <code>#1 SMP PREEMPT Thu Nov  5 13:12:33 UTC 2026</code> |
| Realme GT7 A16 EU/IN | <code>6.1.157-android14-11-o-g78d995d4a8ab</code> | <code>#1 SMP PREEMPT Thu Sep 10 12:00:30 UTC 2026</code> |
| OnePlus Pad (MT6897) A16 CN | <code>6.1.157-android14-11-o-ga55e23467c6c</code> | <code>#1 SMP PREEMPT Mon Sep 21 07:26:02 UTC 2026</code> |
| OPPO Reno 16 F A16 EU/ID/IN/MY/SG/TH/TW/VN | <code>6.1.157-android14-11-o-gb95c4abd149a</code> | <code>#1 SMP PREEMPT Tue Sep  8 08:10:30 UTC 2026</code> |
| OPPO K15 A16 CN | <code>6.1.157-android14-11-o-gb95c4abd149a</code> | <code>#1 SMP PREEMPT Tue Sep 15 07:59:37 UTC 2026</code> |
| Realme 16 Pro A16 IN | <code>6.1.157-android14-11-o-gc2dad16af736</code> | <code>#1 SMP PREEMPT Mon Aug 31 05:29:06 UTC 2026</code> |
| OnePlus Ace 5 Racing A16 CN | <code>6.1.157-android14-11-o-gc2dad16af736</code> | <code>#1 SMP PREEMPT Thu Aug  6 13:42:17 UTC 2026</code> |
| OnePlus Pad Go 2 A16 EU/GLO | <code>6.1.157-android14-11-o-gc5211b195c71</code> | <code>#1 SMP PREEMPT Tue Nov 10 12:11:39 UTC 2026</code> |
| OnePlus Nord CE5 A16 EU/GLO/IN | <code>6.1.157-android14-11-o-gc7c35739be05</code> | <code>#1 SMP PREEMPT Wed Nov 11 10:20:11 UTC 2026</code> |
| OnePlus Turbo 6X (unverified) A16 CN | <code>6.1.157-android14-11-o-gfc3cb7f3185f</code> | <code>#1 SMP PREEMPT Fri Oct  9 04:12:21 UTC 2026</code> |
| OnePlus Pad Go 2 A17 EU/GLO | <code>6.1.172-android14-11-o-g24bc80a20624</code> | <code>#1 SMP PREEMPT Thu Dec 10 05:14:03 UTC 2026</code> |
| Realme GT7 A17 IN | <code>6.1.172-android14-11-o-gda8dce8b8555</code> | <code>#1 SMP PREEMPT Tue Dec 15 23:51:21 UTC 2026</code> |
| Realme GT7 A17 EU | <code>6.1.172-android14-11-o-gf87ad508a2ff</code> | <code>#1 SMP PREEMPT Fri Nov 13 10:29:46 UTC 2026</code> |
| OnePlus Nord CE5 A17 IN | <code>6.1.172-android14-11-o-gf87ad508a2ff</code> | <code>#1 SMP PREEMPT Mon Nov 30 14:17:37 UTC 2026</code> |
| Realme 16 Pro A17 IN | <code>6.1.172-android14-11-o-gf87ad508a2ff</code> | <code>#1 SMP PREEMPT Tue Dec  8 13:44:29 UTC 2026</code> |
| OnePlus Ace 5 Racing A17 CN | <code>6.1.172-android14-11-o-gf87ad508a2ff</code> | <code>#1 SMP PREEMPT Fri Dec 11 04:20:04 UTC 2026</code> |
| OnePlus Pad (MT6897) A17 CN | <code>6.1.172-android14-11-o-gf87ad508a2ff</code> | <code>#1 SMP PREEMPT Wed Dec 16 11:31:48 UTC 2026</code> |

## OPlus-6.6

android15-6.6 · OnePlus 13, 13S, 13T, Ace 5 Pro, Ace 5 Ultra, Ace 6, Turbo 6, Nord 6, Pad 2 (MT6991, unverified), Pad 2 Pro, Pad 3 · OPPO Find N5, Find X8, Find X8 Pro, Find X8 Ultra, Find X8s, Find X8s+, Find X9s, Reno 14 Pro, Reno 15 5G, Reno 15 Pro, Reno 15c, Reno 16, Reno 16 Pro, K13 Turbo, K13 Turbo Pro, K15 Pro, K15 Pro+, Pad 4 Pro, Pad 5 (OPD2506) · Realme 16 Pro+, GT7 (China, RMX6688, unverified), GT7 Pro, GT7T

| Devices | Release | Version |
|---|---|---|
| OnePlus Pad 2 (MT6991, unverified) A16 | <code>6.6.89-android15-8-gf4dc45704e54-abogki446052083-4k</code> | <code>#1 SMP PREEMPT Fri Sep 19 06:13:40 UTC 2025</code> |
| OPPO Find X9s A16 ID/IN/MY/SG/TH/TW/VN | <code>6.6.118-android15-8-g0b9c3bf6db7f-ab14877662-4k</code> | <code>#1 SMP PREEMPT Thu Feb 12 11:03:50 UTC 2026</code> |
| OPPO Find N5 A16 CN<br>Realme 16 Pro+ A16 EU/IN<br>Realme GT7 Pro A16 EU/IN | <code>6.6.118-android15-8-g2e6b9c3812c5-ab15114928-4k</code> | <code>#1 SMP PREEMPT Mon Mar 30 10:41:25 UTC 2026</code> |
| OPPO Find X8 A17 CN/IN<br>OPPO Find X8 Pro A17 CN/IN<br>OPPO Find X9s A17 ID/IN/MY/SG/TH/VN<br>OPPO Reno 16 Pro A17 MY/TH/VN<br>Realme GT7T A17 IN | <code>6.6.118-android15-8-g443a198f58bf-ab16467009-4k</code> | <code>#1 SMP PREEMPT Tue Sep 29 05:28:02 UTC 2026</code> |
| OPPO Reno 16 A16 CN | <code>6.6.118-android15-8-g5c377233d0f1-abogki510215125-4k</code> | <code>#1 SMP PREEMPT Wed May  6 10:54:50 UTC 2026</code> |
| OnePlus 13 A16 CN<br>OnePlus 13T A16 CN<br>OnePlus Ace 5 Pro A16 CN<br>OnePlus Ace 6 A16 CN<br>OPPO Find X8 Ultra A16 CN<br>OPPO K15 Pro A16 CN<br>OPPO K15 Pro+ A16 CN<br>Realme GT7 Pro A16 CN | <code>6.6.118-android15-8-g93e223c276e7-abogki500782043-4k</code> | <code>#1 SMP PREEMPT Wed Apr  8 15:08:30 UTC 2026</code> |
| OnePlus Ace 5 Pro A17 CN<br>OnePlus Turbo 6 A16 CN, A17 CN<br>OPPO Reno 15 Pro A16 CN<br>OPPO Reno 15 Pro A17 CN<br>OPPO Find X8s A17 CN<br>OPPO Find X8s+ A17 CN<br>OPPO K13 Turbo A16 CN<br>OPPO K13 Turbo Pro A16 CN<br>OPPO Pad 5 (OPD2506) A16 CN<br>OPPO Reno 14 Pro A16 CN<br>OPPO Reno 15c A16 CN | <code>6.6.118-android15-8-g9bc34d5b0c79-abogki537459655-4k</code> | <code>#1 SMP PREEMPT Wed Jul 22 09:32:35 UTC 2026</code> |
| OnePlus Ace 5 Ultra A17 CN<br>OPPO Reno 16 A17 CN<br>OPPO Reno 16 Pro A17 CN | <code>6.6.118-android15-8-gb1422e39c313-abogki552867473-4k</code> | <code>#1 SMP PREEMPT Fri Sep  4 10:53:44 UTC 2026</code> |
| OnePlus 13 A16 EU/GLO/IN, A17 EU<br>OnePlus 13S A16 IN<br>OnePlus Nord 6 A16 GLO/IN, A17 GLO/IN<br>OnePlus Pad 2 Pro A16 CN, A17 CN<br>OnePlus Pad 3 A16 EU/GLO/IN, A17 EU/GLO/IN<br>OPPO Find N5 A16 SG<br>OPPO Find X8 Pro A16 EU/IN<br>OPPO Find X8 Pro A17 EU<br>OPPO Find X9s A17 TW<br>OPPO Reno 16 A16 EU/ID/IN/MY/SG/TH/TW/VN<br>OPPO Reno 16 A17 IN/TW<br>OPPO Reno 16 Pro A16 EU/ID/MY/TH/VN<br>OPPO Reno 16 Pro A17 EU/ID<br>OPPO Pad 4 Pro A16 CN<br>OPPO Pad 4 Pro A17 CN<br>OPPO Reno 15 5G A16 EU<br>Realme 16 Pro+ A17 EU<br>Realme GT7T A16 EU/IN<br>Realme GT7T A17 EU | <code>6.6.118-android15-8-gc4127a25dcf3-ab15863337-4k</code> | <code>#1 SMP PREEMPT Wed Jul 15 13:58:53 UTC 2026</code> |
| OnePlus 13 A17 GLO/IN<br>OnePlus 13S A17 IN<br>OPPO Find N5 A17 CN/SG<br>OPPO Reno 16 A17 ID/MY/TH/VN<br>Realme 16 Pro+ A17 IN<br>Realme GT7 Pro A17 EU/IN | <code>6.6.118-android15-8-gcfe96e1b603c-ab16683816-4k</code> | <code>#1 SMP PREEMPT Wed Oct 21 21:38:07 UTC 2026</code> |
| OnePlus 13 A17 CN<br>OnePlus 13T A17 CN<br>OnePlus Ace 6 A17 CN<br>OPPO Find X8 Ultra A17 CN<br>Realme GT7 Pro A17 CN | <code>6.6.118-android15-8-ge10635625ae9-abogki577807702-4k</code> | <code>#1 SMP PREEMPT Fri Oct 23 14:59:05 UTC 2026</code> |
| OnePlus Ace 5 Ultra A16 CN<br>OPPO Find X8s A16 CN<br>OPPO Find X8s+ A16 CN | <code>6.6.118-android15-8-ge58033dc8ea6-abogki498046332-4k</code> | <code>#1 SMP PREEMPT Sun Mar 29 12:31:26 UTC 2026</code> |
| OPPO Find X8 A16 CN/IN<br>OPPO Find X8 Pro A16 CN | <code>6.6.118-android15-8-gebdfad32d749-ab15099304-4k</code> | <code>#1 SMP PREEMPT Thu Mar 26 19:01:13 UTC 2026</code> |

## OPlus-6.12-GEN5

android16-6.12 gen 5 · OnePlus 15, 15R, 15T, Ace 6T · OPPO Find N6, Find X9, Find X9 Pro · Realme GT8 Pro, Neo 8

Android 16 up to 16.0.10.50x. The 15R and GT8 Pro strings of these builds are not listed: read yours before flashing.

| Devices | Release | Version |
|---|---|---|
| OPPO Find X9 A16 CN<br>OPPO Find X9 Pro A16 CN | <code>6.12.23-android16-5-g82efd98459a2-ab14457512-4k</code> | <code>#1 SMP PREEMPT Tue Nov 18 18:08:47 UTC 2025</code> |
| OnePlus 15 A16 CN | <code>6.12.23-android16-5-gb2a876903b49-ab14541642-4k</code> | <code>#1 SMP PREEMPT Fri Dec  5 02:05:55 UTC 2025</code> |
| OnePlus 15 A16 NA | <code>6.12.23-android16-5-gb3b66ace21e0-ab14672634-4k</code> | <code>#1 SMP PREEMPT Tue Jan  6 12:51:54 UTC 2026</code> |
| OnePlus 15T A16 CN<br>OnePlus Ace 6T A16 CN<br>OPPO Find N6 A16 APC/CN/SG/TW<br>Realme Neo 8 A16 CN | <code>6.12.38-android16-5-g844001fb8721-ab14552068-4k</code> | <code>#1 SMP PREEMPT Fri Dec  5 02:15:49 UTC 2025</code> |

## OPlus-6.12-GEN6

android16-6.12 gen 6 · OnePlus 15, 15R, 15T, Ace 6T, Ace 6 Ultra, Pad 3 Pro, Pad 4 · OPPO Find N6, Find X9, Find X9 Pro, Find X9 Ultra, Find X9s Pro, Pad 5 Pro, Pad Mini · Realme GT8 Pro, Neo 8

| Devices | Release | Version |
|---|---|---|
| OnePlus Ace 6 Ultra A16 CN<br>OnePlus Pad 3 Pro A16 CN<br>OnePlus Pad 4 A16 GLO/IN<br>OPPO Find X9 Ultra A16 APC/EU/ID/JP/MX/SG/TH/TW/VN<br>OPPO Pad 5 Pro A16 CN<br>OPPO Pad Mini A16 CN | <code>6.12.58-android16-6-g7704a1ae279b-ab15213644-4k</code> | <code>#1 SMP PREEMPT Wed Apr 15 18:09:38 UTC 2026</code> |
| OnePlus 15 A16 EU/GLO/IN<br>OnePlus 15R A16 EU/GLO/IN<br>OPPO Find X9 A16 EU/ID/IN/MY/SG/TH/TW/VN<br>OPPO Find X9 Pro A16 APC/EU/ID/IN/MY/SG/TH/TW/VN<br>Realme GT8 Pro A16 EU/IN | <code>6.12.58-android16-6-g925a103d123c-ab15898589-4k</code> | <code>#1 SMP PREEMPT Mon Jul 20 17:37:05 UTC 2026</code> |
| OPPO Find X9 Ultra A17 JP<br>OPPO Pad Mini A17 CN | <code>6.12.69-android16-6-g242e1a07f878-ab15865446-4k</code> | <code>#1 SMP PREEMPT Wed Jul 15 11:18:49 UTC 2026</code> |
| OnePlus 15 A17 CN/EU/GLO/IN<br>OnePlus Pad 4 A17 GLO/IN<br>OPPO Find N6 A17 APC/TW<br>OPPO Find X9 A17 EU<br>OPPO Find X9 Pro A17 APC/CN/EU/ID/IN/MY/SG/TH/TW/VN<br>OPPO Find X9 Ultra A17 EU/MX/TW | <code>6.12.69-android16-6-g5fd39602326e-ab16372235-4k</code> | <code>#1 SMP PREEMPT Thu Sep 17 08:57:15 UTC 2026</code> |
| OnePlus 15R A17 EU/GLO/IN<br>OnePlus 15T A17 CN<br>OnePlus Ace 6 Ultra A17 CN<br>OnePlus Ace 6T A17 CN<br>OnePlus Pad 3 Pro A17 CN<br>OPPO Find N6 A17 CN/SG<br>OPPO Find X9 A17 CN/ID/IN/MY/SG/TH/TW/VN<br>OPPO Find X9 Ultra A17 CN/ID/IN/MY/SG/TH/VN<br>OPPO Find X9s Pro A17 CN<br>Realme GT8 Pro A17 CN/EU/IN<br>Realme Neo 8 A17 CN | <code>6.12.69-android16-6-gb1d12d482d76-ab16966461-4k</code> | <code>#1 SMP PREEMPT Wed Nov 18 12:14:59 UTC 2026</code> |

## OPlus-6.18

android17-6.18 · OnePlus 16 (test build)

| Devices | Release | Version |
|---|---|---|
| OnePlus 16 A17 CN | <code>6.18.21-android17-5-g5489049a8442-ab16881216-4k</code> | <code>#1 SMP PREEMPT Mon Nov  9 22:27:53 UTC 2026</code> |

## POCO

Only the stock drivers were checked, on one region of each phone, and they fit the kernel named here. The installer shows a warning before it flashes. Keep your stock `boot.img`.

The 5.10 to 6.12 installers refuse the other POCO models on their current firmware.

| Devices | Kernel | Release | Version |
|---|---|---|---|
| POCO F4 GT A14 EEA/GLO/ID/RU/TR/TW | OPlus-5.10 | <code>5.10.209-android12-9-00019-g4ea09a298bb4-ab12292661</code> | <code>#1 SMP PREEMPT Wed Aug 28 22:16:09 UTC 2024</code> |
| POCO F5 A15 EEA/GLO/ID/IN/RU/TR/TW<br>POCO F5 Pro A15 EEA/GLO/RU/TR/TW | OPlus-5.10 | <code>5.10.236-android12-9-00003-gfb24cf99ad97-ab14313284</code> | <code>#1 SMP PREEMPT Tue Oct 21 03:03:12 UTC 2025</code> |
| POCO M6 Pro 5G A15 EEA/GLO/IN/TW<br>POCO Pad 5G A16 EEA/GLO/IN/RU<br>POCO Pad A16 EEA/GLO/ID/IN/RU/TR/TW | OPlus-5.10 | <code>5.10.246-android12-9-00012-g730d06ec05ff-ab15159037</code> | <code>#1 SMP PREEMPT Tue Apr 7 14:07:39 UTC 2026</code> |
| POCO X6 5G A16 EEA/GLO/ID/IN/RU/TR/TW | OPlus-5.10 | <code>5.10.246-android12-9-00021-gc9ff65e4f0d7-ab15866348</code> | <code>#1 SMP PREEMPT Tue Jul 14 17:45:19 UTC 2026</code> |
| POCO F6 Pro A16 GLO/RU/TW<br>POCO Pad C1 A16 EEA/GLO/ID/RU/TR/TW | OPlus-5.15 | <code>5.15.194-android13-8-00019-gf4321180a397-ab15212794</code> | <code>#1 SMP PREEMPT Wed Apr 15 01:39:41 UTC 2026</code> |
| POCO F6 Pro A17 EEA | OPlus-5.15 | <code>5.15.197-android13-8-00017-g6a42d5ffa908-ab15936251</code> | <code>#1 SMP PREEMPT Fri Jul 24 09:15:28 UTC 2026</code> |
| POCO F7 A17 EEA/GLO<br>POCO F7 Ultra A17 EEA/GLO/ID/RU/TR/TW<br>POCO F8 Pro A17 EEA/GLO/ID/RU/TR/TW<br>POCO X7 Pro A17 ID (the installer refuses it) | OPlus-6.6 | <code>6.6.118-android15-8-g0908354dac1b-ab16143355-4k</code> | <code>#1 SMP PREEMPT Thu Aug 20 09:40:32 UTC 2026</code> |
| POCO M8 Power 5G A16 IN | OPlus-6.6 | <code>6.6.118-android15-8-g666ad52b8230-ab15657065-4k</code> | <code>#1 SMP PREEMPT Tue Jun 16 16:19:30 UTC 2026</code> |
| POCO X8 A16 ID/IN/RU/TR/TW<br>POCO X8 A17 EEA | OPlus-6.6 | <code>6.6.118-android15-8-gb9cc6ec16bc8-abogki536571621-4k</code> | <code>#1 SMP PREEMPT Mon Jul 20 11:15:20 UTC 2026</code> |
| POCO M7 5G A16 IN<br>POCO M8 5G A17 EEA/GLO<br>POCO X8 A17 GLO<br>POCO X8s A16 EEA/GLO/RU/TR | OPlus-6.6 | <code>6.6.118-android15-8-gc4127a25dcf3-ab15863337-4k</code> | <code>#1 SMP PREEMPT Wed Jul 15 13:58:53 UTC 2026</code> |
| POCO C85x 5G A16 IN<br>POCO F7 A16 ID/IN/RU/TW<br>POCO M8 5G A16 ID/RU/TW | OPlus-6.6 | <code>6.6.118-android15-8-ge56cf6b09cca-ab15511674-4k</code> | <code>#1 SMP PREEMPT Thu May 28 07:48:46 UTC 2026</code> |
| POCO F8 Ultra A17 EEA/GLO/ID/TW<br>POCO F9 Pro A17 EEA/GLO/ID/RU/TR/TW<br>POCO F9 Ultra A17 EEA/GLO/ID/JP/RU/TR/TW | OPlus-6.12-GEN6 | <code>6.12.69-android16-6-g0a1dc0413ec7-ab16271006-4k</code> | <code>#1 SMP PREEMPT Sat Sep  5 12:19:39 UTC 2026</code> |
