#!/usr/bin/env python3
"""Put the pinned sources of a manifest that source-cache lacks into it, once they match git.
Builds only read that release. usage: mirror_sources.py MANIFEST"""
import json
import os
import subprocess
import sys
import tempfile
import time
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.dont_write_bytecode = True
import source_trees  # noqa: E402

REPO = os.environ["GITHUB_REPOSITORY"]
TAG = "source-cache"


def gh(*args):
    return subprocess.run(["gh", *args], check=True, stdout=subprocess.PIPE, text=True).stdout


found = gh("api", "--paginate", f"repos/{REPO}/releases", "--jq", f'.[] | select(.tag_name == "{TAG}") | .id').split()
if not found:
    print(f"::warning::no {TAG} release, sources not mirrored")
    sys.exit(0)
assets = [json.loads(line) for line in gh("api", "--paginate", f"repos/{REPO}/releases/{found[0]}/assets?per_page=100",
                                          "--jq", ".[] | {id, name, state, updated_at}").splitlines()]
have = {a["name"] for a in assets if a["state"] == "uploaded"}
for a in assets:
    # A cut-off upload holds the name for good. No source takes an hour to upload.
    age = time.time() - datetime.fromisoformat(a["updated_at"].replace("Z", "+00:00")).timestamp()
    if a["state"] != "uploaded" and age > 3600:
        gh("api", "-X", "DELETE", f"repos/{REPO}/releases/assets/{a['id']}")

bad = 0
for p in source_trees.projects(sys.argv[1]):
    if not p["asset"] or p["asset"] in have:
        continue
    with tempfile.TemporaryDirectory() as w:
        file = f"{w}/{p['asset']}"
        if subprocess.run(["curl", "-fsSL", "--proto", "=https", "--retry", "3", "--retry-delay", "10", "-o", file, p["url"]]).returncode:
            print(f"::warning::{p['name']} did not download, not mirrored")
            continue
        wrong = source_trees.compare(f"{p['name']}@{p['rev']}", p["strip"], [file])
        if wrong:
            print(f"::error::{wrong}")
            bad = 1
        elif os.path.getsize(file) >= 2 << 30:
            print(f"{p['asset']} is too big for a release file")
        elif subprocess.run(["gh", "release", "upload", TAG, file, "--repo", REPO]).returncode:
            print(f"{p['asset']}: not uploaded, most likely another job was first")
        else:
            print(f"{p['asset']}: mirrored")
sys.exit(bad)
