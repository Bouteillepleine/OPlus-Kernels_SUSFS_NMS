#!/usr/bin/env python3
"""Check that the functions stock modules hook by name still exist in a built kernel.

Vendor modules put kprobes on kernel functions by name. LTO and speed profiles can rename
or inline a static function. The hook then fails, and only dmesg says so.

HOOKS (stock_hooks.tsv) lists them per kernel: model, module, function.

usage: hook_check.py MODEL KERNEL_FOLDER [HOOKS]
Exit 0 when all are there, 1 when one is missing or the check cannot run.
"""
import os
import sys

model, kernel = sys.argv[1].removesuffix("-SUSFS"), sys.argv[2]
hooks = sys.argv[3] if len(sys.argv) > 3 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "stock_hooks.tsv")
want = {}
for line in open(hooks, encoding="utf-8"):
    if not line.startswith("#"):
        m, module, name = line.rstrip("\n").split("\t")
        if m == model:
            want.setdefault(name, []).append(module)

with open(f"{kernel}/out/System.map", encoding="utf-8") as f:
    built = {name for _, kind, name in (line.split(maxsplit=2) for line in f.read().splitlines()) if kind in "tTwW"}
# Some kernels also find foo$123 or foo.llvm.123 by the name foo.
with open(f"{kernel}/kernel/kallsyms.c", encoding="utf-8") as f:
    rule = f.read()
for mark, code in (("$", "strrchr(s, '$')"), (".llvm.", 'strstr(s, ".llvm.")')):
    if code in rule:
        built |= {name.split(mark)[0] for name in built if not name.endswith(".cfi_jt")}

if not want or not built:
    print(f"::error::Hook check could not run on {model}: {len(want)} hooks listed, {len(built)} functions built")
    sys.exit(1)
gone = sorted(set(want) - built)
for name in gone:
    now = sorted(b for b in built if b.startswith((name + ".", name + "$")))
    print(f"::error::{', '.join(want[name])} cannot hook {name} on {model}: " + (f"it is {now[0]} now" if now else "it is gone"))
print(f"{'❌' if gone else '✅'} {len(want) - len(gone)}/{len(want)} functions hooked by stock modules are there")
sys.exit(1 if gone else 0)
