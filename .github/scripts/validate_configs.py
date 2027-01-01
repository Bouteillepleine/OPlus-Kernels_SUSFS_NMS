#!/usr/bin/env python3
"""Validate the configs/ and manifests/ inventory."""

from __future__ import annotations

import json
import re
import sys
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path

REQUIRED_FIELDS = (
    "model",
    "soc",
    "branch",
    "manifest",
    "android_version",
    "kernel_version",
    "os_version",
)


def split_names(text: str) -> list[str]:
    return re.split(r", (?![^(]*\))", text)


def readme_devices(path: Path) -> dict[str, list[str]]:
    """Kernel name -> the phones the Kernels list of the README has under it, brand included."""
    out: dict[str, list[str]] = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        m = re.match(r"\*\*`(OPlus-[^`]+)`\*\* · .*?<br>(.+)$", line)
        if m:
            brands = (part.split(" ", 1) for part in m[2].split("<br>"))
            out[m[1]] = [f"{brand} {n}" for brand, names in brands for n in split_names(names)]
    return out


def check_configs(root: Path, errors: list[str]) -> dict[str, str]:
    """Return manifest filename -> os_version of the configs that use it."""
    configs_dir = root / "configs"
    configs = sorted(configs_dir.glob("*.json"))
    if not configs:
        errors.append("configs/ contains no JSON configurations")

    # set-op-model collects configs/**/*.json, so a stray subfolder would build.
    for path in sorted(configs_dir.glob("*/**/*.json")):
        errors.append(f"{path.relative_to(root).as_posix()}: configs must sit directly in configs/")

    manifest_os: dict[str, str] = {}
    readme = readme_devices(root / "README.md")
    unames = re.sub(r" +", " ", (root / "docs" / "uname.md").read_text(encoding="utf-8"))

    for path in configs:
        rel = path.relative_to(root).as_posix()
        if path.is_symlink() or not path.is_file():
            errors.append(f"{rel}: not a regular file")
            continue
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except Exception as exc:
            errors.append(f"{rel}: invalid JSON: {exc}")
            continue
        if not isinstance(data, dict):
            errors.append(f"{rel}: not a JSON object")
            continue

        for field in REQUIRED_FIELDS:
            value = data.get(field)
            if not isinstance(value, str) or not value.strip():
                errors.append(f"{rel}: {field} must be a non-empty string")

        os_version = data.get("os_version")
        if not isinstance(os_version, str) or not re.fullmatch(r"A\d+", os_version):
            errors.append(f"{rel}: os_version must look like 'A16'")

        # A17 is only the 6.18 kernels, which take their own AnyKernel3.
        elif os_version != ("A17" if data.get("kernel_version") == "6.18" else "A16"):
            errors.append(f"{rel}: os_version {os_version} is the wrong one for {data.get('kernel_version')}")

        # A -SUSFS config is a second build of the same kernel.
        kernel = path.stem.removesuffix("-SUSFS")

        # set-op-model selects devices on .model, so it has to be the filename.
        if data.get("model") != path.stem:
            errors.append(f"{rel}: model must be {path.stem!r}")

        # The release notes take the phones from covers, the README lists them by hand.
        if split_names(data.get("covers") or "") != readme.get(kernel):
            errors.append(f"{rel}: covers and the README's Kernels list have different phones")

        # Name and build date must come from the same stock kernel.
        stock = f'-{data.get("android_version")}-{data.get("uname")}</code> | <code>#1 SMP PREEMPT {" ".join(str(data.get("ktimestamp")).split())}</code>'
        if stock not in unames:
            errors.append(f"{rel}: no stock kernel in docs/uname.md has this uname and ktimestamp")

        if data.get("zyc_compiler") and not re.fullmatch(r"[0-9a-f]{64}", str(data.get("zyc_sha256"))):
            errors.append(f"{rel}: zyc_compiler needs its zyc_sha256")

        # The KMI check needs the symbols the stock modules import.
        imports = root / ".github" / "kmi" / f"{kernel}.tsv"
        if not imports.is_file() or not re.search(r"^[0-9a-f]{8}\t\S+\t(gpl|any)\t\S+\t\S+$", imports.read_text(encoding="utf-8"), re.M):
            errors.append(f"{rel}: {imports.relative_to(root).as_posix()} is missing or has no symbols")

        manifest = data.get("manifest")
        if (
            not isinstance(manifest, str)
            or not manifest.endswith(".xml")
            or Path(manifest).name != manifest
        ):
            errors.append(f"{rel}: manifest must be a local .xml filename")
        else:
            target = root / "manifests" / manifest
            if target.is_symlink() or not target.is_file():
                errors.append(f"{rel}: missing manifest {target.relative_to(root).as_posix()}")
            manifest_os.setdefault(manifest, str(os_version))

    return manifest_os


