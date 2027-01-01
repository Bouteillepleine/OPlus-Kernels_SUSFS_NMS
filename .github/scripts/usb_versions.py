#!/usr/bin/env python3
"""A module that uses a stock driver only loads when it asks for the versions that driver exports.

usage: modprobe --dump-modversions MODULE.ko | usb_versions.py MODEL usbnet|usbserial
usb_stock.tsv lists them per kernel. Exit 0 when all are the same, 1 when one differs,
is not listed, or the module asks for none.
"""
import os
import sys

model, driver = sys.argv[1:]
prefix = {"usbnet": ("usbnet_",), "usbserial": ("usb_serial_", "__usb_serial_")}[driver]
stock = {}
with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "usb_stock.tsv"), encoding="utf-8") as f:
    for line in f:
        if not line.startswith("#"):
            kernel, crc, name = line.split()
            if kernel == model:
                stock[name] = int(crc, 16)

bad = seen = 0
for line in sys.stdin:
    crc, name = line.split()
    if not name.startswith(prefix):
        continue
    seen += 1
    if name not in stock:
        bad += 1
        print(f"::error::{name} is not in usb_stock.tsv for {model}")
    elif stock[name] != int(crc, 16):
        bad += 1
        print(f"::error::{name} has version {crc}, the stock {driver}.ko of {model} has 0x{stock[name]:08x}")
if not seen:
    print(f"::error::no {driver} versions in the module")
print(f"{driver}: {seen} symbols, {bad} not as in the stock module")
sys.exit(1 if bad or not seen else 0)
