#!/usr/bin/env python3
"""Puts one realistic mistake at a time into a copy of the repo. The other checks have to
notice each of them. usage: mistakes_test.py [NAME...]"""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor

REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../.."))
# Fast ones first: a mistake is done with at the first check that fails.
CHECKS = ("tests/safety_test.py", "scripts/validate_configs.py", "tests/parity.py", "tests/check_workflows.py",
          "tests/build_checks_test.py", "tests/release_test.py")
A = ".github/actions/build-kernel/action.yml"
W = ".github/workflows/"
S = ".github/scripts/"
ONE = W + "build-one-kernel.yml"
FORMS = [W + f"build-kernel-{m}.yml" for m in ("release", "ksu", "sukisu", "bakasu", "finasu")]


class Gone(Exception):
    pass


def sub(paths, pattern, new, plain=True):
    """Replace a text, or with plain=False a regex, in every one of the files."""
    def change(top):
        for p in [paths] if isinstance(paths, str) else paths:
            with open(f"{top}/{p}", encoding="utf-8") as f:
                old = f.read()
            text = old.replace(pattern, new) if plain else re.sub(pattern, new, old, flags=re.S | re.M)
            if text == old:
                raise Gone(f"{p} no longer has {pattern[:70]!r}")
            with open(f"{top}/{p}", "w", encoding="utf-8") as f:
                f.write(text)
    return change


def rx(paths, pattern, new):
    return sub(paths, pattern, new, plain=False)


def no_step(name):
    return rx(A, rf"^    - name: {re.escape(name)}\n.*?(?=^    - name: |^    #)", "")


def config(model, **keys):
    def change(top):
        p = f"{top}/configs/OPlus-{model}.json"
        with open(p, encoding="utf-8") as f:
            d = json.load(f)
        for k, v in keys.items():
            if d.get(k) == v:
                raise Gone(f"{model} already has {k}={v}")
            d[k] = v
        with open(p, "w", encoding="utf-8") as f:
            json.dump(d, f, indent=2)
    return change


def cut(path, lines=12):
    def change(top):
        with open(f"{top}/{path}", encoding="utf-8") as f:
            head = f.readlines()[:lines]
        with open(f"{top}/{path}", "w", encoding="utf-8") as f:
            f.writelines(head)
    return change


def append(path, text):
    def change(top):
        with open(f"{top}/{path}", "a", encoding="utf-8") as f:
            f.write(text)
    return change


