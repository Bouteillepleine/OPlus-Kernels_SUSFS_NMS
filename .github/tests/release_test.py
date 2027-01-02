#!/usr/bin/env python3
"""Runs the release scripts on made-up builds of every config and checks what they write."""
import glob
import hashlib
import json
import os
import re
import shutil
import struct
import subprocess
import sys
import tempfile
import textwrap
import zipfile

REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../.."))
MGRS = [("ksun", "KSUN", "KernelSU Next", 33767), ("ksu", "KSU", "KernelSU", 32767),
        ("sukisu", "SUKISU", "SukiSU Nova", 40990), ("bakasu", "BAKASU", "BakaSU", 35348), ("finasu", "FINASU", "FinaSU", 33463)]
CONFIGS = [json.load(open(f, encoding="utf-8")) for f in sorted(glob.glob(REPO + "/configs/*.json"))]
for c in CONFIGS:
    c["unicode"] = False
    c["controllers"] = c["model"] == "OPlus-5.10"
MODULES = {"Re-Kernel": "ReKernel", "AmneziaWG": "AmneziaWG", "USB internet and serial": "UsbTether"}
STOCK_BOOT = "OP16_PYB110_17.0.2.301_CN01_stock_boot.img"
fails = []


def check(ok, what):
    print(("ok   " if ok else "FAIL ") + what)
    if not ok:
        fails.append(what)


def run(cmd, env, cwd):
    r = subprocess.run(cmd, cwd=cwd, env=dict(os.environ, **env), capture_output=True, text=True)
    if r.returncode:
        print(r.stdout[-2000:], r.stderr[-2000:])
    return r


def workspace(mgrs, apks):
    w = tempfile.mkdtemp(prefix="release-test-")
    os.symlink(REPO + "/.github", w + "/.github")
    for f in ("docs", "README_zh.md"):
        os.symlink(f"{REPO}/{f}", f"{w}/{f}")
    os.makedirs(w + "/downloaded-artifacts")
    os.makedirs(w + "/managers")
    json.dump(CONFIGS, open(w + "/downloaded-artifacts/matrix.json", "w"))
    for _, tag, _, ver in mgrs:
        for c in CONFIGS:
            kv = f"{c['android_version']}-{c['kernel_version']}.{21 if c.get('bare') else 99}"
            with zipfile.ZipFile(f"{w}/downloaded-artifacts/AK3_{c['model']}_{tag}_{ver}.zip", "w") as z:
                z.writestr(f"{c['model']}_{c['os_version']}.txt", f"{kv}\n{c['os_version']}\n{tag}\n{ver}\n{'' if c.get('susfs') == 'off' else 'v2.4.0'}\n")
            if c.get("bare"):
                open(f"{w}/downloaded-artifacts/boot_{c['model']}_{tag}_{ver}.img", "w").close()
    open(f"{w}/downloaded-artifacts/{STOCK_BOOT}", "w").close()
    open(f"{w}/downloaded-artifacts/UsbAdbGate_v1.zip", "w").close()
    for c in [c for c in CONFIGS if not c.get("bare")]:
        for m in MODULES.values():
            open(f"{w}/downloaded-artifacts/{m}_{c['model']}_{c['android_version']}-{c['kernel_version']}.zip", "w").close()
    for a in apks:
        open(f"{w}/managers/{a}", "w").close()
    for f in ("00_CHECKSUMS.txt", "00_BUILD_RECORDS.zip"):
        open(f"{w}/{f}", "w").close()
    return w


def notes(w, env):
    base = {"GITHUB_REPOSITORY": "o/r", "GITHUB_SERVER_URL": "https://github.com", "GITHUB_SHA": "c" * 40, "NEW_TAG": "nm1-all-r1",
            "RELEASE_TITLE": "T", "RN_KMI": "true", "SUSFS_VER": "v2.4.0", "NOMOUNT_VERSION": "1", "RN_ENABLE_BORE": "true",
            "RN_ENABLE_ADIOS": "true", "RN_BORE_DEFAULT_ON": "true", "MOD_ASSET": "", "SUSFS_MOD_ASSET": "",
            "SWITCH_FROM": "KernelSU", "OP16_STOCK_BOOT": STOCK_BOOT}
    env = dict(base, **env)
    r = run([sys.executable, ".github/scripts/release_notes.py"], env, w)
    check(r.returncode == 0, "release_notes.py runs")
    open(w + "/release_notes.md", "w", encoding="utf-8").write(r.stdout)
    check(run([sys.executable, ".github/scripts/release_notes.py", "--other-files", "release_notes.md"], env, w).returncode == 0,
          "release_notes.py --other-files runs")
    check(run(["bash", ".github/scripts/downloads_index.sh"], env, w).returncode == 0, "downloads_index.sh runs")
    text = open(w + "/release_notes.md", encoding="utf-8").read()
    check(text.split("\n")[2].startswith("> **中文用户：**") and "/README_zh.md)" in text.split("\n")[2], "the Chinese line is under the title")
    return text


OP16_UNAME = "`6.18.21-android17-5-g5489049a8442-ab16881216-4k`"


def every_device(text, label):
    rows = {m[1]: m for m in re.finditer(r"^<tr><td><h3>(?:<a href=\"[^\"]+\">)?(OPlus-[\w.-]+)(?:</a>)? · <code>(.+?)</code>.*?</h3>(.+?)</td></tr>$", text, re.M)}
    missing = []
    for c in [c for c in CONFIGS if not c.get("bare")]:
        listed = set()
        for part in (rows[c["model"]][3].removesuffix("<br>").split("<br>") if c["model"] in rows else []):
            brand, rest = part.split(" ", 1)
            listed |= {f"{brand} {n}" for n in re.split(r", (?![^(]*\))", rest)}
        missing += [n for n in re.split(r", (?![^(]*\))", c["covers"]) if n not in listed]
    check(not missing, f"{label}: every covered phone is named" + (f", missing {missing}" if missing else ""))
    row = rows.get("OPlus-6.18", [""] * 4)
    check("OnePlus 16" in row[3] and "not confirmed yet" in row[3] and row[2] == OP16_UNAME.strip("`"), f"{label}: the OnePlus 16 is there, as not confirmed")
    at = [text.find(h) for h in ("## 📝 What changed", "## 📦 Downloads", "## 🧰 Other files", "<summary><b>简体中文")]
    check(at[1:] == sorted(at[1:]) and at[0] < at[1], f"{label}: what changed, downloads, other files, in this order")
    check("nobody has confirmed yet that these kernels start on a phone" in text and "PYB110 on 17.0.2.301 or 302" in text and "never go back to 301" in text
          and "Start with the root only ZIP" in text and "/docs/oneplus16.md)" in text and f"/{STOCK_BOOT})" in text, f"{label}: and has its warning, guide and stock boot.img")
    check("一加 16：尚无人确认" in text and "/docs/oneplus16_zh.md)" in text, f"{label}: in Chinese too")


