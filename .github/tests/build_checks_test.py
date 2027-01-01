#!/usr/bin/env python3
"""Checks that the build checks fail when they should: KMI step, required options, build list, cache, pinned commits, SukiSU servers."""
import contextlib
import glob
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

import yaml

REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../.."))
S = REPO + "/.github/scripts"
MODEL = "OPlus-6.6"
fails = []


def check(ok, what, log=""):
    print(("ok   " if ok else "FAIL ") + what)
    if not ok:
        fails.append(what)
        print(log[-3000:])


def run(cmd, env, **kw):
    r = subprocess.run(cmd, env=dict(os.environ, **env), capture_output=True, text=True, **kw)
    return r.returncode, r.stdout + r.stderr


# The installer gets this kernel's name, whichever AnyKernel3 branch it comes from.
with open(REPO + "/.github/actions/build-kernel/action.yml", encoding="utf-8") as f:
    zip_step = next(s["run"] for s in yaml.safe_load(f)["runs"]["steps"] if s["name"] == "Create Kernel ZIP")
naming = "set -e\n" + "\n".join(line for line in zip_step.split("\n") if re.match(r"(sed|grep) .*anykernel\.sh", line))
for branch, text, want in (("universal", "## OnePlus Universal Kernel with NMS\nkernel.string=OnePlus Universal Kernel\n", 0),
                           ("op16", "kernel.string=OnePlus Kernels Powered By ⚡Ultra⚡\n", 0), ("without a name line", "do.modules=0\n", 1)):
    w = tempfile.mkdtemp()
    with open(w + "/anykernel.sh", "w", encoding="utf-8") as f:
        f.write(text)
    rc, log = run(["bash", "-c", naming], {"OP_MODEL": MODEL}, cwd=w)
    with open(w + "/anykernel.sh", encoding="utf-8") as f:
        named = f"kernel.string={MODEL} Kernel\n" in f.read()
    check(rc == want and named == (not want), f"installer name: {branch} {'is refused' if want else 'gets it'}", log)
    shutil.rmtree(w)

# KMI step, on the real import list of one kernel. An export is [CRC, symbol, exporter, type, namespace].
rows = [line.rstrip("\n").split("\t") for line in open(f"{REPO}/.github/kmi/{MODEL}.tsv", encoding="utf-8") if not line.startswith("#")]
imports = [[c, s, "vmlinux", "EXPORT_SYMBOL_GPL" if k == "gpl" else "EXPORT_SYMBOL", "" if ns == "-" else ns] for c, s, k, ns, _ in rows]
ABI = [(e[0], e[1]) for e in imports] + [("0000abcd", "from_a_gki_module")]


def kmi(case, want, model=MODEL, symvers="vmlinux.symvers", exports=None, abi=ABI, says="", scripts=S):
    w = tempfile.mkdtemp()
    os.makedirs(w + "/android")
    os.makedirs(w + "/out")
    if abi:
        with open(w + "/android/abi_gki_aarch64.stg", "w") as f:
            f.writelines(f'elf_symbol {{\n  id: 0x1\n  name: "{s}"\n  is_defined: true\n  crc: 0x{c}\n}}\n' for c, s in abi)
    if exports is not None:
        with open(f"{w}/out/{symvers}", "w") as f:
            f.writelines("0x" + "\t".join(e) + "\n" for e in exports)
    env = {k: f"{w}/{k}" for k in ("GITHUB_OUTPUT", "GITHUB_ENV", "GITHUB_STEP_SUMMARY")}
    rc, log = run(["bash", scripts + "/kmi_step.sh"], dict(env, COMMON_KERNEL_FOLDER=w, RUNNER_TEMP=w, OP_MODEL=model))
    check((rc == 0) == want and says in log, f"KMI: {case} {'passes' if want else 'fails'}", log)
    shutil.rmtree(w)


def changed(sym, col, value):
    return [e[:col] + [value] + e[col + 1:] if e[1] == sym else e for e in imports]


