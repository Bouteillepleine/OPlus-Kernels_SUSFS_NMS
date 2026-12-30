#!/usr/bin/env python3
"""Compare a built kernel's exported symbol CRCs against the tree's GKI ABI.

A vendor module built against the stock kernel carries the CRC of every symbol
it imports; a missing symbol or a changed CRC stops it from loading.

ABI sources: STG text (6.1+: gki/aarch64/abi.stg, android/abi_gki_aarch64.stg)
and libabigail XML (5.10/5.15: android/abi_gki_aarch64.xml).
Built side: Module.symvers or vmlinux.symvers. vmlinux.symvers lacks every symbol a
GKI loadable module exports (bluetooth, can, zsmalloc...), so with it the ABI symbols
that are missing are only listed; CRCs of what vmlinux exports are still judged.

IMPORTS (.github/kmi/<model>.tsv) is every kernel symbol the stock modules of the
surveyed firmware import, with the CRC, export type and namespace of the stock export.
All of them must be there, the same, and exported by vmlinux: our own .ko files are not
in the ZIP. The one exception is kmi_not_loadable.tsv: the stock modules our kernel cannot
load, the symbols that stop them, and why that is accepted. The summary names them. One
that vendor_boot loads still fails the check: without it the phone does not boot.

usage: kmi_check.py ABI SYMVERS IMPORTS REPORT
Prints one summary line on stdout; the symbol lists go to REPORT.
Exit 0 when clean, 3 when a symbol is missing or a CRC changed (kmi_benign.tsv
entries excepted), a stock import is not met or a boot module cannot load, 2 when an input cannot be read or parsed.
"""
import fnmatch
import os
import re
import sys

STG_BLOCK = re.compile(r"^elf_symbol \{\n(.*?)^\}", re.M | re.S)
STG_FIELD = re.compile(r"^\s+(\w+): (.+)$", re.M)
XML_SYMBOL = re.compile(r"<elf-symbol\s([^>]*?)/?>")
XML_ATTR = re.compile(r"(\w[\w-]*)='([^']*)'")


def parse_abi(path):
    text = open(path, encoding="utf-8", errors="replace").read()
    abi = {}
    if path.endswith(".xml"):
        for m in XML_SYMBOL.finditer(text):
            a = dict(XML_ATTR.findall(m.group(1)))
            if a.get("is-defined") == "yes" and a.get("crc", "").startswith("0x") and a.get("name"):
                abi[a["name"]] = int(a["crc"], 16)
    else:
        for m in STG_BLOCK.finditer(text):
            f = dict(STG_FIELD.findall(m.group(1)))
            name = f.get("name", "").strip().strip('"')
            crc = f.get("crc", "").strip()
            if f.get("is_defined", "").strip() == "true" and name and crc.startswith("0x"):
                abi[name] = int(crc, 16)
    return abi


def parse_symvers(path):
    """symbol -> (CRC, exporter, export type, namespace)"""
    built = {}
    for line in open(path, encoding="utf-8", errors="replace"):
        parts = line.rstrip("\n").split("\t")
        if len(parts) >= 4 and parts[0].startswith("0x"):
            kind = "gpl" if parts[3] == "EXPORT_SYMBOL_GPL" else "any"
            built[parts[1]] = (int(parts[0], 16), parts[2], kind, "".join(parts[4:5]) or "-")
    return built


def parse_imports(path):
    need = []
    lines = open(path, encoding="utf-8").read().splitlines()
    for line in lines:
        if line.startswith("#") or not line.strip():
            continue
        crc, sym, kind, ns, mod = line.split("\t")
        need.append((sym, int(crc, 16), kind, ns, mod))
    count = re.match(r"# (\d+) symbols", lines[0]) if lines else None
    if not count or int(count[1]) != len(need):
        raise ValueError(f"{path} has {len(need)} symbols, its first line says {count[1] if count else 'nothing'}")
    return need


def parse_not_loadable(path, model):
    """(module, partition that loads it, firmware, symbols, reason) of every known gap of this model"""
    out = []
    for line in open(path, encoding="utf-8"):
        if line.startswith("#") or not line.strip():
            continue
        name, mod, part, fw, syms, why = line.rstrip("\n").split("\t")
        if part not in ("vendor_boot", "vendor_dlkm", "system_dlkm") or not syms or not why:
            raise ValueError(f"{path}: bad line for {name} {mod}")
        if name == model:
            out.append((mod, part, fw, syms.split(), why))
    return out


def import_problem(have, crc, kind, ns):
    """Why a stock module cannot use this export, or None."""
    if have is None:
        return "not exported"
    if have[1] != "vmlinux":
        return f"exported by {have[1]}, which is not in the ZIP, not by vmlinux"
    if have[0] != crc:
        return f"CRC is 0x{have[0]:08x}, stock has 0x{crc:08x}"
    if have[3] != ns:
        return f"namespace is {have[3]}, stock has {ns}"
    if have[2] != kind:
        return f"export type is {have[2]}, stock has {kind}"
    return None