def every_zip(text, mgrs, label):
    """Each root manager's row has its own app and the ZIP of each kernel, in the right column."""
    lines = text.splitlines()
    head = next(line for line in lines if line.startswith("| Root manager"))
    cols = [h.split("<br>")[0].strip() for h in head.split("|")[3:-1]]
    wrong = []
    for _, tag, name, ver in mgrs:
        row = [c.strip() for c in next(line for line in lines if line.startswith(f"| **{name}** {ver} |")).split("|")[2:-1]]
        for col, cell in zip(cols, row[1:]):
            want = [f"AK3_OPlus-{col}_{tag}_{ver}.zip"] + ([f"AK3_OPlus-{col}-SUSFS_{tag}_{ver}.zip"] if col == "6.18" else [])
            if re.findall(r"/([^/)]+\.zip)\)", cell) != want:
                wrong.append((name, col))
        if not re.fullmatch({"KSUN": r"KernelSU_Next_.*", "KSU": r"KernelSU_v.*", "SUKISU": r"SukiSU_.*", "BAKASU": r"BakaSU_.*", "FINASU": r"FinaSU_.*"}[tag],
                            (re.findall(r"/([^/)]+\.apk)\)", row[0]) or [""])[0]):
            wrong.append((name, "app"))
    check(not wrong and len(cols) == len(CONFIGS) - 1 and "6.18<br>OnePlus 16, not confirmed |" in head, f"{label}: one row per root manager with its app and all its kernels {wrong}")


def links(text, w, label):
    have = {os.path.basename(f) for d in ("downloaded-artifacts", "managers", ".") for f in glob.glob(f"{w}/{d}/*")}
    dead = {n for n in re.findall(r"/releases/download/[^/]+/([^)\"\s]+)[)\"]", text) if n not in have}
    check(not dead, f"{label}: every link is an attached file" + (f", dead {dead}" if dead else ""))
    # Release pages have no heading anchors, and old Actions runs get deleted.
    check("[UsbAdbGate_v1.zip](" in text, f"{label}: the USB debugging module is listed")
    want = {(c["model"][6:], c["model"]) for c in CONFIGS if not c.get("bare")}
    for what, m in MODULES.items():
        row = next((line for line in text.splitlines() if line.startswith(f"- **{what}:**")), "")
        check(set(re.findall(rf"\[([^]]+)\]\([^)]+/{m}_([^_)]+)_[^)]*\.zip\)", row)) == want, f"{label}: {what} has a link for each kernel")
    check("](#" not in text and "/actions/runs/" not in text, f"{label}: no jump or run links")
    check(text.count(f"/commit/{'c' * 40})") == (1 if label == "combined" else 2), f"{label}: links the built commit")


# All managers in one release; SukiSU and BakaSU attach an older app.
w = workspace(MGRS, ["KernelSU_Next_v3_33767-release.apk", "KernelSU_Next_v3-spoofed_33767-release.apk",
                     "KernelSU_v3.3.2_32767-release.apk", "SukiSU_40980_normal.apk", "BakaSU_35341_normal.apk", "FinaSU_v2.2.1_33463-release.apk"])
t = notes(w, {"RN_COMBINED": json.dumps([{"name": n, "tag": g, "ref": "main", "sha": "a" * 40} for _, g, n, _ in MGRS]),
              "RN_ROOT_NAME": "x"})
every_device(t, "combined")
every_zip(t, MGRS, "combined")
check("🎮 Controllers (5.10)" in t and "🎮 游戏手柄（5.10）" in t and t.count("💻 Droidspaces") == 2 and "VPNHide" not in t, "combined: what is built in is named, and only that")
links(t, w, "combined")
check("build 40980, older than the kernel's 40990" in t and "build 35341, older than the kernel's 35348" in t, "combined: an older app carries a notice")
check("build 33767" not in t and "build 32767" not in t, "combined: a matching app carries none")
check("\u2014" not in t, "combined: no em dash")
check(t.endswith("Thank you!\n") and t.count("点个 ⭐ Star") == 1, "combined: the star line closes the notes")
shutil.rmtree(w)

# The releases page cuts notes at 10000 characters: with real name lengths, all downloads and the OnePlus 16 warning have to fit.
w = workspace(MGRS, ["KernelSU_Next_v3.3.0-73-g637c18ba_33767-release.apk", "KernelSU_Next_v3.3.0-73-g637c18ba-spoofed_33767-release.apk",
                     "KernelSU_v3.3.2-10-gabcdef12_32767-release.apk", "SukiSU_40990_normal.apk", "BakaSU_35341_normal.apk", "FinaSU_v2.2.1_33463-release.apk"])
open(w + "/changelog.md", "w").write("\n".join(["- one"] + ["- " + "x" * 90] * 6))
t = notes(w, {"RN_COMBINED": json.dumps([{"name": n, "tag": g, "ref": "main", "sha": "a" * 40} for _, g, n, _ in MGRS]), "RN_ROOT_NAME": "x",
              "GITHUB_REPOSITORY": "Bouteillepleine/OPlus-Kernels_SUSFS_NMS", "NEW_TAG": "nm1.36.14-all-r1",
              "RELEASE_TITLE": "OPlus · KSUN · KSU · SukiSU · BakaSU · SUSFS v2.4.0 · NMS 1.36.14",
              "RN_CVE_PER": "5.10: 12 · 5.15: 16 · 6.1: 20 · 6.6: 21 · 6.12: 19", "RN_ADIOS_VER": "3.2.1", "NOMOUNT_VERSION": "1.36.14",
              "RN_ENABLE_AFDO": "true", "RN_ENABLE_MLGO": "true", "MOD_VER": "v1.3.222", "MOD_ASSET": "00_NoMount-Module-v1.3.222.zip",
              "RN_CHANGELOG": w + "/changelog.md", "MOD_MIRRORED": "true", "SUSFS_MOD_ASSET": "ksu_module_susfs_2.4.0.zip", "SUSFS_MOD_MIRRORED": "true"})