plain = next(e[1] for e in imports if e[3] == "EXPORT_SYMBOL" and not e[4])
gpl = next(e[1] for e in imports if e[3] != "EXPORT_SYMBOL" and not e[4])
spaced = next(e[1] for e in imports if e[4])
kmi("a good kernel", True, exports=imports, says=f"{len(imports)}/{len(imports)} stock module imports met")
kmi("a missing stock import", False, exports=[e for e in imports if e[1] != plain], says=f"  {plain}: not exported")
kmi("a changed CRC", False, exports=changed(plain, 0, "12345678"), says=f"  {plain}: CRC is 0x12345678")
kmi("an export moved to one of our modules", False, symvers="Module.symvers", abi=ABI[:-1], exports=changed(plain, 2, "drivers/x/y"), says=f"  {plain}: exported by drivers/x/y")
kmi("an export put into a namespace", False, exports=changed(plain, 4, "NEW_NS"), says=f"  {plain}: namespace is NEW_NS, stock has -")
kmi("an export in the wrong namespace", False, exports=changed(spaced, 4, "NEW_NS"), says=f"  {spaced}: namespace is NEW_NS")
kmi("an export made GPL-only", False, exports=changed(plain, 3, "EXPORT_SYMBOL_GPL"), says=f"  {plain}: export type is gpl, stock has any")
kmi("a GPL export opened to all", False, exports=changed(gpl, 3, "EXPORT_SYMBOL"), says=f"  {gpl}: export type is any, stock has gpl")
kmi("an ABI symbol gone from a full build", False, symvers="Module.symvers", exports=imports, says="from_a_gki_module")
kmi("no ABI file", False, exports=imports, abi=None, says="could not run")
kmi("no symvers", False, says="could not run")
kmi("an unreadable symvers", False, exports=[["zz", "x", "vmlinux", "EXPORT_SYMBOL", ""]], says="could not run")
kmi("a kernel without an import list", False, model="OP-Unknown", exports=imports, says="could not run")

# The same with changed lists: a boot module among the known gaps, and a cut off import list.
gaps = open(S + "/kmi_not_loadable.tsv", encoding="utf-8").read()
stock = open(f"{REPO}/.github/kmi/{MODEL}.tsv", encoding="utf-8").read()
for case, want, extra, lines, says in (
        ("a stock module we leave out on purpose", True, "vendor_dlkm", None, "cannot load some_module"),
        ("a boot module that cannot load", False, "vendor_boot", None, "needed to boot"),
        ("a cut off import list", False, None, 2, "could not run")):
    w = tempfile.mkdtemp()
    shutil.copytree(S, w + "/scripts")
    os.makedirs(w + "/kmi")
    open(f"{w}/kmi/{MODEL}.tsv", "w", encoding="utf-8").write("".join(stock.splitlines(True)[:lines and lines + 1]))
    if extra:
        open(w + "/scripts/kmi_not_loadable.tsv", "w", encoding="utf-8").write(
            gaps + f"{MODEL}\tsome_module.ko\t{extra}\ta phone\tsome_symbol\ta reason\n")
    kmi(case, want, exports=imports, says=says, scripts=w + "/scripts")
    shutil.rmtree(w)

# The USB module must ask for the versions of the stock usbnet.ko and usbserial.ko, all of them.
rows = [line.split() for line in open(S + "/usb_stock.tsv", encoding="utf-8") if not line.startswith("#")]
pairs = sorted({(r[0], "usbnet" if r[2].startswith("usbnet_") else "usbserial") for r in rows})
check(len(pairs) == 10, f"stock USB versions: 5 kernels, both drivers, {len(pairs)} of 10")
for model, driver in pairs:
    good = [f"0x{crc} {name}" for m, crc, name in rows if m == model and name.startswith("usbnet_") == (driver == "usbnet")]
    for case, want, lines in (
            ("stock versions", True, good), ("one version differs", False, good[:-1] + ["0x00000001 " + good[-1].split()[1]]),
            ("a symbol stock does not have", False, good + [f"0x00000001 {good[0].split()[1]}_new"]), ("no symbols of the driver", False, ["0x00000001 kfree"])):
        p = subprocess.run([sys.executable, "-I", S + "/usb_versions.py", model, driver], input="\n".join(lines), capture_output=True, text=True)
        check((p.returncode == 0) == want, f"{driver}: {model}, {case} {'passes' if want else 'fails'}", p.stdout + p.stderr)

# Functions that stock modules hook by name.
hooked = {}
for line in open(S + "/stock_hooks.tsv", encoding="utf-8"):
    if not line.startswith("#"):
        m, _, name = line.rstrip("\n").split("\t")
        hooked.setdefault(m, set()).add(name)
