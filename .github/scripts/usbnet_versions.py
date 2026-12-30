#!/usr/bin/env python3
"""A module that uses the stock usbnet.ko only loads when it asks for the versions that .ko exports.

usage: modprobe --dump-modversions MODULE.ko | usbnet_versions.py MODEL
usbnet_stock.tsv lists them per kernel. Exit 0 when all are the same, 1 when one differs,
is not listed, or the module asks for none.
"""
import os
import sys

model = sys.argv[1]
stock = {}
with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "usbnet_stock.tsv"), encoding="utf-8") as f:
    for line in f:
        if not line.startswith("#"):
            kernel, crc, name = line.split()
            if kernel == model:
                stock[name] = int(crc, 16)

bad = seen = 0
for line in sys.stdin:
    crc, name = line.split()
    if not name.startswith("usbnet_"):
        continue
    seen += 1
    if name not in stock:
        bad += 1
        print(f"::error::{name} is not in usbnet_stock.tsv for {model}")
    elif stock[name] != int(crc, 16):
        bad += 1
        print(f"::error::{name} has version {crc}, the stock usbnet.ko of {model} has 0x{stock[name]:08x}")
if not seen:
    print("::error::no usbnet versions in the module")
print(f"usbnet: {seen} symbols, {bad} not as in the stock module")
sys.exit(1 if bad or not seen else 0)
