#!/usr/bin/env python3
"""Every downloaded source and toolchain has to be the git tree of its pinned commit.

The servers pack a new archive for each download, so a checksum of the file is no use. The
tree hash git itself keeps for the commit is the same for every copy; the known ones are in
.github/source-trees.json.

usage: source_trees.py --update     ask git for the trees of new pins, drop the unused ones
       source_trees.py --check      every pin of every manifest and config is recorded
       source_trees.py NAME@REV[/FOLDER] STRIP ARCHIVE...    compare a download
"""
import glob
import hashlib
import json
import os
import re
import subprocess
import sys
import tarfile
import tempfile
import xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor

REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../.."))
KNOWN = REPO + "/.github/source-trees.json"
SHA = re.compile(r"[0-9a-f]{40}")
TOOLCHAINS = {"clang/host/linux-x86": "clang", "prebuilts/rust": "rust", "prebuilts/clang-tools": "clang-tools",
              "prebuilts/build-tools": "build-tools", "AnyKernel3": "AnyKernel3"}


def known():
    with open(KNOWN, encoding="utf-8") as f:
        return json.load(f)


def projects(manifest):
    """name, path, git, url, strip, rev, label (of a toolchain) and asset (in source-cache) of each project."""
    root = ET.parse(manifest).getroot()
    remotes = {r.get("name"): r.get("fetch").rstrip("/") for r in root.findall("remote")}
    default = root.find("default")
    default = {} if default is None else default.attrib
    for p in root.findall("project"):
        name, rev = p.get("name"), p.get("revision", default.get("revision"))
        base = remotes.get(p.get("remote", default.get("remote"))) or ""
        git = f"{base}/{name}"
        if "github.com" in base:
            host, url, strip = "gh", f"{git}/archive/{rev}.tar.gz", 1
        elif "googlesource.com" in base:
            host, url, strip = "aosp", f"{git}/+archive/{rev}.tar.gz", 0
        elif "git.codelinaro.org" in base:
            host, url, strip = "clo", f"{git}/-/archive/{rev}.tar.gz", 1
        else:
            continue
        label = next((v for k, v in TOOLCHAINS.items() if k in name), None)
        asset = None if label or not SHA.fullmatch(rev or "") else f"src-{host}-{name.replace('/', '_')}-{rev}.tar.gz"
        yield {"name": name, "path": p.get("path", name), "git": git, "url": url, "strip": strip, "rev": rev,
               "label": label, "asset": asset, "node": p}


def folder(project, config):
    """The one version a config builds with, out of a clang or rust project that holds several."""
    tool = config.get({"clang": "c_compiler", "rust": "rust_compiler"}.get(project["label"], "")) or ""
    keep = tool[len(project["path"]) + 1:-4] if tool.startswith(project["path"] + "/") and tool.endswith("/bin") else ""
    return keep if re.fullmatch(r"[\w.-]+(/[\w.-]+)?", keep) else ""


def pins():
    """NAME@REV[/FOLDER] -> its git address."""
    out = {}
    configs = {}
    for f in glob.glob(REPO + "/configs/*.json"):
        with open(f, encoding="utf-8") as fh:
            c = json.load(fh)
        configs.setdefault(c["manifest"], []).append(c)
    for f in glob.glob(REPO + "/manifests/*.xml"):
        for p in projects(f):
            key = f"{p['name']}@{p['rev']}"
            out[key] = p["git"]
            for c in configs.get(os.path.basename(f), []):
                if folder(p, c):
                    out[f"{key}/{folder(p, c)}"] = p["git"]
    return out