models = {os.path.basename(p)[:-4] for p in glob.glob(f"{REPO}/.github/kmi/*.tsv")} - {"OPlus-6.18"}
check(set(hooked) == models and all(len(v) >= 5 for v in hooked.values()), "hooks: every released kernel has its list", str({k: len(v) for k, v in hooked.items()}))
names = sorted(hooked["OPlus-5.15"])
LLVM, CFI = 'strstr(s, ".llvm.")', "strrchr(s, '$')"
for case, want, built, rule in (
        ("stock names", True, names, ""), ("a name is gone", False, names[1:], LLVM),
        ("a renamed function on a kernel that finds it", True, names[1:] + [names[0] + ".llvm.123"], LLVM),
        ("a renamed function on a kernel that does not", False, names[1:] + [names[0] + ".llvm.123"], CFI),
        ("CFI names on 5.10", True, [n + "$123" for n in names], CFI), ("a CFI name without its function", False, names[1:] + [names[0] + "$123.cfi_jt"], CFI),
        ("an empty System.map", False, [], "")):
    with tempfile.TemporaryDirectory() as w:
        os.makedirs(w + "/out")
        os.makedirs(w + "/kernel")
        open(w + "/out/System.map", "w").writelines(f"ffffffc008000000 t {n}\n" for n in built)
        open(w + "/kernel/kallsyms.c", "w").write(rule)
        rc, log = run([sys.executable, "-I", S + "/hook_check.py", "OPlus-5.15-SUSFS", w], {})
    check((rc == 0) == want, f"hooks: {case} {'passes' if want else 'fails'}", log)

# Required options.
sys.path.insert(0, S)
sys.dont_write_bytecode = True
import required_options as ro  # noqa: E402

every = sorted({o for _, opts in ro.FEATURES.values() for o in opts.split()} | set(ro.ALWAYS.split()) | set(ro.STOCK_DATA.split())
               | {o for d in (ro.CONTROLLERS_NEWER, ro.TWEAKS) for opts in d.values() for o in opts.split()})
flags = {k: "true" for k in ro.FEATURES}


def options(case, want, drop="", lsm="selinux,baseband_guard", flags=flags, says="", extra=""):
    with tempfile.NamedTemporaryFile("w", suffix=".config") as f:
        f.writelines(f"# CONFIG_{o} is not set\n" if o == drop else f"CONFIG_{o}=y\n" for o in every)
        f.write(f'CONFIG_LSM="{lsm}"\n{extra}')
        f.flush()
        rc, log = run([sys.executable, S + "/required_options.py", f.name], flags)
    check((rc == 0) == want and says in log, f"options: {case} {'passes' if want else 'fails'}", log)


options("everything on", True)
for o in ("TCP_CONG_BBR3", "NTSYNC", "BBG", "PID_NS", "IP_SET_HASH_MAC", "NET_SCH_CAKE"):
    options(f"{o} dropped", False, drop=o, says=o)
options("BBG missing from the LSM list", False, lsm="selinux", says="baseband_guard")
options("BBG dropped on a kernel without BBG", True, drop="BBG", flags=dict(flags, OP_BBG="false"))
for v in ro.STOCK_DATA_KERNELS:
    options(f"stock f2fs format dropped on {v}", False, drop="F2FS_FS_DEDUP", flags=dict(flags, KERNEL_VER=v), says="stock /data")
options("no stock f2fs format on 6.6", True, drop="F2FS_FS_DEDUP", flags=dict(flags, KERNEL_VER="6.6"))
for o, kernels in (("JOYSTICK_XPAD_FF", "5.10 5.15 6.1 6.6 6.12"), ("LOGIWHEELS_FF", "5.10 5.15 6.1 6.6 6.12"),
                   ("NINTENDO_SWITCH2_USB", "5.10 5.15 6.1 6.6 6.12"),
                   ("NINTENDO_FF", "6.1 6.6 6.12"), ("HID_GOOGLE_STADIA_FF", "6.6 6.12")):
    for v in ("5.10", "5.15", "6.1", "6.6", "6.12"):
        needed = v in kernels.split()
        options(f"{o} dropped on {v}", not needed, drop=o, flags=dict(flags, KERNEL_VER=v), says=o if needed else "")
        options(f"{o} off on {v} without controllers", (v, o) != ("5.10", "JOYSTICK_XPAD_FF"), drop=o, flags=dict(flags, KERNEL_VER=v, OP_CONTROLLERS="false"))

for o, kernels in (("RCU_EXP_KTHREAD", "5.10 5.15 6.1"), ("BLOCKIO_UX_OPT", "5.10 5.15 6.1"), ("PM_USERSPACE_AUTOSLEEP", "6.6 6.12")):
    for v in ("5.10", "5.15", "6.1", "6.6", "6.12", "6.18"):
        needed = v in kernels.split()
        options(f"{o} dropped on {v}", not needed, drop=o, flags=dict(flags, KERNEL_VER=v), says=o if needed else "")
for v in ("5.10", "5.15", "6.1", "6.6", "6.12"):
    options(f"KFENCE static keys on {v}", v.startswith("5."), flags=dict(flags, KERNEL_VER=v), extra="CONFIG_KFENCE_STATIC_KEYS=y\n",
            says="" if v.startswith("5.") else "KFENCE_STATIC_KEYS")