check("12 to 21 critical CVE fixes" in t and "BBRv3" in t and "/docs/play-integrity.md)" in t and "/docs/play-integrity_zh.md)" in t and "/docs/features_zh.md)" in t, "combined: the intro says what is in the kernels")
check("## 📝 What changed\n\n- one" in t, "combined: the changelog is in the notes")
size = t.index("## 🧰 Other files")
check(size < 9950 and t.index("**OnePlus 16: nobody") < size,
      f"combined: every download fits the releases page ({size} of 10000 characters)")
shutil.rmtree(w)

# One manager's notes: everything but the modules with a file per kernel comes before that cut too.
w = workspace(MGRS[:1], ["KernelSU_Next_v3.3.0-73-g637c18ba_33767-release.apk", "KernelSU_Next_v3.3.0-73-g637c18ba-spoofed_33767-release.apk"])
open(w + "/changelog.md", "w").write("- one\n")
t = notes(w, {"RN_ROOT_NAME": "KernelSU Next", "RN_KSU_REF": "main", "RN_KSU_RESOLVED_HASH": "a" * 40, "RN_MGR_RELEASES": "https://x", "NEW_TAG": "nm1.36.14-r1",
              "GITHUB_REPOSITORY": "Bouteillepleine/OPlus-Kernels_SUSFS_NMS", "RN_CHANGELOG": w + "/changelog.md", "MOD_ASSET": "00_NoMount-Module-v1.3.222.zip",
              "MOD_MIRRORED": "true", "SUSFS_MOD_ASSET": "ksu_module_susfs_2.4.0.zip", "SUSFS_MOD_MIRRORED": "true"})
size = t.index("- **Re-Kernel:**")
check(size < 9950 and max(t.rindex("/AK3_"), t.rindex(".apk)", 0, t.index("<summary><b>简")), t.index("UsbAdbGate_v1.zip)")) < size, f"one manager: every kernel and app fits the releases page ({size} of 10000 characters)")
shutil.rmtree(w)

# What changed: this build against the last release, with gh faked and both states in a git repo.
def merge(sha, title, *parents, pr=True):
    text = f"Merge pull request #1 from o/b\n\n{title}" if pr else title
    return {"sha": sha, "commit": {"message": text}, "parents": [{"sha": p} for p in parents]}


LOG = [merge("c1", "susfs: one (#48)", "c0", pr=False), merge("s2", "cve: a step of two", "c1", pr=False), merge("c2", "cve: two", "c1", "s2"),
       merge("s3", "fuse: named by its branch", "c2", pr=False), merge("c3", "", "c2", "s3"), merge("c4", "ci: not for users", "c3", pr=False)]
w = tempfile.mkdtemp(prefix="changelog-test-")
subprocess.run(f"""cd {w}; mkdir -p .github manifests downloaded-artifacts bin; ln -s {REPO}/.github/scripts .github/scripts; git init -q up
cp {REPO}/manifests/op_kmi_6.6_gki_w.xml {REPO}/manifests/op_kmi_5.10_gki_w.xml manifests; cp -r manifests up/; mkdir up/.github
echo '{{"kernel_patches": {{"sha": "{'a' * 40}"}}}}' > up/.github/pins.json
cd up; git add .; git -c user.name=t -c user.email=t@t commit -qm a; git tag nm1-all-r1; cd ..; git init -q .; git remote add origin {w}/up
touch downloaded-artifacts/AK3_OPlus-6.6_KSUN_2.zip downloaded-artifacts/AK3_OPlus-6.6_KSU_7.zip""", shell=True, check=True)
json.dump([{"model": "OPlus-6.6", "manifest": "op_kmi_6.6_gki_w.xml"}, {"model": "OPlus-5.10", "manifest": "op_kmi_5.10_gki_w.xml"}],
          open(w + "/downloaded-artifacts/matrix.json", "w"))
json.dump({"name": "X · SUSFS v2.4.0 · NMS 1", "assets": [{"name": "AK3_OPlus-6.6_KSUN_1.zip"}, {"name": "AK3_OPlus-6.6_KSU_7.zip"}]}, open(w + "/rel", "w"))
open(w + "/bin/gh", "w").write(f"#!/bin/sh\ncase \"$*\" in release*) cat {w}/rel;; *compare*) cat {w}/new;; *) cat {w}/all;; esac\n")
os.chmod(w + "/bin/gh", 0o755)


def changes(log, last="nm1-all-r1", nm="1"):
    json.dump({"commits": log}, open(w + "/new", "w"))
    json.dump(log[::-1], open(w + "/all", "w"))
    r = run([sys.executable, ".github/scripts/changelog.py", last], {"PATH": f"{w}/bin:{os.environ['PATH']}", "GITHUB_REPOSITORY": "o/r", "NOMOUNT_VERSION": nm,
                                                                     "SUSFS_VER": "v2.4.0", "RN_PATCHES_REF": "b" * 40}, w)
    return r.stdout.splitlines() if r.returncode == 0 else r.stderr


