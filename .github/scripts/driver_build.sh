#!/usr/bin/env bash
# Prints the one driver build that ZIP_TAG's AK3 zips in downloaded-artifacts carry, or nothing.
# The build is NOT the last underscore-separated field: _NMS_<version> can follow it.
set -euo pipefail
: "${ZIP_TAG:?driver_build: ZIP_TAG is not set}"
builds="$(find "${ART_DIR:-downloaded-artifacts}" -maxdepth 1 -type f -name "AK3_*_${ZIP_TAG}_*.zip" -printf '%f\n' \
  | sed -nE 's/^AK3_.*_([0-9]+)(_NMS_[0-9][0-9.]*)?\.zip$/\1/p' | sort -u)"
if [[ "$builds" =~ ^[0-9]+$ ]]; then echo "$builds"; else echo "driver_build: $ZIP_TAG zips carry builds: $(echo $builds)" >&2; fi