def check_manifests(root: Path, errors: list[str], manifest_os: dict[str, str]) -> int:
    manifests_dir = root / "manifests"
    paths = sorted(manifests_dir.glob("*.xml"))
    if not paths:
        errors.append("manifests/ contains no XML manifests")
    for path in sorted(manifests_dir.glob("*/**/*.xml")):
        errors.append(f"{path.relative_to(root).as_posix()}: manifests must sit directly in manifests/")

    # kernel-source-sync resolves the mirror asset as {label}-{revision}.tar.gz,
    # so a stray AnyKernel3 revision misses the toolchain cache and only falls
    # back to a direct download on runs of four devices or fewer. Checked per
    # os_version: A17's raw 6.18 Image needs AnyKernel3@op16, which A16 does not.
    ak3_by_os: dict[str, dict[str, list[str]]] = {}
    # A manifest no config uses is held to the fleet's usual AnyKernel3.
    usual_os = Counter(manifest_os.values()).most_common(1)[0][0] if manifest_os else ""

    for path in paths:
        rel = path.relative_to(root).as_posix()
        ak3 = ak3_by_os.setdefault(manifest_os.get(path.name, usual_os), {})
        if path.is_symlink() or not path.is_file():
            errors.append(f"{rel}: not a regular file")
            continue
        try:
            document = ET.parse(path)
        except Exception as exc:
            errors.append(f"{rel}: invalid XML: {exc}")
            continue
        if document.getroot().tag != "manifest":
            errors.append(f"{rel}: XML root must be <manifest>")
            continue
        for project in document.getroot().iter("project"):
            if project.get("name") == "AnyKernel3":
                ak3.setdefault(project.get("revision") or "<unset>", []).append(rel)

    for ak3 in ak3_by_os.values():
        if len(ak3) <= 1:
            continue
        majority = max(ak3, key=lambda rev: len(ak3[rev]))
        for revision, users in sorted(ak3.items()):
            if revision == majority:
                continue
            for rel in users:
                errors.append(
                    f"{rel}: AnyKernel3 revision {revision!r} differs from "
                    f"{majority!r} used by {len(ak3[majority])} other manifest(s)"
                )

    return len(paths)


def main() -> int:
    root = Path(__file__).resolve().parents[2]
    errors: list[str] = []

    susfs = {f: json.loads((root / ".github" / f).read_text(encoding="utf-8")).get("susfs")
             for f in ("pins.json", "pins-ksu.json", "pins-sukisu.json", "pins-bakasu.json", "pins-finasu.json")}
    errors += [f".github/{f}: the SUSFS pins differ from pins.json" for f, v in susfs.items() if v != susfs["pins.json"]]

    manifest_os = check_configs(root, errors)
    manifest_count = check_manifests(root, errors, manifest_os)

    if errors:
        for error in errors:
            print(f"::error::{error}")
        print(f"{len(errors)} problem(s) found", file=sys.stderr)
        return 1

    config_count = sum(1 for _ in (root / "configs").glob("*.json"))
    print(f"validated {config_count} configurations and {manifest_count} manifests")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