titles = ["- fuse: named by its branch", "- cve: two", "- susfs: one"]
got = changes(LOG, last="")
check(got == titles, f"changelog: a first release lists the newest patches {got}")
got = changes(LOG, nm="2")
check(got == ["- Updated: KernelSU Next 1 → 2, NoMount 1 → 2"] + titles, f"changelog: versions and patches since the last release {got}")
KPM = LOG + [merge("k1", "kpm: a fix", "c4", pr=False)]
got = changes(KPM, last="")
check(got == titles, f"changelog: no kpm line when no kernel has KPM {got}")
was = open(w + "/downloaded-artifacts/matrix.json").read()
json.dump([dict(c, kpm=True) for c in json.loads(was)], open(w + "/downloaded-artifacts/matrix.json", "w"))
got = changes(KPM, last="")
check(got == ["- kpm: a fix"] + titles, f"changelog: the kpm line shows when a kernel has KPM {got}")
open(w + "/downloaded-artifacts/matrix.json", "w").write(was)
xml = open(w + "/manifests/op_kmi_6.6_gki_w.xml").read()
rev = re.search(r'name="[^"]*common[^"]*"[^>]*revision="([0-9a-f]{40})"', xml)[1]
open(w + "/manifests/op_kmi_6.6_gki_w.xml", "w").write(xml.replace(rev, "1" * 40))
got = changes([])
check(got[1:] == ["- Newer kernel source: 6.6"], f"changelog: a moved kernel source is named {got}")
got = changes([merge(f"d{i}", f"fix {i}", f"d{i - 1}", pr=False) for i in range(1, 10)])
check(len(got) == 7 and got[-1].startswith("- [5 more](https://github.com/"), f"changelog: stays short {got}")
open(w + "/manifests/op_kmi_6.6_gki_w.xml", "w").write(xml)
os.remove(w + "/downloaded-artifacts/AK3_OPlus-6.6_KSUN_2.zip")
got = changes([])
check(got == ["- No kernel changes, rebuilt only"], f"changelog: a plain rebuild says so {got}")
shutil.rmtree(w)

# One manager's own release, with a matching, an older and no app.
for apk, notice in (("BakaSU_35348_normal.apk", False), ("BakaSU_35341_normal.apk", True), (None, False)):
    w = workspace(MGRS[3:], [apk] if apk else [])
    t = notes(w, {"RN_ROOT_NAME": "BakaSU", "RN_KSU_REF": "main", "RN_KSU_RESOLVED_HASH": "a" * 40, "RN_MGR_RELEASES": "https://x"})
    every_device(t, f"BakaSU, {apk}")
    links(t, w, f"BakaSU, {apk}")
    check(t.endswith("Thank you!\n") and t.count("点个 ⭐ Star") == 1, f"BakaSU, {apk}: the star line closes the notes")
    check(("the kernel's 35348" in t) == notice, f"BakaSU, {apk}: notice {'shown' if notice else 'not shown'}")
    shutil.rmtree(w)

# The KPM module comes only with kernels that have KPM, and as the file that was built for them.
def kpm_release(on, root, built=True, label=""):
    w = workspace(MGRS[2:3], [])
    pin = json.load(open(REPO + "/.github/pins-kpm.json"))["module"]
    asset = f"KPatch-Next-Module-EXP-{pin['tag']}-nms1.zip"
    json.dump([dict(c, kpm=c["model"][6:] in on) for c in CONFIGS], open(w + "/downloaded-artifacts/matrix.json", "w"))
    if built:
        open(f"{w}/downloaded-artifacts/{asset}", "w").close()
    os.makedirs(w + "/bin")
    open(w + "/bin/curl", "w").write("#!/bin/sh\nexit 22\n")
    os.chmod(w + "/bin/curl", 0o755)
    env = {"PATH": f"{w}/bin:{os.environ['PATH']}", "GITHUB_ENV": w + "/env", "GITHUB_SERVER_URL": "https://github.com", "GH_TOKEN": "x", "RN_SUSFS_VERSION": ""}
    check(run(["bash", ".github/scripts/mirror_addons.sh"], env, w).returncode == 0, f"KPM, {label}: mirror_addons.sh runs")
    got = dict(line.rstrip("\n").split("=", 1) for line in open(w + "/env"))
    t = notes(w, dict({k: v for k, v in got.items() if k.startswith("KPM_")}, RN_ROOT_NAME=root, RN_KSU_REF="main", RN_KSU_RESOLVED_HASH="a" * 40, RN_MGR_RELEASES="https://x"))
    rows = [line for line in t.split("\n") if line.startswith("- [KPatch-Next-Module-EXP-")]
    shutil.rmtree(w)
    return t, rows, asset, pin


SEVEN = [c["model"][6:] for c in CONFIGS if not c.get("bare")]
t, rows, asset, pin = kpm_release(["6.12-GEN6", "5.10"], "SukiSU Nova", label="two kernels")
check(len(rows) == 2 and all(f"/releases/download/nm1-all-r1/{asset})" in r for r in rows), f"KPM, two kernels: the module is linked in both languages {rows}")
check("Only for 5.10, 6.12-GEN6, already patched for it" in rows[0] and "仅适用于已打好补丁的 5.10、6.12-GEN6" in rows[1], f"KPM, two kernels: the row names them {rows}")
check('leave KPM on "Follow Kernel"' in rows[0] and "跟随内核" in rows[1], "KPM, two kernels: SukiSU's setting is explained")
check("🧩 KPM" in t and "\u2014" not in "".join(rows), "KPM, two kernels: it is in the feature list")
t, rows, *_ = kpm_release(SEVEN, "KernelSU Next", label="every kernel")
check("These kernels are already patched for it" in rows[0] and "Follow Kernel" not in rows[0], "KPM, every kernel: the row says so, without SukiSU's setting")
t, rows, *_ = kpm_release([], "SukiSU Nova", False, "no kernel")
check(not rows and "KPM" not in t, "KPM, no kernel: nothing about it in the release")
t, rows, *_ = kpm_release(["6.6"], "KernelSU", False, "module not built")
check(len(rows) == 2 and f"/741afb7/KPatch-Next-Module-EXP/releases/tag/{pin['tag']})" in rows[0], "KPM, module not built: its author's page is linked")


