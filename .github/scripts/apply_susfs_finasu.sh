#!/usr/bin/env bash
# FinaSU carries the KernelSU side of SUSFS itself, like BakaSU.
set -euo pipefail
exec bash "$(dirname "${BASH_SOURCE[0]}")/apply_susfs_bakasu.sh"