# TLB check: a function that flushes on all cores has to end with the repeating wait.
GOOD, OLD = "__tlbi_sync_s1ish();", "dsb(ish);"


def tlb(case, want, host=GOOD, compat=GOOD, hyp="__tlbi_sync_s1ish_hyp();", n=8):
    with tempfile.TemporaryDirectory() as d:
        for p, text in (
            ("arch/arm64/include/asm/tlbflush.h", "#define __repeat(op) do { \\\n\tdsb(ish); \\\n} while (0)\n"
             "static inline void __tlbi_sync_s1ish(void)\n{\n\tdsb(ish);\n}\n"
             + "".join(f"static inline void flush_{i}(void)\n{{\n\tdsb(ishst);\n\t{host if i == 3 else GOOD}\n}}\n" for i in range(n))),
            ("arch/arm64/kernel/sys_compat.c", f"static long\n__do_op(int a)\n{{\n\tif (a) {{\n\t\t__tlbi(aside1is, 0);\n\t\t{compat}\n\t}}\n\treturn 0;\n}}\n"),
            ("arch/arm64/kvm/hyp/nvhe/tlb.c", "static void enter(void)\n{\n\tdsb(ish);\n}\n\nvoid __flush_ctx(void)\n{\n\t/* dsb(ish); */\n\t__tlbi(ipas2e1is, 0);\n"
             f"\tdsb(ish);\n\t__tlbi(alle1is);\n\n\tif (icache())\n\t\tasm(\"ic ialluis\");\n\n\t{hyp}\n}}\n"),
        ):
            os.makedirs(os.path.dirname(f"{d}/{p}"), exist_ok=True)
            open(f"{d}/{p}", "w").write(text)
        rc, log = run([sys.executable, "-I", S + "/tlb_check.py"], {}, cwd=d)
        check((rc == 0) == want, "TLB check: " + case, log)


tlb("every flush repeats", True)
tlb("a host flush without the repeat", False, host=OLD)
tlb("a compat flush without the repeat", False, compat=OLD)
tlb("a hypervisor flush without the repeat", False, hyp=OLD)
tlb("too few flushes found", False, n=4)

COUNT = {"OP_BBR": 2, "OP_BBR3": 2, "OP_BBG": 1, "OP_NTSYNC": 1, "OP_CONTROLLERS": 7, "OP_NTFS": 2, "OP_TTL": 3, "OP_IP_SET": 21, "OP_DS": 13}
now = {k: len(set(v[1].split())) for k, v in ro.FEATURES.items()}
check(now == COUNT and len(ro.ALWAYS.split()) == 6, f"options: none left the list, {now}")

# The build list, with the kernel versions made up.
import dedupe_matrix as dm  # noqa: E402

models = [json.load(open(f, encoding="utf-8")) for f in sorted(glob.glob(REPO + "/configs/OPlus-*.json"))]


def dedupe(case, entries, version, want):
    dm.fetch_sublevel = lambda *_: version
    with tempfile.TemporaryDirectory() as w:
        json.dump(entries, open(w + "/in", "w"))
        argv, sys.argv = sys.argv, ["dedupe", w + "/in", "-o", w + "/out", "--manifests", REPO + "/manifests"]
        with contextlib.redirect_stderr(io.StringIO()) as log:
            dm.main()
        sys.argv = argv
        kept = [e["model"] for e in json.load(open(w + "/out"))]
    check(kept == want, f"build list: {case}", f"{kept}\n{log.getvalue()}")


every_model = [m["model"] for m in models]
dedupe("kernels of the same version are all built", models, "6.1.157", every_model)
dedupe("a version that cannot be read is still built", models, None, every_model)
dedupe("a second config for the same ZIP is skipped", [models[0], dict(models[0], model=every_model[0] + "-5.10.246")], "5.10.246", [every_model[0] + "-5.10.246"])


def fake(where, **tools):
    os.makedirs(where, exist_ok=True)
    for name, text in tools.items():
        open(f"{where}/{name}", "w").write("#!/bin/bash\n" + text + "\n")
        os.chmod(f"{where}/{name}", 0o755)
    return where + ":" + os.environ["PATH"]


with tempfile.TemporaryDirectory() as w:
    rc, log = run(["bash", S + "/add_bbg.sh"], {"PATH": fake(w + "/bin", git="exit 1", sleep=""), "KERNEL_PLATFORM_FOLDER": w})
    check(rc != 0 and "could not fetch Baseband-guard" in log, "pin: Baseband-guard that cannot be fetched stops the build", log)