# The module's own build, with small stand-ins for the two repos, the compiler and npm.
def kpm_build(label, served=b"", fix="+fixed", version="", programs=("kpatch", "kptools", "magiskboot", "kpimg")):
    w = tempfile.mkdtemp(prefix="kpm-test-")
    shutil.copytree(REPO + "/.github/scripts", w + "/.github/scripts")
    git = lambda *a, d=w: subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@t", "-C", d, *a], check=True, capture_output=True, text=True).stdout.strip()
    files = {"KPatch-Next-EXP": {"version": "#define MAJOR 1\n#define MINOR 2\n", "a.c": "old\n",
                                 "kernel/Makefile": "hdr:\nkpimg:\n\tcp ../a.c kpimg\n", "tools/Makefile": "all:\n\techo t > kptools\n"},
             "KPatch-Next-Module-EXP": {"a.c": "old\n", "module/service.sh": "old\n", "module/module.prop": "id=KPatch-Next\nversion=v1\n",
                                        "webui/package.json": '{"packageManager": "pnpm@1.2.3"}\n'}}
    sha = {}
    for repo, tree in files.items():
        d = f"{w}/up/741afb7/{repo}"
        for name, text in tree.items():
            os.makedirs(os.path.dirname(f"{d}/{name}"), exist_ok=True)
            open(f"{d}/{name}", "w").write(text)
        git("init", "-q", d=d), git("config", "uploadpack.allowAnySHA1InWant", "true", d=d), git("add", "-A", d=d), git("commit", "-qm", "x", d=d)
        sha[repo] = git("rev-parse", "HEAD", d=d)
    for part, name in (("core", "a.c"), ("module", "module/service.sh")):
        os.makedirs(f"{w}/kp/kpm/{part}")
        open(f"{w}/kp/kpm/{part}/01-fix.patch", "w").write(f"fix\n\ndiff --git a/{name} b/{name}\n--- a/{name}\n+++ b/{name}\n@@ -1 +1 @@\n-{'old' if fix == '+fixed' else 'other'}\n+fixed\n")
    open(w + "/kp/kpm/module/02-version.patch", "w").write("version\n\ndiff --git a/module/module.prop b/module/module.prop\n--- a/module/module.prop\n+++ b/module/module.prop\n"
                                                           f"@@ -1,2 +1,2 @@\n id=KPatch-Next\n-version=v1\n+version={version or 'v1-nms1'}\n")
    with zipfile.ZipFile(w + "/author.zip", "w") as z:
        for p in programs:
            z.writestr("bin/" + p, "author's " + p)
    good = open(w + "/author.zip", "rb").read()
    if served:
        open(w + "/author.zip", "ab").write(served)
    json.dump({"core": {"ref": "1.2", "sha": sha["KPatch-Next-EXP"]},
               "module": {"tag": "v1", "sha": sha["KPatch-Next-Module-EXP"], "asset": "m.zip", "sha256": hashlib.sha256(good).hexdigest()}}, open(w + "/.github/pins-kpm.json", "w"))
    os.makedirs(w + "/bin")
    stand = {"curl": f'[[ "$*" == *"/741afb7/KPatch-Next-Module-EXP/releases/download/v1/m.zip"* ]] || exit 22\nwhile [ "$1" != -o ]; do shift; done\ncp {w}/author.zip "$2"',
             "aarch64-linux-gnu-gcc": ":", "sudo": ":", "sleep": ":",
             "npx": '[ "$2" = pnpm@1.2.3 ] || exit 1\ncase "$3" in install) [[ "$*" == *--frozen-lockfile*--ignore-scripts* ]] ;; build) mkdir -p ../module/webroot && echo page > ../module/webroot/index.html ;; esac'}
    for name, text in stand.items():
        open(f"{w}/bin/{name}", "w").write("#!/bin/bash\n" + text + "\n")
        os.chmod(f"{w}/bin/{name}", 0o755)
    env = dict(os.environ, PATH=f"{w}/bin:{os.environ['PATH']}", GIT_CONFIG_COUNT="1", GIT_CONFIG_KEY_0=f"url.{w}/up/.insteadOf", GIT_CONFIG_VALUE_0="https://github.com/")
    r = subprocess.run(["bash", ".github/scripts/kpm_module.sh", "kp", "out"], cwd=w, env=env, capture_output=True, text=True)
    made = {}
    for f in glob.glob(w + "/out/*.zip"):
        with zipfile.ZipFile(f) as z:
            made = {os.path.basename(f): {n: z.read(n).decode() for n in z.namelist() if not n.endswith("/")}}
    shutil.rmtree(w)
    return r, made


r, made = kpm_build("good")
got = made.get("KPatch-Next-Module-EXP-v1-nms1.zip", {})
check(r.returncode == 0 and got.get("service.sh") == "fixed\n" and got.get("webroot/index.html") == "page\n", f"KPM module: our fixes and the page are in it {r.stderr[-300:]!r}")
check(got.get("bin/kpimg") == "fixed\n" and got.get("bin/kpatch") == "author's kpatch", "KPM module: our KPM host, the author's programs")
for label, kw, why in (("another file", {"served": b"x"}, "is not the pinned file"), ("a fix that does not fit", {"fix": "other"}, "does not fit"),
                       ("no version of ours", {"version": "v1.1"}, "the module's version is v1.1")):
    r, made = kpm_build(label, **kw)
    check(r.returncode != 0 and not made and why in r.stdout, f"KPM module, {label}: it stops {r.stdout[-200:]!r}")

# The dry run's plan: a manager with a missing kernel is left out.
w = tempfile.mkdtemp(prefix="release-test-")
os.makedirs(w + "/plan")
os.makedirs(w + "/bin")
names = [f"AK3_{c['model']}_{g}_{v}.zip" for _, g, _, v in MGRS for c in CONFIGS]
names.remove(f"AK3_{CONFIGS[0]['model']}_KSU_32767.zip")
for m, g, _, _ in MGRS:
    json.dump({"manager": m, "kernels": len(CONFIGS), "outputs": {"ksu_ref": "main", "ksu_sha": "a" * 40},
               "inputs": {"optimize_level": "O2", "enable_mlgo": True, "enable_afdo": "true", "enable_adios": True,
                          "enable_bore": False, "bore_default_on": True, "debug": None}}, open(f"{w}/plan/release-{g}.json", "w"))
open(w + "/bin/gh", "w").write("#!/bin/sh\ncat <<'X'\n" + "\n".join(names) + "\nX\n")
os.chmod(w + "/bin/gh", 0o755)
r = run(["bash", REPO + "/.github/scripts/preview_run.sh", "plan"],
        {"GITHUB_REPOSITORY": "o/r", "RUN_ID": "1", "GITHUB_OUTPUT": w + "/out", "PATH": w + "/bin:" + os.environ["PATH"]}, w)
out = dict(line.split("=", 1) for line in open(w + "/out")) if r.returncode == 0 else {}
res = {k: v["result"] for k, v in json.loads(out.get("builds", "{}")).items()}
check(res == {"ksun": "success", "ksu": "failure", "sukisu": "success", "bakasu": "success", "finasu": "success"}, f"dry run plan: {res}")
flags = json.loads(out.get("flags", "{}"))
check(flags.get("enable_afdo") is True and flags.get("enable_bore") is False and flags.get("debug") is False, f"dry run flags: {flags}")
shutil.rmtree(w)

