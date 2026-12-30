#!/usr/bin/env python3
"""The per-manager build workflows must stay copies of each other. The differences they
are meant to have are recorded in parity/; a change made to one and not the others shows
up as a new difference and fails.

usage: parity.py [--update]    --update records the current differences as intended
"""
import difflib
import os
import sys

BASE = ("ksun", ".github/workflows/build-kernel-release.yml")
OTHERS = [(m, f".github/workflows/build-kernel-{m}.yml") for m in ("ksu", "sukisu", "bakasu", "finasu")]
HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "parity")


def differences(path):
    a, b = (open(p, encoding="utf-8").read().splitlines() for p in (BASE[1], path))
    out = difflib.unified_diff(a, b, lineterm="", n=0)
    # Line numbers move with every edit, so only the changed lines are kept.
    return ["@@" if line.startswith("@@") else line for line in list(out)[2:]]


bad = 0
for name, path in OTHERS:
    want, now = os.path.join(HERE, name + ".diff"), differences(path)
    if "--update" in sys.argv:
        os.makedirs(HERE, exist_ok=True)
        open(want, "w", encoding="utf-8").write("\n".join(now) + "\n")
        continue
    old = open(want, encoding="utf-8").read().splitlines()
    if old != now:
        bad += 1
        print(f"::error::{path} and {BASE[1]} differ in a new way. Make the change in all five, or record it with parity.py --update")
        print("\n".join(difflib.unified_diff(old, now, "intended", "now", lineterm="", n=1)))
print("parity: " + (f"{bad} workflow(s) out of step" if bad else "ok"))
sys.exit(1 if bad else 0)
