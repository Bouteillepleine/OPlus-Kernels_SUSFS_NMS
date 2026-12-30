#!/usr/bin/env python3
"""Puts the kernel of each AnyKernel3 ZIP into the stock boot.img, for fastboot.

usage: op16_boot.py <stock boot.img> <AK3_<model>_<manager>_<version>.zip>...
Writes boot_<model>_<manager>_<version>.img next to each ZIP: the same bytes that
Kernel Flasher leaves in the boot partition.
"""
import os
import re
import struct
import sys
import zipfile

PAGE, FOOTER = 4096, 64
UNAME = re.compile(rb"Linux version (\S+) ")


def pad(n):
    return (n + PAGE - 1) // PAGE * PAGE


stock = open(sys.argv[1], "rb").read()
head = stock[:PAGE]
if head[:8] != b"ANDROID!" or struct.unpack("<I", head[40:44])[0] != 4 or stock[-FOOTER:][:4] != b"AVBf":
    sys.exit("::error::the stock boot.img is not a version 4 image with an AVB footer")
size, ramdisk = struct.unpack("<II", head[8:16])
if ramdisk:
    sys.exit("::error::the stock boot.img has a ramdisk, which this script would drop")
want = UNAME.search(stock[PAGE:PAGE + size])[1]
_, at, length = struct.unpack(">QQQ", stock[-FOOTER:][12:36])
vbmeta = stock[at:at + length]

for path in sys.argv[2:]:
    name = os.path.basename(path)
    with zipfile.ZipFile(path) as z:
        kernel = z.read("Image")
    if kernel[56:60] != b"ARMd":
        sys.exit(f"::error::{name}: Image is not a plain arm64 kernel")
    have = UNAME.search(kernel)
    if not have or have[1] != want:
        sys.exit(f"::error::{name}: its kernel does not have the stock name {want.decode()}")
    body = PAGE + pad(len(kernel))
    if pad(body + length) + PAGE > len(stock):
        sys.exit(f"::error::{name}: the kernel does not fit the boot partition")
    img = head[:8] + struct.pack("<I", len(kernel)) + head[12:] + kernel
    img = img.ljust(body, b"\0") + vbmeta
    footer = bytearray(stock[-FOOTER:])
    footer[12:36] = struct.pack(">QQQ", body, body, length)
    img = img.ljust(len(stock) - FOOTER, b"\0") + footer
    out = os.path.join(os.path.dirname(path), "boot_" + name.removeprefix("AK3_").removesuffix(".zip") + ".img")
    with open(out, "wb") as f:
        f.write(img)
    print(f"{os.path.basename(out)}: kernel of {len(kernel)} bytes, {want.decode()}")