# The old-release banner: only when newer releases have the same kernels for the same managers.
sys.path.insert(0, REPO + "/.github/scripts")
import release_banner as rb  # noqa: E402


def rel(i, day, *zips, pre=False):
    return {"id": i, "tag_name": f"nm{i}", "html_url": f"https://x/{i}", "published_at": f"2026-12-{day:02d}T00:00:00Z",
            "prerelease": pre, "assets": [f"AK3_{z}.zip" for z in zips] + ["SukiSU_35204_normal.apk", "00_NoMount-Module-v1.zip"]}


def old(*rels, models=None):
    return {i: [n["id"] for n in v] for i, v in rb.newer_with_all(rels, models).items()}


A, B = "OPlus-6.6", "OPlus-6.1-MTK"
check(old(rel(1, 1, f"{A}_KSUN_1"), rel(2, 2, f"{A}_BAKASU_2")) == {1: [], 2: []}, "banner: another manager does not make a release old")
check(old(rel(1, 1, f"{A}_KSU_1"), rel(2, 2, f"{A}_KSUN_2")) == {1: [], 2: []}, "banner: KSU and KSUN are told apart")
check(old(rel(1, 1, f"{A}_KSUN_1"), rel(2, 2, f"{A}_KSUN_2", f"{A}_KSU_2")) == {1: [2], 2: []}, "banner: same manager and kernel is old")
check(old(rel(1, 1, f"{A}_KSUN_1", f"{B}_KSUN_1"), rel(2, 2, f"{A}_KSUN_2")) == {1: [], 2: []}, "banner: a release with fewer kernels does not replace")
check(old(rel(1, 1, f"{A}_KSUN_1", f"{B}_KSUN_1"), rel(2, 2, f"{A}_KSUN_2"), models={A}) == {1: [2], 2: []}, "banner: a withdrawn kernel does not keep a release current")
check(old(rel(1, 1, f"{A}_KSUN_1", f"{A}_KSU_1"), rel(2, 2, f"{A}_KSUN_2"), rel(3, 3, f"{A}_KSU_3")) == {1: [3, 2], 2: [], 3: []}, "banner: two releases together replace one")
check(old(rel(1, 1, f"{A}_KSUN_1"), rel(2, 2, f"{A}_KSUN_2", pre=True)) == {1: [], 2: []}, "banner: a pre-release does not replace")
check(old(rel(1, 1), rel(2, 2, f"{A}_KSUN_2")) == {1: [], 2: []}, "banner: a release without kernels is left alone")
check(rb.kernels({"assets": ["AK3_OP13_android15-6.6.118_SUKISU_35196_NMS_1.36.14.zip"]}) == {("OP13", "SUKISU")}, "banner: long zip names")
b1 = rb.with_banner("Notes\n", [rel(2, 2)])
check(b1.endswith("\n\nNotes\n") and "[nm2](https://x/2)" in b1, "banner: links the newer release, keeps the notes")
b2 = rb.with_banner(b1.replace("\n", "\r\n"), [rel(3, 3)])
check(b2.count("old release") == 1 and "nm3" in b2 and "nm2" not in b2, "banner: replaced, not stacked")
check(rb.with_banner(b1, []) == "Notes\n", "banner: taken off when nothing newer is left")

# The release tag goes on the built commit; the branch tip only if GitHub refuses that.
def claim(refuse="", taken=()):
    w = tempfile.mkdtemp(prefix="release-test-")
    os.makedirs(w + "/bin")
    open(w + "/bin/gh", "w").write("""#!/bin/bash
case "$*" in
  *git/refs*) for a; do case $a in ref=*) r=${a##*/};; sha=*) s=${a#sha=};; esac; done
    if [[ " $TAKEN " == *" $r "* ]]; then echo "Reference already exists (HTTP 422)" >&2; exit 1; fi
    if [ "$s" = "$REFUSE" ]; then echo "Resource not accessible by integration (HTTP 403)" >&2; exit 1; fi
    echo "$r $s" >> "$LOG";;
  */commits/*) echo "$TIP";;
esac
""")
    os.chmod(w + "/bin/gh", 0o755)
    r = run(["bash", REPO + "/.github/scripts/claim_tag.sh"],
            {"TAG_BASE": "nm1-all", "REPO_OWNER": "o", "REPO_NAME": "r", "GITHUB_SHA": "b" * 40, "TIP": "f" * 40, "GITHUB_REF_NAME": "master",
             "GITHUB_ENV": w + "/env", "LOG": w + "/log", "REFUSE": refuse, "TAKEN": " ".join(taken), "PATH": w + "/bin:" + os.environ["PATH"]}, w)
    made, env = open(w + "/log").read().split() if os.path.exists(w + "/log") else [], open(w + "/env").read().strip()
    shutil.rmtree(w)
    return r.returncode, made, env


check(claim() == (0, ["nm1-all-r1", "b" * 40], "NEW_TAG=nm1-all-r1"), "tag: on the built commit when the branch moved")
check(claim(refuse="b" * 40) == (0, ["nm1-all-r1", "f" * 40], "NEW_TAG=nm1-all-r1"), "tag: on the branch tip when GitHub refuses")
check(claim(taken=["nm1-all-r1"]) == (0, ["nm1-all-r2", "b" * 40], "NEW_TAG=nm1-all-r2"), "tag: a taken number is skipped")

# What was switched off is not advertised, and SUSFS versions that differ are named per kernel.
w = workspace(MGRS[3:], [])
one = {"RN_ROOT_NAME": "BakaSU", "RN_KSU_REF": "main", "RN_KSU_RESOLVED_HASH": "a" * 40, "RN_MGR_RELEASES": "https://x"}
t = notes(w, dict(one, SUSFS_VER="", RN_ENABLE_BORE="false", RN_ENABLE_ADIOS="false"))
check(not re.search("BORE|ADIOS|play-integrity", t), "notes: features that are off are left out")
t = notes(w, dict(one, SUSFS_VER="", RN_SUSFS_PER="5.10: v2.4.1 · 6.6: v2.4.0"))
check("| SUSFS | 5.10: v2.4.1 · 6.6: v2.4.0 |" in t, "notes: SUSFS versions that differ are listed")
shutil.rmtree(w)

