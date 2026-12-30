#!/usr/bin/env python3
"""Marks a release as old once newer ones carry all its kernels for the same root managers.

A release's kernels are the (model, manager) pairs in its AK3 zip names. Drafts and
pre-releases never make another release old. Kernels that have no config any more
are ignored, or a release that carries one would never be marked. DRY_RUN=1 only prints.
"""
import glob
import json
import os
import re
import subprocess

AK3 = re.compile(r"^AK3_([^_]+)_(?:.*_)?(KSUN|KSU|SUKISU|BAKASU|FINASU)_\d+(?:_.*)?\.zip$")
MARK = "**This is an old release.**"
OLD = re.compile(r"\A> \[!CAUTION\]\r?\n> " + re.escape(MARK) + r"[^\n]*\n+")


def kernels(release):
    return {m.groups() for a in release["assets"] if (m := AK3.match(a))}


def newer_with_all(releases, models=None):
    """{id: the newest releases that replace it, or [] when it is not replaced}"""
    out, newest = {}, {}
    for r in sorted(releases, key=lambda r: r["published_at"], reverse=True):
        have = {k for k in kernels(r) if models is None or k[0] in models}
        covered = have and all(k in newest for k in have)
        out[r["id"]] = list({newest[k]["id"]: newest[k] for k in sorted(have)}.values()) if covered else []
        if not r["prerelease"]:
            for k in have:
                newest.setdefault(k, r)
    return out


def with_banner(body, newer):
    body = OLD.sub("", body or "")
    if not newer:
        return body
    links = ", ".join(f"[{r['tag_name']}]({r['html_url']})" for r in newer)
    return f"> [!CAUTION]\n> {MARK} Get the newest kernels here: {links}\n\n{body}"


def gh(*args, data=None):
    return subprocess.run(["gh", "api", *args], input=data, check=True, text=True, stdout=subprocess.PIPE).stdout


def main():
    repo = os.environ["REPO"]
    rows = gh("--paginate", f"repos/{repo}/releases?per_page=100", "--jq",
              '.[] | select(.draft | not) | select(.tag_name | startswith("nm"))'
              " | {id, tag_name, html_url, published_at, prerelease, assets: [.assets[].name]} | @json")
    releases = [json.loads(line) for line in rows.splitlines()]
    models = {os.path.basename(f)[:-5] for f in glob.glob("configs/*.json")}
    if not models:
        raise SystemExit("no configs/ here")
    replaced = newer_with_all(releases, models)
    for r in releases:
        # The list cuts long notes, so read each body on its own before writing it back.
        path = f"repos/{repo}/releases/{r['id']}"
        body = json.loads(gh(path))["body"] or ""
        new = with_banner(body, replaced[r["id"]])
        if new == body:
            continue
        if not os.environ.get("DRY_RUN"):
            gh("-X", "PATCH", path, "--input", "-", data=json.dumps({"body": new}))
        print(r["tag_name"], "is old, see " + ", ".join(n["tag_name"] for n in replaced[r["id"]]) if replaced[r["id"]] else "is current")


if __name__ == "__main__":
    main()
