#!/usr/bin/env python3
"""The What changed list of a release: this build compared with the last release of the same kind.
usage: changelog.py [LAST_TAG]   (none: the newest patches). Reads downloaded-artifacts/."""
import glob
import json
import os
import re
import subprocess
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.dont_write_bytecode = True
import source_trees  # noqa: E402

KP = "Bouteillepleine/kernel_patches"
MOST = 6
# Work on the checks themselves changes no kernel.
NOT_KERNEL = re.compile(r"(ci|checks?|docs?|readme|tests?)\b|(patch|\w+) check\b|stricter checks|remove unused", re.I)
NAMES = {"KSUN": "KernelSU Next", "KSU": "KernelSU", "SUKISU": "SukiSU", "BAKASU": "BakaSU", "FINASU": "FinaSU"}


def out(*cmd):
    return subprocess.run(cmd, check=True, stdout=subprocess.PIPE, text=True).stdout


def patches(commits):
    """One title per change on the main line, newest first."""
    by, found = {c["sha"]: c for c in commits}, []
    c = commits[-1] if commits else None
    while c:
        head, _, body = c["commit"]["message"].partition("\n\n")
        if head.startswith("Merge pull request"):
            branch = by.get(c["parents"][1]["sha"])
            head = body.split("\n")[0] or (branch["commit"]["message"].split("\n")[0] if branch else "")
        head = re.sub(r" \(#\d+\)$", "", head.strip())
        if head and not NOT_KERNEL.match(head):
            found.append(head)
        c = by.get(c["parents"][0]["sha"]) if c["parents"] else None
    return found


def drivers(names):
    return {m[1]: m[2] for m in (re.fullmatch(r"AK3_.+_([A-Z]+)_(\d+)\.zip", n) for n in names) if m}


def sources(text):
    with tempfile.NamedTemporaryFile("w", suffix=".xml") as f:
        f.write(text)
        f.flush()
        return {p["name"]: p["rev"] for p in source_trees.projects(f.name) if p["asset"] and p["name"] != "AnyKernel3"}


def main(last):
    new = os.environ.get("RN_PATCHES_REF") or "main"
    lines, old = [], ""
    kernels = json.load(open("downloaded-artifacts/matrix.json", encoding="utf-8"))
    if last:
        rel = json.loads(out("gh", "release", "view", last, "--repo", os.environ["GITHUB_REPOSITORY"], "--json", "name,assets"))
        out("git", "fetch", "-q", "--depth", "1", "origin", "refs/tags/" + last)
        before = drivers(a["name"] for a in rel["assets"])
        now = drivers(os.path.basename(z) for z in glob.glob("downloaded-artifacts/AK3_*.zip"))
        moved = [f"{NAMES.get(k, k)} {before[k]} → {v}" for k, v in now.items() if before.get(k, v) != v]
        for name, a, b in (("NoMount", re.match(r"nm([\d.]+)-", last), os.environ.get("NOMOUNT_VERSION")),
                           ("SUSFS", re.search(r"SUSFS (v[\d.]+)", rel["name"]), os.environ.get("SUSFS_VER"))):
            if a and b and a[1] != b:
                moved.append(f"{name} {a[1]} → {b}")
        if moved:
            lines.append("Updated: " + ", ".join(moved))
        newer = []
        for c in kernels:
            path = "manifests/" + c["manifest"]
            was = subprocess.run(["git", "show", "FETCH_HEAD:" + path], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True)
            if was.returncode == 0 and sources(was.stdout) != sources(open(path, encoding="utf-8").read()):
                newer.append(c["model"].replace("OPlus-", ""))
        if newer:
            lines.append("Newer kernel source: " + ", ".join(sorted(set(newer))))
        old = json.loads(out("git", "show", "FETCH_HEAD:.github/pins.json"))["kernel_patches"]["sha"]
    if old:
        got = json.loads(out("gh", "api", f"repos/{KP}/compare/{old}...{new}?per_page=250"))["commits"]
    else:
        got = json.loads(out("gh", "api", f"repos/{KP}/commits?sha={new}&per_page=60"))[::-1]
    titles = patches(got)
    if not any(c.get("kpm") is True for c in kernels):
        titles = [t for t in titles if not t.startswith("kpm:")]
    room = MOST - len(lines)
    lines += titles[:room]
    if old and len(titles) > room:
        lines.append(f"[{len(titles) - room} more](https://github.com/{KP}/compare/{old[:12]}...{new[:12]})")
    if old and not lines:
        lines = ["No kernel changes, rebuilt only"]
    print("\n".join("- " + x for x in lines))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "")
