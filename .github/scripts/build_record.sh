#!/usr/bin/env bash
# Collects what is needed to check a build later: its config, exported symbols and KMI report.
set -euo pipefail
: "${COMMON_KERNEL_FOLDER:?}" "${RUNNER_TEMP:?}" "${OP_MODEL:?}" "${KSU_TYPE:?}"
# One folder per build, so records of several builds can be put together.
out="$RUNNER_TEMP/build-record/${OP_MODEL}_$KSU_TYPE"
rm -rf "$RUNNER_TEMP/build-record"; mkdir -p "$out"
for f in "$COMMON_KERNEL_FOLDER"/out/.config "$COMMON_KERNEL_FOLDER"/out/Module.symvers \
         "$COMMON_KERNEL_FOLDER"/out/vmlinux.symvers "$RUNNER_TEMP"/kmi_report.txt "$RUNNER_TEMP"/cve_results.txt; do
  if [ -s "$f" ]; then
    name=$(basename "$f")
    cp "$f" "$out/${name/#.config/kernel.config}"
  fi
done
[ -z "${CODEGEN:-}" ] || tr ' ' '\n' <<< "$CODEGEN" > "$out/codegen.txt"
kp=$(git -C "${BOUTEILLE_KERNEL_PATCHES_FOLDER:-/nonexistent}" rev-parse HEAD 2>/dev/null || true)
[ -z "$kp" ] || echo "$kp" > "$out/kernel_patches.commit"
ls -la "$out"
if [ -n "$(ls -A "$out")" ]; then echo "BUILD_RECORD=$RUNNER_TEMP/build-record" >> "$GITHUB_ENV"; fi
