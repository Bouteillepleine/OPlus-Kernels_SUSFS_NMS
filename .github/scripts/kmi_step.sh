#!/usr/bin/env bash
# KMI check of a finished build. A check that cannot run fails the job: the release
# notes say every kernel was checked.
set -euo pipefail
: "${COMMON_KERNEL_FOLDER:?}" "${OP_MODEL:?}" "${RUNNER_TEMP:?}"
here=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
imports="$here/../kmi/${OP_MODEL%-SUSFS}.tsv"
cd "$COMMON_KERNEL_FOLDER"

abi="" symvers=""
for f in gki/aarch64/abi.stg android/abi_gki_aarch64.stg android/abi_gki_aarch64.xml; do
  if [ -s "$f" ]; then abi="$f"; break; fi
done
for f in out/Module.symvers out/vmlinux.symvers; do
  if [ -s "$f" ]; then symvers="$f"; break; fi
done
[ -s "$imports" ] || imports=""

report="$RUNNER_TEMP/kmi_report.txt"
rm -f "$report"
rc=0
if [ -z "$abi" ] || [ -z "$symvers" ] || [ -z "$imports" ]; then
  s="could not run (ABI file: ${abi:-none}, symvers: ${symvers:-none}, stock import list: ${imports:-none})"
  rc=2
else
  s=$(python3 -I "$here/kmi_check.py" "$abi" "$symvers" "$imports" "$report") || rc=$?
  case "$rc" in 0|3) ;; *) s="could not run (checker failed on $abi, $symvers or $OP_MODEL.tsv)" ;; esac
fi

if [ "$rc" = 0 ]; then s="✅ $s"; else s="❌ $s"; fi
echo "KMI: $s"
if [ -s "$report" ]; then cat "$report"; fi
echo "summary=$s" >> "$GITHUB_OUTPUT"
echo "KMI_SUMMARY=$s" >> "$GITHUB_ENV"
{
  echo "### 🧬 KMI check ($OP_MODEL)"
  echo ""
  echo "$s"
  if [ "$rc" = 3 ]; then
    echo ""
    echo '```'
    awk '/^(stock module(s needed| imports)|missing|CRC changed \(abi)/{on=1} /^stock modules this/{on=0} /^ABI symbols vmlinux/{on=0} on && n++ < 200' "$report"
    echo '```'
  fi
} >> "$GITHUB_STEP_SUMMARY"

case "$rc" in
  0) ;;
  3) echo "::error::KMI broken on $OP_MODEL: $s. Stock vendor modules would not load."; exit 1 ;;
  *) echo "::error::KMI check $s on $OP_MODEL"; exit 1 ;;
esac