with tempfile.TemporaryDirectory() as w:
    rows = "".join(f"{i}\\tcache-K-{n}.tzst\\t2026-12-0{i}T00:00:00Z\\n" for i, n in enumerate(("old", "mid", "new"), 1))
    gh = f"case \"$*\" in *assets*) printf '{rows}';; *) echo 9;; esac"
    rc, log = run(["bash", S + "/prune_cache.sh"], {"PATH": fake(w + "/bin", gh=gh), "GITHUB_REPOSITORY": "o/r", "BUCKET": "b", "PREFIX": "K-",
                                                    "CURRENT": "K-new", "KEEP": "2", "DRY_RUN": "1"})
    check(rc == 0 and re.findall("would delete (.*)", log) == ["K-old"], "cache: the oldest key is the one deleted", log)

# A source has to be the git tree of its pinned commit, whoever packed the archive.
with tempfile.TemporaryDirectory() as w:
    subprocess.run(f"""cd {w}; mkdir -p .github/scripts src/a.d src/a; cp {S}/source_trees.py .github/scripts
cd src; git init -q; echo 1 > a.d/x; echo 2 > a/y; echo 3 > a-b; echo 4 > run.sh; chmod +x run.sh; ln -s a/y link; git add .
git -c user.name=t -c user.email=t@t commit -qm a""", shell=True, check=True)

    def tree(at):
        return subprocess.check_output(["git", "-C", w + "/src", "rev-parse", at], text=True).strip()

    rev = tree("HEAD")
    json.dump({f"p@{rev}": tree("HEAD^{tree}"), f"p@{rev}/a": tree("HEAD:a")}, open(w + "/.github/source-trees.json", "w"))
    for case, key, change, want in (("the pinned one", rev, ":", True), ("one folder of it", rev + "/a", ":", True),
                                    ("a changed file", rev, "echo 9 > a/y", False), ("a file more", rev, "echo 9 > z", False),
                                    ("another mode", rev, "chmod -x run.sh", False), ("another link", rev, "ln -sf z link", False),
                                    ("a changed file in the folder", rev + "/a", "echo 9 > a/y", False), ("a pin without a record", "d" * 40, ":", False)):
        subprocess.run(f"cd {w}; rm -rf top; git -C src checkout-index -a --prefix={w}/top/; cd top; {change}; cd ..; tar -czf t.gz top; split -n 2 t.gz t.gz.part", shell=True, check=True)
        rc, log = run([sys.executable, "-I", w + "/.github/scripts/source_trees.py", "p@" + key, "1", w + "/t.gz.partaa", w + "/t.gz.partab"], {})
        check((rc == 0) == want, f"source: {case} {'passes' if want else 'is refused'}", log)

# A split toolchain counts as complete by its first part, so that one goes up last.
mirror = yaml.safe_load(open(REPO + "/.github/workflows/mirror-toolchains.yml", encoding="utf-8"))["jobs"]
for case, job, there, want in (("copied", "mirror-to-release", ("x.tar.gz.partaa", "x.tar.gz.partab"), ["x.tar.gz.partab", "x.tar.gz.partaa"]),
                               ("half there, taken from the source", "mirror-to-release", ("x.tar.gz.partab",), ["x.tar.gz.partac", "x.tar.gz.partab", "x.tar.gz.partaa"]),
                               ("cut out", "slim-toolchain", (), None)):
    with tempfile.TemporaryDirectory() as w:
        os.makedirs(w + "/src/top/keep")
        open(w + "/src/top/keep/f", "wb").write(os.urandom(3000))
        subprocess.run(["tar", "-C", w + "/src", "-czf", w + "/full.tgz", "top"], check=True)
        env = {"PATH": fake(w + "/bin", aria2c="for a; do [ \"$p\" != -o ] || printf 12345 > \"$a\"; p=$a; done",
                            gh=f"""case "$2" in
  view) case "$*" in *KsuNext*) printf '%s\\n' {" ".join(there)};; *) echo other;; esac;;
  upload) echo "$4" >> {w}/log;;
  download) for a; do case "$p" in --dir) cp {w}/full.tgz "$a/";; --pattern) [ "$TARGET_REPO" = "" ] || : > "$a";; esac; p=$a; done;;
esac"""), "GITHUB_REPOSITORY": "o/r", "SLIM": "s.tar.gz", "FULL": "full.tar.gz", "KEEP": "keep"}
        code = mirror[job]["steps"][0]["run"].replace("2000000000", "4").replace("1500M", "2" if job != "slim-toolchain" else "1K")
        for k, v in (("github.repository", "o/r"), ("matrix.cache_file", "x.tar.gz"), ("matrix.url", "u"), ("matrix.rev", "a" * 40), ("matrix.type_label", "clang")):
            code = code.replace("${{ " + k + " }}", v)
        rc, log = run(["bash", "-c", code], env, cwd=w)
        ups = open(w + "/log").read().split() if os.path.exists(w + "/log") else []
        check(rc == 0 and len(ups) > 1 and ups == sorted(ups, reverse=True) and ups[-1].endswith(".partaa") and want in (None, ups), f"mirror: {case}, the first part goes up last", f"{log}\n{ups}")