def load_benign(model):
    """Symbols whose CRC change or absence is known not to matter for this model (kmi_benign.tsv)."""
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "kmi_benign.tsv")
    out = {}
    if not model or not os.path.exists(path):
        return out
    for line in open(path, encoding="utf-8"):
        if line.startswith("#") or not line.strip():
            continue
        sym, globs, why = (line.rstrip("\n").split("\t") + ["", ""])[:3]
        if any(fnmatch.fnmatchcase(model, g.strip()) for g in globs.split(",")):
            out[sym] = why
    return out


def main():
    if len(sys.argv) != 5:
        print("usage: kmi_check.py ABI SYMVERS IMPORTS REPORT", file=sys.stderr)
        return 2
    try:
        abi = parse_abi(sys.argv[1])
        built = parse_symvers(sys.argv[2])
        need = parse_imports(sys.argv[3])
        model = os.path.basename(sys.argv[3])[:-len(".tsv")]
        gaps = parse_not_loadable(os.path.join(os.path.dirname(os.path.abspath(__file__)), "kmi_not_loadable.tsv"), model)
    except (OSError, ValueError) as e:
        print(f"kmi_check: {e}", file=sys.stderr)
        return 2
    if not abi or not built or not need:
        print(f"kmi_check: nothing parsed (abi={len(abi)} built={len(built)} imports={len(need)})", file=sys.stderr)
        return 2

    vmlinux_only = sys.argv[2].endswith("vmlinux.symvers")
    benign_ok = load_benign(os.environ.get("OP_MODEL", ""))
    absent = sorted(n for n in abi if n not in built)
    allmissing = [] if vmlinux_only else absent
    missing = [n for n in allmissing if n not in benign_ok]
    benign_missing = [n for n in allmissing if n in benign_ok]
    allchanged = sorted((n, abi[n], built[n][0]) for n in abi if n in built and built[n][0] != abi[n])
    changed = [c for c in allchanged if c[0] not in benign_ok]
    benign = [c for c in allchanged if c[0] in benign_ok]
    unmet = [(n, m, import_problem(built.get(n), c, k, ns)) for n, c, k, ns, m in need]
    unmet = [u for u in unmet if u[2]]
    boot = [g for g in gaps if g[1] == "vendor_boot"]

    lines = [f"ABI: {sys.argv[1]}", f"built: {sys.argv[2]}",
             f"{len(abi)} ABI symbols, {len(built)} exported, "
             + ("missing not judged (vmlinux.symvers), " if vmlinux_only else f"{len(missing)} missing, ")
             + f"{len(changed)} CRC changed",
             f"{len(need)} symbols imported by stock modules, {len(unmet)} not met"]
    if boot:
        lines += ["", "stock modules needed to boot that cannot load:"] + [f"  {m} ({fw}): {' '.join(syms)}" for m, _, fw, syms, _ in boot]
    if unmet:
        lines += ["", "stock module imports not met:"] + [f"  {n}: {why} (imported by {m})" for n, m, why in unmet]
    if gaps:
        lines += ["", "stock modules this kernel cannot load (kmi_not_loadable.tsv):"]
        for m, part, fw, syms, why in gaps:
            back = [n for n in syms if n in built]
            lines.append(f"  {m} from {part}, on {fw}: {why}. Missing: {' '.join(n for n in syms if n not in built) or 'nothing'}"
                         + (f". Exported again: {' '.join(back)}" if back else ""))
    if missing:
        lines += ["", "missing:"] + [f"  {n}" for n in missing]
    if benign_missing:
        lines += ["", "Not exported by stock either (kmi_benign.tsv):"] + [f"  {n}  # {benign_ok[n]}" for n in benign_missing]
    if benign:
        lines += ["", "CRC changed but not used by any stock module (kmi_benign.tsv):"] + [f"  {n}: 0x{a:08x} != 0x{b:08x}  # {benign_ok[n]}" for n, a, b in benign]
    if changed:
        lines += ["", "CRC changed (abi != built):"] + [f"  {n}: 0x{a:08x} != 0x{b:08x}" for n, a, b in changed]
    if vmlinux_only and absent:
        lines += ["", "ABI symbols vmlinux does not export (normally from GKI modules, not judged):"] + [f"  {n}" for n in absent]
    with open(sys.argv[4], "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")

    checked = sum(1 for n in abi if n in built)
    note = f" · {len(benign)} not used ({', '.join(n for n, _, _ in benign)})" if benign else ""
    if benign_missing:
        note += f" · {len(benign_missing)} absent on stock too"
    stock = f"{len(need) - len(unmet)}/{len(need)} stock module imports met"
    if gaps:
        stock += f" · cannot load {', '.join(m[:-3] for m, *_ in gaps)}"
    if vmlinux_only:
        print(f"{stock} · {checked}/{len(abi)} ABI symbols in vmlinux · {len(changed)} CRC changed{note} (Image-only: module exports not built)")
    else:
        print(f"{stock} · {len(abi)} ABI symbols · {len(missing)} missing · {len(changed)} CRC changed{note}")
    return 3 if missing or changed or unmet or boot else 0


if __name__ == "__main__":
    sys.exit(main())
