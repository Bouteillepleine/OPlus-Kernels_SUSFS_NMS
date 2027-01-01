#!/usr/bin/env bash
# SukiSU can add its own KPM patch to the kernel of a ZIP before it starts the installer.
# On a kernel that already has KPM the phone then hangs at boot, so the installer stops first.
# usage: kpm_installer.sh ANYKERNEL_SH
set -euo pipefail
python3 -I - "$1" <<'P'
import sys
path = sys.argv[1]
text = open(path, encoding="utf-8").read()
core = "\n. tools/ak3-core.sh"
if text.count(core) != 1:
    sys.exit("::error::anykernel.sh: no single place for the KPM check")
at = text.index("\n", text.index(core) + 1) + 1
check = '''
if strings "$AKHOME/Image" 2>/dev/null | grep -q '^KP1158'; then
  abort "  -> This kernel already has KPM. Set KPM to \\"Follow Kernel\\" in SukiSU and flash again. Abort."
fi
'''
open(path, "w", encoding="utf-8").write(text[:at] + check + text[at:])
P
grep -q 'This kernel already has KPM' "$1"