# The save job takes only the caches of its own kernel and manager.
with tempfile.TemporaryDirectory() as w:
    env = {"PATH": fake(w + "/bin", gh=f'echo "$*" >> {w}/log; case "$*" in *isDraft*) echo false;; *"json assets"*) cat {w}/there;; *"release upload"*$BREAK*) exit 1;; esac', sleep=""), "GITHUB_REPOSITORY": "o/r",
           "MAX": "3000", "BREAK": "nothing", "GITHUB_WORKSPACE": w, "GITHUB_ENV": w + "/env", "KSU_TYPE": "KSUN", "MODEL": "OPlus-6.1", "OS_VERSION": "A16", "KERNEL": "android14-6.1"}

    def save(case, key, sent, says="", size=2000, there=(), gone=(), ok=None):
        shutil.rmtree(w + "/cache-out", ignore_errors=True)
        shutil.rmtree(w + "/c", ignore_errors=True)
        open(w + "/log", "w").close()
        open(w + "/there", "w").write("".join(n + "\n" for n in there))
        os.makedirs(w + "/c")
        open(w + "/c/f", "wb").write(os.urandom(size))
        run(["bash", S + "/pack_cache.sh", "c", key, "3"], env, cwd=w)
        rc, log = run(["bash", S + "/save_caches.sh"], env, cwd=w)
        did = [line.split() for line in open(w + "/log")]
        ups = sorted({c[3].split("/")[-1] for c in did if c[:2] == ["release", "upload"]})
        dels = [c[3] for c in did if c[:2] == ["release", "delete-asset"]]
        pruned = any(c[0] == "api" for c in did)
        check((rc == 0) == (bool(sent) if ok is None else ok) and ups == sent and says in log and dels == list(gone) and pruned == (not says), f"save: {case}", f"{log}\n{ups}\n{dels}")

    mine = "KSUN-v4-OPlus-6.1-A16-android14-6.1.157-0a1b2c3d-4f5c349b"
    save("its own ccache is saved", mine, [f"cache-{mine}.tzst"])
    save("a big one is saved in parts", mine, [f"cache-{mine}.tzst.part{p}" for p in ("aa", "ab")], size=4000)
    old, half = [f"cache-{mine}.tzst"], [f"cache-{mine}.tzst.part{p}" for p in ("aa", "ab")]
    save("the same cache in one piece goes first", mine, half, size=4000, there=old + ["cache-other.tzst"], gone=old)
    env["BREAK"] = "partab"
    save("a half saved one is removed again", mine, half, "was not uploaded", size=4000, there=half[:1], gone=half[:1] * 2)
    env["BREAK"] = "nothing"
    env["LIMIT"] = "0"
    save("the stored one stays when the time is up", mine, [], "no time left", there=old, ok=True)
    del env["LIMIT"]
    save("its own ThinLTO cache is saved", "lto-v1-KSUN-OPlus-6.1-A16-android14-6.1.157", ["cache-lto-v1-KSUN-OPlus-6.1-A16-android14-6.1.157.tzst"])
    for case, key in (("another manager's", mine.replace("KSUN", "KSU")), ("another kernel's", mine.replace("6.1-A16", "6.1-MTK-A16")), ("a compiler's", "clang-r416183c")):
        save(case + " name is refused", key, [], "refused")

    # The handover step reads this flag: hashFiles() there timed out and failed a good build.
    step = next(x for x in yaml.safe_load(open(REPO + "/.github/actions/build-kernel/action.yml", encoding="utf-8"))["runs"]["steps"]
                if x.get("name") == "Hand the caches to the save job")
    check("env.CACHE_PACKED == 'true'" in step["if"], "handover: the step reads the flag", step["if"])
    os.makedirs(w + "/empty")
    os.makedirs(w + "/full/bin")
    open(w + "/full/bin/zstd", "w").write("#!/bin/sh\nexit 1\n")
    os.chmod(w + "/full/bin/zstd", 0o755)
    for case, folder, path, want in (("a packed cache", "c", "", "CACHE_PACKED=true\n"), ("an empty cache", "empty", "", ""),
                                     ("a failed pack", "c", w + "/full/bin:", "")):
        open(w + "/env", "w").close()
        rc, log = run(["bash", S + "/pack_cache.sh", folder, mine, "3"], {**env, "PATH": path + env["PATH"]}, cwd=w)
        check(rc == 0 and open(w + "/env").read() == want, f"handover: {case} {'sets' if want else 'leaves'} the flag", log)