def ask_git(item):
    key, url = item
    rev, _, sub = key.split("@", 1)[1].partition("/")
    with tempfile.TemporaryDirectory() as w:
        def git(*a):
            return subprocess.run(["git", "-C", w, *a], check=True, capture_output=True, text=True, timeout=300).stdout.strip()
        git("init", "-q")
        git("remote", "add", "origin", url)
        git("config", "remote.origin.promisor", "true")
        git("config", "remote.origin.partialclonefilter", "tree:0")
        git("fetch", "-q", "--depth", "1", "--filter=tree:0", "origin", rev)
        if git("rev-parse", "FETCH_HEAD") != rev:
            raise SystemExit(f"{url} answered with another commit than {rev}")
        return git("rev-parse", f"{rev}:{sub}")


def tree_of(archive, strip, sub=""):
    """The git tree hash of an unpacked archive, or of one folder in it."""
    top = {}
    with tarfile.open(fileobj=archive, mode="r|") as tar:
        for m in tar:
            parts = [p for p in m.name.split("/") if p not in ("", ".")][strip:]
            if not parts or m.isdir() or (sub and not "/".join(parts).startswith(sub + "/")):
                continue
            if m.issym():
                data = os.fsencode(m.linkname)
                entry = b"120000", hashlib.sha1(b"blob %d\0" % len(data) + data).digest()
            elif m.isreg():
                h, f = hashlib.sha1(b"blob %d\0" % m.size), tar.extractfile(m)
                while block := f.read(1 << 20):
                    h.update(block)
                entry = b"100755" if m.mode & 0o100 else b"100644", h.digest()
            else:
                raise ValueError(f"{m.name} is neither a file nor a link")
            at = top
            for p in parts[:-1]:
                at = at.setdefault(p, {})
            at[parts[-1]] = entry
    for p in sub.split("/") if sub else ():
        top = top.get(p, {})

    def digest(node):
        rows = []
        for name, v in node.items():
            n = os.fsencode(name)
            # git sorts a folder as if its name ended in a slash
            rows.append((n + b"/", b"40000 " + n + b"\0" + digest(v)) if isinstance(v, dict) else (n, v[0] + b" " + n + b"\0" + v[1]))
        body = b"".join(r for _, r in sorted(rows))
        return hashlib.sha1(b"tree %d\0" % len(body) + body).digest()
    return digest(top).hex()


def compare(key, strip, files):
    want = known().get(key)
    if not want:
        return f"{key} has no recorded tree, run source_trees.py --update"
    unpack = subprocess.Popen(["bash", "-c", 'set -o pipefail; cat "$@" | $(command -v pigz || echo gzip) -dc', "-", *files], stdout=subprocess.PIPE)
    got = tree_of(unpack.stdout, strip, key.split("@", 1)[1].partition("/")[2])
    if unpack.wait():
        return f"{key}: the archive is damaged"
    return "" if got == want else f"{key} is not the pinned source: tree {got}, git has {want}"


def main(argv):
    if argv == ["--update"]:
        have = known() if os.path.exists(KNOWN) else {}
        want = pins()
        new = [(k, u) for k, u in want.items() if k not in have]
        with ThreadPoolExecutor(8) as pool:
            have.update(zip([k for k, _ in new], pool.map(ask_git, new)))
        with open(KNOWN, "w", encoding="utf-8") as f:
            json.dump({k: have[k] for k in sorted(want)}, f, indent=2)
            f.write("\n")
        print(f"{len(want)} trees, {len(new)} new")
        return 0
    if argv == ["--check"]:
        have, want = known(), set(pins())
        for k in sorted(want - have.keys()):
            print(f"::error::{k} has no recorded tree, run source_trees.py --update")
        bad = [k for k, v in have.items() if not SHA.fullmatch(v)]
        print(f"{len(want)} pinned sources, {len(want - have.keys())} without a tree")
        return 1 if want - have.keys() or bad else 0
    if len(argv) < 3:
        print(__doc__, file=sys.stderr)
        return 2
    wrong = compare(argv[0], int(argv[1]), argv[2:])
    print(f"::error::{wrong}" if wrong else f"{argv[0]}: tree matches git")
    return 1 if wrong else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
