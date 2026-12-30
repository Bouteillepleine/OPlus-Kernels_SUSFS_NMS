#!/usr/bin/env bash
# The OnePlus 16 kernels of this release as boot images, next to the phone's stock boot.img.
# Kernel Flasher needs a phone that starts and has root; fastboot does not.
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/../.."
STOCK=OP16_PYB110_17.0.2.301_CN01_stock_boot.img # 302 has the same one
SHA=ef143c10c71324e27a5a9b27aa79c3c06c7441b0a06e0c746ee22bc5bfa33783
shopt -s nullglob
zips=()
while read -r model; do zips+=(downloaded-artifacts/AK3_"${model}"_*.zip); done < <(jq -r '.[] | select(.bare) | .model' downloaded-artifacts/matrix.json)
[ "${#zips[@]}" -gt 0 ] || { echo "no OnePlus 16 kernel in this release"; exit 0; }

# From our last release, or from the test release it was first published in.
for src in "$GITHUB_REPOSITORY" "Bouteillepleine/OnePlus-KsuNext_NMS op16-test-2"; do
  read -r repo tag <<< "$src"
  for try in 1 2 3; do
    rm -f "downloaded-artifacts/$STOCK"
    gh release download ${tag:+"$tag"} -R "$repo" -p "$STOCK" -D downloaded-artifacts || true
    if sha256sum -c --status <<< "$SHA  downloaded-artifacts/$STOCK" 2>/dev/null; then break 2; fi
    [ "$tag" ] || break
    sleep $((try * 10))
  done
done
sha256sum -c <<< "$SHA  downloaded-artifacts/$STOCK" || { echo "::error::could not get the stock boot.img of the OnePlus 16"; exit 1; }

python3 -I .github/scripts/op16_boot.py "downloaded-artifacts/$STOCK" "${zips[@]}"
echo "OP16_STOCK_BOOT=$STOCK" >> "$GITHUB_ENV"