# The OnePlus 16 guides are written by hand: same kernel name and boot image as the release.
stock = re.search(r"OP16_\S+?\.img", open(REPO + "/.github/scripts/op16_boot.sh", encoding="utf-8").read())[0]
for f in ("oneplus16.md", "oneplus16_zh.md"):
    guide = open(f"{REPO}/docs/{f}", encoding="utf-8").read()
    check(OP16_UNAME in guide and set(re.findall(r"OP16_\S+?\.img", guide)) == {stock}, f"docs/{f}: the kernel name and stock boot.img of the release")

# Only one of the two OnePlus 16 kernels picked.
for gone, want, wrong in (("OPlus-6.18", "the stock kernel with root and SUSFS. Once", "Root only"), ("OPlus-6.18-SUSFS", "the stock kernel with root. Once", "OPlus-6.18-SUSFS")):
    w = workspace(MGRS[3:4], [])
    os.remove(f"{w}/downloaded-artifacts/AK3_{gone}_BAKASU_35348.zip")
    t = notes(w, one)
    check(want in t and wrong not in t and "Start with the root only" not in t and "请先刷仅 root" not in t, f"notes: without {gone} the other one has the right label")
    t = notes(w, {"RN_COMBINED": json.dumps([{"name": "BakaSU", "tag": "BAKASU", "ref": "main", "sha": "a" * 40}]), "RN_ROOT_NAME": "x"})
    check(want in t and ("[root only](" in t) == (gone != "OPlus-6.18") and ("[SUSFS](" in t) == (gone == "OPlus-6.18"), f"combined: without {gone} too")
    shutil.rmtree(w)

# A kernel missing from the run stops the release, and so does a release with only test kernels.
with open(REPO + "/.github/workflows/release.yml", encoding="utf-8") as f:
    flow = f.read()
keep = textwrap.dedent(re.search(r"Keep only the released managers' files\n +run: \|\n(.*?)\n\n", flow, re.S)[1])
for case, configs, drop, says in (("a full set passes", CONFIGS, None, ""), ("a missing kernel stops it", CONFIGS, "OPlus-6.6", "OPlus-6.6 (KSU)"),
                                  ("only OnePlus 16 kernels stop it", [c for c in CONFIGS if c.get("bare")], None, "only OnePlus 16")):
    w = workspace(MGRS[:2], [])
    os.makedirs(w + "/matrices")
    for tag in ("KSUN", "KSU"):
        json.dump(configs, open(f"{w}/matrices/matrix-{tag}.json", "w"))
    if drop:
        os.remove(f"{w}/downloaded-artifacts/AK3_{drop}_KSU_32767.zip")
    r = subprocess.run(["bash", "-c", keep], cwd=w, env=dict(os.environ, MGR_TAGS="KSUN KSU"), capture_output=True, text=True)
    check((r.returncode != 0) == bool(says) and says in r.stdout, f"release: {case}")
    shutil.rmtree(w)
check(flow.index("Keep only the released") < flow.index("claim_tag.sh") < flow.index("downloads_index.sh"), "release: the tag is taken after those checks, before its first use")

# The SukiSU app: GitHub or one host failing leaves the others.
for case, env, want in (("GitHub's release list is down", {"LIST": "1"}, "could not be read"), ("half a file from Codeberg", {"HALF": "1"}, "upstream release")):
    w = tempfile.mkdtemp(prefix="release-test-")
    shutil.copytree(REPO + "/.github/scripts", w + "/scripts")
    os.makedirs(w + "/bin")
    open(w + "/scripts/apk_signer_digest.py", "w").write("import sys\nsys.exit(open(sys.argv[1]).read() != 'good')\n")
    for f, text in (("sleep", ""), ("gh", """case "$*" in
  "release list"*) [ -z "$LIST" ] || exit 1; echo v1;;
  "release view manager-ci"*) [ -n "$LIST" ] || echo SukiSU_Nova_v1_100-release.apk;;
  "release download"*) while [ $# -gt 0 ]; do case "$1" in --pattern) f=$2;; --dir) d=$2;; --clobber) c=1;; esac; shift; done
    [ -n "$c" ] || [ ! -e "$d/$f" ] || { echo "already exists" >&2; exit 1; }; printf good > "$d/$f";;
esac"""), ("curl", """for a; do [ "$p" != -o ] || o=$a; p=$a; done
case "$*" in
  *codeberg*/api/*manager-ci*) echo '{"assets": [{"name": "SukiSU_Nova_v1_100-release.apk"}]}';;
  *codeberg*/download/*) [ -z "$HALF" ] || { printf go > "$o"; exit 0; }; printf good > "$o";;
  *) exit 22;;
esac""")):
        open(f"{w}/bin/{f}", "w").write("#!/bin/bash\n" + text + "\n")
        os.chmod(f"{w}/bin/{f}", 0o755)
    r = subprocess.run(["bash", w + "/scripts/fetch_manager_sukisu.sh"], cwd=w, capture_output=True, text=True, env=dict(
        os.environ, LIST="", HALF="", GITHUB_REPOSITORY="", **{"PATH": w + "/bin:" + os.environ["PATH"], "DRIVER_VER": "100", "KSU_REF": "main", "KSU_SHA": "", "GH_TOKEN": "x",
                                                              "GITHUB_ENV": w + "/env"}) | env)
    got = open(w + "/env").read() if os.path.exists(w + "/env") else r.stdout + r.stderr
    check(os.path.exists(w + "/managers/SukiSU_100_normal.apk") and want in got, f"SukiSU app: {case}, it still comes")
    shutil.rmtree(w)

# The OnePlus 16 boot images: the stock image with another kernel in it.
def fake_kernel(size, name=b"6.18.21-x"):
    return (b"\0" * 56 + b"ARMd" + b"Linux version " + name + b" (").ljust(size, b"k")


def fake_boot(kernel, total=65536, ramdisk=0):
    body = 4096 + (len(kernel) + 4095) // 4096 * 4096
    img = (b"ANDROID!" + struct.pack("<II", len(kernel), ramdisk) + b"\0" * 24 + struct.pack("<I", 4)).ljust(4096, b"h") + kernel
    footer = (b"AVBf" + b"\0" * 8 + struct.pack(">QQQ", body, body, 100)).ljust(64, b"\0")
    return (img.ljust(body, b"\0") + b"v" * 100).ljust(total - 64, b"\0") + footer