# Cache restore, with gh, curl and aria2c faked.
body = yaml.safe_load(open(REPO + "/.github/actions/cache/restore/action.yml", encoding="utf-8"))["runs"]["steps"][0]["run"]
top = tempfile.mkdtemp()
os.makedirs(top + "/src")
for i in range(4):
    open(f"{top}/src/f{i}", "wb").write(os.urandom(200000))
subprocess.run(f"tar -I zstd -cf {top}/good.tzst -C {top}/src . && split -n 2 -a 2 {top}/good.tzst {top}/good.tzst.part"
               f" && head -c 500000 {top}/good.tzst > {top}/short.tzst", shell=True, check=True)
blob = bytearray(open(top + "/good.tzst", "rb").read())
blob[400000] ^= 0xFF
open(top + "/flipped.tzst", "wb").write(blob)


def cache(case, source, used, parts=("",)):
    w = f"{top}/{case.replace(' ', '-')}"
    os.makedirs(w + "/bin")
    os.makedirs(w + "/ws")
    script = body
    for k, v in (("debug", "false"), ("cache_bucket", "b"), ("cache_key", "k"), ("restore_keys", ""), ("cache_path", w + "/out")):
        script = script.replace("${{ inputs.%s }}" % k, v)
    assets = "\\n".join(f"cache-k.tzst{p}\\t{i}\\tT" for i, p in enumerate(parts, 1))
    fetch = f'cp "{top}/{source}${{o#cache-k.tzst}}" "$o"' if source else "exit 1"
    for name, text in (("gh", f"case \"$*\" in *assets*) printf '{assets}\\n';; *) echo 9;; esac"), ("curl", "echo http://x"), ("sleep", "exit 0"),
                       ("aria2c", f'while [ $# -gt 0 ]; do [ "$1" = -o ] && o=$2; shift; done; {fetch}')):
        open(f"{w}/bin/{name}", "w").write("#!/bin/bash\n" + text + "\n")
        os.chmod(f"{w}/bin/{name}", 0o755)
    rc, log = run(["bash", "--noprofile", "--norc", "-eo", "pipefail", "-c", script],
                  {"PATH": w + "/bin:" + os.environ["PATH"], "GITHUB_WORKSPACE": w + "/ws", "GITHUB_OUTPUT": w + "/o", "TARGET_REPO": "o/r", "GH_TOKEN": "x"})
    hit = os.path.exists(w + "/o") and "matched-key=k" in open(w + "/o").read()
    files = len(os.listdir(w + "/out")) if os.path.isdir(w + "/out") else 0
    check(rc == 0 and hit == used and files == (4 if used else 0) and not os.listdir(w + "/ws"),
          f"cache: {case} {'is restored' if used else 'builds cold'}", log)


cache("a good cache", "good.tzst", True)
cache("a good split cache", "good.tzst", True, (".partaa", ".partab"))
cache("a cut off cache", "short.tzst", False)
cache("a damaged cache", "flipped.tzst", False)
cache("a failed download", "", False)
shutil.rmtree(top)

