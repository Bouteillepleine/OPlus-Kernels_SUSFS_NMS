#!/usr/bin/env python3
"""Erratum 4118414: a function that flushes the TLB on all cores has to end with __tlbi_sync_s1ish*().

A plain dsb(ish) there drops the workaround without any build error. Run in the kernel folder.
"""
import pathlib
import re
import sys

STAGE1 = re.compile(r"__tlbi\w*\(\s*(vmalle1is|vmalls12e1is|aside1is|r?va\w*e[12]is|alle[12]is)\b")
SYNC = re.compile(r"\b(dsb\(ish\)|__tlbi_sync_s1ish(?:_hyp)?\(\))\s*;")
HOST = "arch/arm64/include/asm/tlbflush.h"

def functions(text):
    text = re.sub(r"/\*.*?\*/", lambda m: "\n" * m[0].count("\n"), text, flags=re.S)
    text = re.sub(r"^[ \t]*#[ \t]*define(?:.*\\\n)*.*$", lambda m: "\n" * m[0].count("\n"), text, flags=re.M)
    for m in re.finditer(r"^(\w[^;{}#]*?\b(\w+)\([^;{}]*\))\s*\n\{\n(.*?)^\}", text, re.S | re.M):
        yield m[2], text.count("\n", 0, m.start(3)) + 1, m[3]

def check(root):
    root, bad, seen = pathlib.Path(root), [], 0
    files = [root / HOST, root / "arch/arm64/kernel/sys_compat.c", *sorted((root / "arch/arm64/kvm/hyp").rglob("*.[ch]"))]
    for f in files:
        name = str(f.relative_to(root))
        for fn, line, body in functions(f.read_text(errors="replace")):
            syncs = list(SYNC.finditer(body))
            if not syncs or fn.startswith("__tlbi_sync_s1ish") or not (name == HOST or STAGE1.search(body)):
                continue
            seen += 1
            if syncs[-1][1] == "dsb(ish)":
                bad.append(f"{name}:{line + body.count(chr(10), 0, syncs[-1].start())} {fn}")
    return seen, bad

if __name__ == "__main__":
    seen, bad = check(sys.argv[1] if len(sys.argv) > 1 else ".")
    for b in bad:
        print(f"::error::TLB flush without the repeat: {b}")
    if seen < 9:
        print(f"::error::TLB check: only {seen} flush functions found, the source looks different")
    else:
        print(f"TLB flush: {seen} functions checked, {len(bad)} without the repeat")
    sys.exit(bool(bad) or seen < 9)