w = tempfile.mkdtemp(prefix="release-test-")
for case, stock, kernel, want in (
        ("a smaller kernel", fake_boot(fake_kernel(9000)), fake_kernel(5000), True), ("a bigger kernel", fake_boot(fake_kernel(9000)), fake_kernel(20001), True),
        ("another kernel version", fake_boot(fake_kernel(9000)), fake_kernel(5000, b"6.12.69-x"), False),
        ("a kernel too big for the partition", fake_boot(fake_kernel(9000)), fake_kernel(62000), False),
        ("a packed kernel", fake_boot(fake_kernel(9000)), b"\x04\x22" + fake_kernel(5000), False),
        ("a stock image with a ramdisk", fake_boot(fake_kernel(9000), ramdisk=1), fake_kernel(5000), False)):
    open(w + "/stock.img", "wb").write(stock)
    with zipfile.ZipFile(w + "/AK3_M_KSU_1.zip", "w") as z:
        z.writestr("Image", kernel)
    r = subprocess.run([sys.executable, "-I", REPO + "/.github/scripts/op16_boot.py", w + "/stock.img", w + "/AK3_M_KSU_1.zip"], capture_output=True, text=True)
    made = open(w + "/boot_M_KSU_1.img", "rb").read() if os.path.exists(w + "/boot_M_KSU_1.img") else b""
    check((r.returncode == 0 and made == fake_boot(kernel)) if want else (r.returncode != 0 and not made and "::error::" in r.stderr),
          f"boot image: {case} {'is put in' if want else 'is refused'}")
    if made:
        os.remove(w + "/boot_M_KSU_1.img")
shutil.rmtree(w)
for case, configs, want in (("no OnePlus 16 kernel, nothing to do", [c for c in CONFIGS if not c.get("bare")], 0), ("a wrong stock boot.img stops the release", CONFIGS, 1)):
    w = tempfile.mkdtemp(prefix="release-test-")
    os.makedirs(w + "/.github")
    shutil.copytree(REPO + "/.github/scripts", w + "/.github/scripts")
    os.makedirs(w + "/downloaded-artifacts")
    os.makedirs(w + "/bin")
    json.dump(configs, open(w + "/downloaded-artifacts/matrix.json", "w"))
    open(w + "/downloaded-artifacts/AK3_OPlus-6.18_KSU_1.zip", "w").close()
    open(w + "/bin/gh", "w").write(f"#!/bin/sh\necho bad > downloaded-artifacts/{STOCK_BOOT}\n")
    open(w + "/bin/sleep", "w").write("#!/bin/sh\n")
    for f in ("gh", "sleep"):
        os.chmod(f"{w}/bin/{f}", 0o755)
    r = subprocess.run(["bash", w + "/.github/scripts/op16_boot.sh"], capture_output=True, text=True,
                       env=dict(os.environ, PATH=w + "/bin:" + os.environ["PATH"], GITHUB_REPOSITORY="o/r", GITHUB_ENV=w + "/env"))
    check(r.returncode == want and ("could not get the stock boot.img" in r.stdout) == bool(want), f"boot image: {case}")
    shutil.rmtree(w)

# A draft that lacks files says so in its title.
for refuse in ("", "00_CHECKSUMS.txt"):
    w = workspace(MGRS[:1], [])
    os.makedirs(w + "/bin")
    open(w + "/release_notes.md", "w").close()
    open(w + "/bin/gh", "w").write("""#!/bin/bash
[ "$2" != upload ] || [ "$4" != "$REFUSE" ] || exit 1
while [ $# -gt 0 ]; do [ "$1" != --title ] || echo "$2" > title; shift; done
""")
    os.chmod(w + "/bin/gh", 0o755)
    r = subprocess.run(["bash", ".github/scripts/publish_release.sh"], cwd=w, capture_output=True, text=True, env=dict(
        os.environ, PATH=w + "/bin:" + os.environ["PATH"], REFUSE=refuse, GITHUB_SHA="b" * 40, GITHUB_REPOSITORY="o/r", GITHUB_REF_NAME="master",
        REPO_OWNER="o", REPO_NAME="r", NEW_TAG="t", RELEASE_TITLE="T", GITHUB_SERVER_URL="x", GITHUB_STEP_SUMMARY=w + "/sum"))
    check(open(w + "/title").read().strip() == ("INCOMPLETE, do not publish: T" if refuse else "T") and (r.returncode != 0) == bool(refuse),
          "publish: " + ("a failed upload leaves the draft marked" if refuse else "a full draft gets its title"))
    shutil.rmtree(w)

# Only an APK with one v2 signature is accepted, like the drivers do.
def signer(*ids):
    pre = lambda b: struct.pack("<I", len(b)) + b
    v2 = pre(pre(pre(pre(b"") + pre(pre(b"cert")))))
    pairs = b"".join(struct.pack("<QI", len(v2) + 4, i) + v2 for i in ids)
    size = struct.pack("<Q", len(pairs) + 24)
    block = size + pairs + size + b"APK Sig Block 42"
    with tempfile.NamedTemporaryFile(suffix=".apk") as f:
        f.write(block + b"PK\x05\x06" + b"\0" * 12 + struct.pack("<IH", len(block), 0))
        f.flush()
        r = subprocess.run([sys.executable, REPO + "/.github/scripts/apk_signer_digest.py", f.name], capture_output=True, text=True)
    return r.stdout.split()[:1]


check(signer(0x7109871A, 0x42726577) == [hashlib.sha256(b"cert").hexdigest()], "signer: v2 and padding")
check(signer(0x7109871A, 0xF05368C0) == [] == signer(0xF05368C0) == signer(0x7109871A, 0x7109871A), "signer: v3 or a second v2 block is refused")

fetched = re.search(r'pattern: "\{([^}]*)\}\*"', open(REPO + "/.github/workflows/release.yml", encoding="utf-8").read()).group(1).split(",")
listed = re.findall(r'ART \+ "/(\w+_)\*\.zip"', open(REPO + "/.github/scripts/release_notes.py", encoding="utf-8").read())
check(len(listed) > 3 and set(listed) <= set(fetched), f"release: every ZIP in the notes is downloaded for it {listed}")

print(f"{len(fails)} failed")
sys.exit(1 if fails else 0)