# A pinned KernelSU Next, KernelSU, BakaSU or FinaSU commit that is gone upstream stops the build.
steps = {s.get("name"): s for s in yaml.safe_load(open(REPO + "/.github/actions/build-kernel/action.yml", encoding="utf-8"))["runs"]["steps"]}
top = tempfile.mkdtemp()
# Like upstream: a pinned commit, a later dev branch tip whose setup.sh must not run for the pin, and a setup.sh that ignores a failed checkout.
subprocess.run(f"""cd {top}; git init -q -b main up; cd up; mkdir kernel
printf '%s\\n' 'cd "$(dirname "$0")/.."; git checkout -q "${{1:-HEAD}}" || true' > kernel/setup.sh; git add .
git -c user.name=t -c user.email=t@t commit -qm pinned; git tag pinned; git checkout -qb dev; echo 'echo TIP SETUP RAN' >> kernel/setup.sh
git -c user.name=t -c user.email=t@t commit -qam tip; git checkout -q main""", shell=True, check=True)
pinned = subprocess.check_output(["git", "-C", top + "/up", "rev-parse", "pinned"], text=True).strip()
for name, repos in (("KernelSU Next", ("KernelSU-Next/KernelSU-Next",)), ("KernelSU", ("tiann/KernelSU",)), ("BakaSU", ("Baka-SU/BakaSU", "ReSukiSU/ReSukiSU")),
                    ("FinaSU", ("LyraVoid/FinaSU",))):
    code = re.search(r"^for try in 1 2 3; do\n.*?^done\n", steps["Add " + name]["run"], re.M | re.S)[0]
    for case, ref, up, want in (("there", pinned, repos, True), ("gone", "d" * 40, repos, False), ("branch", "dev", repos, True),
                                ("from the last repo", pinned, repos[-1:], True), ("with every repo down", pinned, (), False)):
        w = tempfile.mkdtemp(dir=top)
        open(top + "/conf", "w").write("".join(f'[url "file://{top}/{"up" if r in up else "down"}"]\n\tinsteadOf = https://github.com/{r}\n' for r in repos))
        rc, log = run(["bash", "-c", "set -euo pipefail\nsleep() { :; }\n" + code],
                      {"GIT_CONFIG_GLOBAL": top + "/conf", "KSU_INPUT": ref, "COMMON_KERNEL_FOLDER": w + "/common"}, cwd=w)
        check((rc == 0) == want and ("TIP SETUP RAN" in log) == (case == "branch"), f"pin: {name}, commit {case}", log)
shutil.rmtree(top)

# SukiSU: each server is used when the ones before it are down; a branch name resolves on the Gitea first.
CB, GT, GH = ("https://codeberg.org/shirkneko/SukiSU", "https://git.nya.shirkneko.top:20003/shirkneko/SukiSU", "https://github.com/SukiSU-Nova/SukiSU-Nova")
fetch = steps["Add SukiSU"]["run"]
fetch = "\n".join(re.findall(r"^SUKISU_(?:CODEBERG|GITEA|GITHUB)=.*$", fetch, re.M)) + "\n" + re.search(
    r"^for attempt in 1 2 3; do\n.*?^done\n\nif .*?^fi\n", fetch, re.M | re.S)[0]
flow = open(REPO + "/.github/workflows/build-kernel-sukisu.yml", encoding="utf-8").read()
lookup = re.search(r"^ +KSU_REPO_URLS=.*?^( +)if \[ -z \"\$resolved_sha\" \]; then\n.*?^\1fi\n", flow, re.M | re.S)[0] + 'echo "→ $resolved_sha"\n'
top = tempfile.mkdtemp()
subprocess.run(f"""cd {top}; git init -q -b main gitea; cd gitea; mkdir kernel; : > kernel/setup.sh; git add .
git config uploadpack.allowAnySHA1InWant true; git config uploadpack.allowFilter true
git -c user.name=t -c user.email=t@t commit -q -m a; cp -r . ../codeberg
git -C ../codeberg -c user.name=t -c user.email=t@t commit -q --allow-empty -m mirror""", shell=True, check=True)
tip = {h: subprocess.check_output(["git", "-C", f"{top}/{h}", "rev-parse", "main"], text=True).strip() for h in ("gitea", "codeberg")}


def sukisu(what, code, up, want):
    conf = f"{top}/conf"
    open(conf, "w").write("".join(f'[url "file://{top}/{d if d in up else "down"}"]\n\tinsteadOf = {u}\n'
                                  for d, u in (("codeberg", CB), ("gitea", GT), ("github", GH))))
    w = tempfile.mkdtemp(dir=top)
    rc, log = run(["bash", "-c", "set -euo pipefail\nsleep() { :; }\n" + code], {
        "GIT_CONFIG_GLOBAL": conf, "KERNEL_PLATFORM_FOLDER": w, "KSU_INPUT": tip["gitea"],
        "ksu_type": "SUKISU", "ksu_ref": "main", "GITHUB_OUTPUT": w + "/o"}, cwd=w)
    check(rc != 0 if want is None else rc == 0 and want in log, "sukisu: " + what, log)


sukisu("the pinned commit comes from Codeberg", fetch, ("codeberg", "gitea"), "fetched from " + CB)
sukisu("Codeberg down, the Gitea is used", fetch, ("gitea",), "fetched from " + GT)
sukisu("every server down stops the build", fetch, (), None)
sukisu("a branch resolves on the Gitea", lookup, ("codeberg", "gitea"), "→ " + tip["gitea"])
sukisu("Gitea down, a branch resolves on Codeberg", lookup, ("codeberg",), "→ " + tip["codeberg"])
sukisu("every server down, a branch does not resolve", lookup, (), None)
shutil.rmtree(top)

print(f"{len(fails)} failed")
sys.exit(1 if fails else 0)