M66 = "manifests/op_kmi_6.6_gki_w.xml"
KERNEL66 = r'(name="kernel/common"[^>]*revision=")[0-9a-f]{40}'
MISTAKES = {
    # The build action.
    "KMI check deleted": no_step("KMI check"),
    "KMI check may fail": rx(A, r"(- name: KMI check\n)", r"\1      continue-on-error: true\n"),
    "required options not checked": rx(A, r"^[^\n]*required_options\.py[^\n]*\n", ""),
    "sched_ext leak fix deleted": no_step("Fix OPlus sched_ext leak"),
    "task_struct slot fix deleted": no_step("Fix OPlus task_struct KABI slots"),
    "KABI pin step deleted": no_step("Pin KABI type strings"),
    "900 mA step deleted": no_step("Charge at 900 mA from a USB port"),
    "900 mA on the 6.18 kernels too": rx(A, r"(- name: Charge at 900 mA from a USB port\n)\s+if: [^\n]*\n", r"\1"),
    "55 W step deleted": no_step("Full PPS charging power in every region"),
    "55 W on the 6.18 kernels too": rx(A, r"(- name: Full PPS charging power in every region\n)\s+if: [^\n]*\n", r"\1"),
    "alarm step deleted": no_step("Stay awake only until the next alarm"),
    "alarm step on the 6.18 kernels too": rx(A, r"(- name: Stay awake only until the next alarm\n)\s+if: [^\n]*\n", r"\1"),
    "LTO names step deleted": no_step("Find functions renamed by LTO on 5.15"),
    "step deleted, Sleep without waking waiting apps": no_step("Sleep without waking waiting apps"),
    "step deleted, Reserve memory for reading system files": no_step("Reserve memory for reading system files"),
    "step deleted, Remember recently used files": no_step("Remember recently used files"),
    "step deleted, Repeat a TLB flush once per batch": no_step("Repeat a TLB flush once per batch"),
    "step deleted, Write fewer f2fs checkpoints": no_step("Write fewer f2fs checkpoints"),
    "step deleted, Verify system files with priority on 5.10": no_step("Verify system files with priority on 5.10"),
    "step deleted, Shorter RCU waits on 5.10": no_step("Shorter RCU waits on 5.10"),
    "step deleted, Leave idle cores alone on 6.1": no_step("Leave idle cores alone on 6.1"),
    "step deleted, Keep WireGuard keys while asleep on 6.12": no_step("Keep WireGuard keys while asleep on 6.12"),
    "step deleted, Throttle no longer than needed on 6.12": no_step("Throttle no longer than needed on 6.12"),
    "TLB check only warns": sub(S + "tlb_check.py", "sys.exit(bool(bad) or seen < 9)", "sys.exit(0)"),
    "TLB check skips the hypervisor": sub(S + "tlb_check.py", '"arch/arm64/kvm/hyp").rglob("*.[ch]")', '"arch/arm64/kvm/hyp").rglob("*.S")'),
    "TLB check skips the host": sub(S + "tlb_check.py", "name == HOST or ", ""),
    "a tweak option may drop": sub(S + "required_options.py", 'want.append(("tweaks", ', 'print(("tweaks", '),
    "KFENCE static keys may come back": sub(S + "required_options.py", 'bad.append("KFENCE_STATIC_KEYS', 'print("KFENCE_STATIC_KEYS'),
    "hook check deleted": no_step("Stock module hooks"),
    "a lost hook passes": sub(S + "hook_check.py", "sys.exit(1 if gone else 0)", "sys.exit(0)"),
    "hooks of a kernel left the list": rx(S + "stock_hooks.tsv", r"^OPlus-5\.15\t[^\n]*\n", ""),
    "controllers always on": rx(A, r"(- name: Turn on game controller options\n\s+if: \$\{\{ )env\.OP_CONTROLLERS == 'true' && ", r"\1"),
    "controllers setting missing in a config": rx("configs/OPlus-6.6.json", r'^  "controllers": false,\n', ""),
    "Switch 2 driver step deleted": no_step("Add Nintendo Switch 2 controllers"),
    "Switch 2 driver not looked for in the kernel": sub(A, "for f in switch2_probe switch2_usb_probe; do", "for f in; do"),
    "Switch 2 driver in kernels with controllers off": rx(A, r"(- name: Add Nintendo Switch 2 controllers\n\s+if: \$\{\{ )env\.OP_CONTROLLERS == 'true' && ", r"\1"),
    "big ISO always on": rx(A, r"(- name: Show big ISO images as a DVD\n\s+if: \$\{\{ )env\.OP_BIG_ISO == 'true' && ", r"\1"),
    "big ISO step deleted": no_step("Show big ISO images as a DVD"),
    "big ISO setting missing in a config": rx("configs/OPlus-6.1.json", r'^  "big_iso": false,\n', ""),
    "NTFS always on": rx(A, r"(- name: Turn on NTFS\n\s+if: \$\{\{ )env\.OP_NTFS == 'true' && ", r"\1"),
    "NTFS without its read fix": rx(A, r"^        # 6\.12 before \.44 crashes.*?^        fi\n", ""),
    "NTFS step deleted": no_step("Turn on NTFS"),
    "NTFS setting missing in a config": rx("configs/OPlus-6.6.json", r'^  "ntfs": false,\n', ""),
    "KPM always on": rx(A, r"(- name: Add KPM\n\s+if: \$\{\{ )env\.OP_KPM == 'true' && ", r"\1"),
    "KPM step deleted": no_step("Add KPM"),
    "KPM setting missing in a config": rx("configs/OPlus-6.6.json", r'^  "kpm": false,\n', ""),
    "KPM on a OnePlus 16 kernel": config("6.18", kpm=True),
    "KPM not looked for in the ZIP": sub(A, "grep -aq KP2026 Image || ", "true || "),
    "KPM installer check left out": rx(A, r"^          bash [^\n]*kpm_installer\.sh[^\n]*\n", ""),
    "KPM installer check looks for another mark": sub(S + "kpm_installer.sh", "'^KP1158'", "'^KP1159'"),
    "KPM installer check after the kernel is written": sub(S + "kpm_installer.sh", "text[:at] + check + text[at:]", "text + check"),
    "KPM setting clears the build cache": sub(A, ".stock_release, .kpm)", ".stock_release)"),
    "KPM module file not checked": sub(S + "kpm_module.sh", 'sha256sum -c --quiet', "cat"),
    "KPM fix that does not fit left out": rx(S + "kpm_source.sh", r" \|\| \{ echo \"::error::KPM: \$\(basename[^\n]*", " || true"),
    "KPM module without our fixes": sub(S + "kpm_module.sh", "$patches/kpm/module", "$patches/kpm/core"),
    "KPM module with the author's KPM host": sub(S + "kpm_module.sh", "$w/core/kpimg", "$w/author/bin/kpimg"),
    "KPM module built in the job that can write": rx(W + "release.yml", r"(    name: KPM\n    permissions:\n      contents: )read", r"\1write"),
    "KPM does not get our fixes": sub(A, ' "$BOUTEILLE_KERNEL_PATCHES_FOLDER"\n\n    - name: Collect Build Stats', "\n\n    - name: Collect Build Stats"),
    "KPM module attached to kernels without KPM": sub(S + "mirror_addons.sh", "any(.[]; .kpm == true and .bare != true)", "any(.[]; true)"),
    "KPM module missing from the notes": sub(S + "release_notes.py", 'ka = E("KPM_MOD_ASSET")', "ka = ''"),
    "big ISO limit not looked for in the kernel": sub(A, "using only first %d blocks", "using only the first blocks"),
    "dmabuf slot step never runs": rx(A, r"(- name: Park dmabuf_info in KABI slot 5\n.*?)KERNEL_VER == '6\.1'", r"\1KERNEL_VER == '6.10'"),
    "seccomp filter kept for two managers": rx(A, r"(- name: Keep app seccomp filters when KSU grants root\n\s+if: \$\{\{ )", r"\1env.MGR_KEY == 'ksun' && "),
    "ZIP uploaded after a failed check": rx(A, r"if: success\(\) && steps\.create_zip\.conclusion == 'success'", "if: always()"),
    "NoMount check off by a typo": rx(A, r"(- name: Verify NoMount stack\n\s+if: \$\{\{ env\.)OP_NMS", r"\1OP_NMS_"),
    "CVE patch that does not apply only warns": sub(A, '::error::$n does not apply to this tree"; exit 1;', '::warning::$n does not apply to this tree"; r=none;'),
    "rtmutex fix on the wrong kernel": rx(A, r"(- name: Apply CVE-2026-43499 rtmutex fix\n\s+if: \$\{\{ env\.KERNEL_VER == ')6\.12", r"\g<1>6.6"),
    # The four build workflows, changed alike.
    "patches_ref not passed": rx(FORMS, r"^      patches_ref: \$\{\{ needs\.set-op-model\.outputs\.patches_ref \}\}\n", ""),
    "matrix key misspelled": sub(FORMS, "susfs_ref: ${{ matrix.susfs_sha ||", "susfs_ref: ${{ matrix.susfs_ref ||"),
    "release without green builds": sub(FORMS, " && needs.build.result == 'success'", ""),
    "All picks no kernel": sub(FORMS, "            All) ;;\n", '            All)\n              jq_filter="map(select(.bare))"\n              ;;\n'),
    "a kernel version cannot be picked": sub(FORMS, "          - android17-6.18\n", ""),
    "a kernel version cannot be picked for all managers": sub(W + "build-kernel-all.yml", "          - android17-6.18\n", ""),
    "BORE on the OnePlus 16": sub(ONE, "inputs.enable_bore && !fromJSON(inputs.kernel).bare", "inputs.enable_bore"),
    "6.18 installer keeps its old name": sub(A, "; s/^kernel\\.string=.*/kernel.string=$OP_MODEL Kernel/", ""),
    "O3 on the OnePlus 16": sub(ONE, "fromJSON(inputs.kernel).bare && 'O2' || inputs.optimize_level", "inputs.optimize_level"),
    "SUSFS repairs lost on 6.18": no_step("Repair SUSFS (no NoMount)"),
    "one workflow differs": rx(FORMS[1], r"^      enable_bore: \$\{\{ inputs\.enable_bore \}\}\n", ""),
    "manager from the branch": sub(FORMS, "ksu_branch_or_hash: ${{ matrix.ksu_resolved_hash }}", "ksu_branch_or_hash: ${{ matrix.ksu_hash }}"),
    # The one-kernel workflow all four call.
    "build job may write to the repo": rx(ONE, r"(able to change the repo\.\n    permissions:\n      contents: )read", r"\1write"),
    "patches_ref not passed to the action": rx(ONE, r"^          patches_ref: [^\n]*\n", ""),
    "an input falls back to a default": sub(ONE, "clean_build: {type: boolean, required: true}", "clean_build: {type: boolean, default: false}"),
    "an input passed under another value": sub(FORMS, "enable_adios: ${{ inputs.enable_adios }}", "enable_adios: ${{ inputs.enable_bore }}"),
    "caches left under another key": sub(A, "-${{ env.OP_MODEL }}-end", "-${{ env.OP_MODEL }}"),
    "config key misspelled": sub(ONE, "fromJSON(inputs.kernel).disk_cleanup", "fromJSON(inputs.kernel).disk_clean"),
    "every job may write to the repo": rx(FORMS, r"^permissions:\n  contents: read", "permissions:\n  contents: write"),
    # All managers, and the release.
    "FinaSU trusts another app": rx(".github/pins-finasu.json", r'("sha256": ")[0-9a-f]{64}', r"\g<1>" + "c" * 64),
    "FinaSU can load its own NoMount": sub(A, "patches+=(finasu_block_nomount)", ":"),
    "one manager misses an input": rx(W + "build-kernel-all.yml", r"(^  bakasu:\n    name.*?)      patches_ref: \$\{\{ inputs\.patches_ref \}\}\n", r"\1"),
    "one failed manager stops the release": sub(W + "build-kernel-all.yml", "contains(needs.*.result, 'success')", "!contains(needs.*.result, 'failure')"),
    "build option without a type": rx(W + "build-kernel-all.yml", r"(      amneziawg_module:\n[^\n]*\n[^\n]*\n)        type: boolean\n", r"\1"),
    "ZIPs of a failed manager released": sub(W + "release.yml", '{ echo "dropping $(basename "$z")"; rm -f "$z"; }', ":"),
    "failed manager counts as released": sub(W + "release.yml", 'select($n[.job].result == "success")', 'select($n[.job].result != "skipped")'),
    "the test kernels listed with the others": sub(S + "release_notes.py", "return [d for d in devs if d not in bare], bare", "return devs, bare"),
    "OnePlus 16 warning gone": sub(S + "release_notes.py", "nobody has confirmed yet that these kernels start on a phone.", "works."),
    "boot image with another phone's kernel": sub(S + "op16_boot.py", "if not have or have[1] != want:", "if not have:"),
    "stock boot.img not checked": sub(S + "op16_boot.sh", '{ echo "::error::could not get the stock boot.img of the OnePlus 16"; exit 1; }', "true"),
    "a release with only OnePlus 16 kernels": sub(W + "release.yml", "any(.bare | not)", "any"),
    "a ZIP of another root manager": sub(S + "release_notes.py", 'have[(model, m["tag"])]', 'have[(model, mgrs[0]["tag"])]'),
    "a root manager without its app": sub(S + "release_notes.py", 'm["ver"], app_cell(m)', 'm["ver"], app_cell(dict(m, apks=[]))'),
    "another stock boot.img than in the guides": sub(S + "op16_boot.sh", "17.0.2.301", "17.0.2.303"),
    "a built-in option the notes do not name": sub(S + "release_notes.py", '"controllers": on(c.get("controllers"))', '"controllers": False'),
    "modules without links": sub(S + "release_notes.py", '(short(z.split("_")[1]), DL, z) for z in names)', '(short(z.split("_")[1]), DL, z) for z in names[:1])'),
    "SUSFS test kernel called root only": sub(S + "release_notes.py", '.get("susfs") == "off"', '.get("susfs") != "x"'),
    "SukiSU app only from GitHub": sub(S + "fetch_manager_sukisu.sh", '  family="$(grep', '  [ -n "$tags" ] || return 1\n  family="$(grep'),
    "half an app blocks the next host": sub(S + "fetch_manager_sukisu.sh", " --clobber", ""),
    "half a toolchain counts as mirrored": sub(W + "mirror-toolchains.yml", "| sort -r)", ")"),
    "release not a draft first": sub(S + "publish_release.sh", " \\\n  --draft", ""),
    # Sources and scripts.
    "source moved, its tree not recorded": rx(M66, KERNEL66, r"\g<1>" + "1" * 40),
    "a source is not compared with git": rx(".github/actions/kernel-source-sync/sync.py", r"^( +)unpack\(key, strip, \[archive_path\].*?$", r'\1subprocess.run(f"tar -xf {archive_path} -C {path}", shell=True, check=True)'),
    "a changed source passes": sub(S + "source_trees.py", 'return "" if got == want else', 'return "" if got else'),
    "any cache name is saved": rx(S + "save_caches.sh", r'^    echo "::error::\$name is not a cache.*?continue\n', "    bucket=ccache-cache prefix=x keep=2\n"),
    "a cache deleted with no time for the new one": sub(S + "save_caches.sh", "-ge 60 ]", "-ge -60 ]"),
    "a half saved cache stays": sub(S + "save_caches.sh", '    drop "$bucket" "$name"\n    echo', "    echo"),
    "kernel of unknown version dropped": rx(S + "dedupe_matrix.py", r'(if not r\["sublevel"\]:\n)            kept\.append\(r\["entry"\]\)\n', r"\1"),
    "6.1 and 6.1-MTK taken for one": sub(S + "dedupe_matrix.py", r'r"-\d+\.\d+\.\d+$"', r'r"-\d+\.\d+.*$"'),
    "unmet stock imports pass": sub(S + "kmi_check.py", "missing or changed or unmet or boot", "missing or changed or boot"),
    "Baseband-guard fetch only warns": sub(S + "add_bbg.sh", '"::error::could not fetch Baseband-guard $sha"; exit 1;', '"::warning::could not fetch Baseband-guard $sha"; exit 0;'),
    "usbserial versions of a kernel lost": rx(S + "usb_stock.tsv", r"^OPlus-6\.6\t\S+\tusb_serial_\S+\n", ""),
    "other usbnet versions pass": sub(S + "usb_versions.py", "stock[name] != int(crc, 16)", "False"),
    "an option left the list": sub(S + "required_options.py", "IP_SET IP_SET_BITMAP_IP ", "IP_SET_BITMAP_IP "),
    "newest cache deleted": sub(S + "prune_cache.sh", "-k3,3r", "-k3,3"),
    "SUSFS script with a syntax error": append("configs/apply_susfs_patches.sh", "\nif true; then\n"),
    # Configs, manifests, pins and import lists.
    "kernel under another Android version": config("6.6", os_version="A17"),
    "NoMount off": config("6.6", NMS=False),
    "KABI pin lost": config("6.1-MTK", kabi_pin=""),
    "OP16 test kernel gets NoMount": config("6.18", NMS=True),
    "OP16 test kernel is not bare": config("6.18", bare=False),
    "OP16 root-only kernel gets SUSFS": config("6.18", susfs="on"),
    "OP16 early-boot helper left on": rx(A, r"(- name: Turn off what has never booted on 6\.18\n\s+if: \$\{\{ env\.)OP_BARE", r"\1OP_BARE_"),
    "a released kernel is bare": config("6.6", bare=True),
    "GEN5 builds the GEN6 sources": config("6.12-GEN5", manifest="op_kmi_6.12_gen6_gki_w.xml"),
    "module blacklist lost": config("6.1", blacklist_modules=""),
    "kernel source on a branch": rx(M66, KERNEL66, r"\1android15-6.6-lts"),
    "one AnyKernel3 pin differs": rx(M66, r'(name="AnyKernel3"[^>]*revision=")[0-9a-f]{40}', r"\g<1>" + "2" * 40),
    "one SUSFS pin differs": rx(".github/pins-bakasu.json", r'("gki-android14-6\.1": ")[0-9a-f]{40}', r"\g<1>" + "2" * 40),
    "pins file broken": sub(".github/pins-ksu.json", '"susfs": {', '"susfs": {,'),
    "6.6 import list cut": cut(".github/kmi/OPlus-6.6.tsv"),
    "6.1 import list cut": cut(".github/kmi/OPlus-6.1.tsv"),
    "core symbol free to change": append(S + "kmi_benign.tsv", "kmalloc_caches\t*\tx\n"),
}


def checks(top):
    """The first check that fails, or None."""
    for c in CHECKS:
        r = subprocess.run([sys.executable, f"{top}/.github/{c}"], cwd=top, capture_output=True, text=True)
        if r.returncode:
            return c
    return None


def one(name):
    with tempfile.TemporaryDirectory(prefix="mistake-") as w:
        top = w + "/repo"
        shutil.copytree(REPO, top, symlinks=True, ignore=shutil.ignore_patterns(".git", "__pycache__"))
        try:
            if name:
                MISTAKES[name](top)
        except Gone as e:
            return name, False, f"update this test: {e}"
        hit = checks(top)
        return name, bool(hit) == bool(name), hit


bad = 0
with ThreadPoolExecutor(os.cpu_count() or 2) as pool:
    for name, ok, how in pool.map(one, sys.argv[1:] or ["", *MISTAKES]):
        bad += not ok
        print(("ok   " if ok else "FAIL ") + (f"{name}: {how or 'no check noticed'}" if name else f"without a mistake: {how or 'every check passes'}"))
print(f"{len(MISTAKES)} mistakes, {bad} failed")
sys.exit(1 if bad else 0)
