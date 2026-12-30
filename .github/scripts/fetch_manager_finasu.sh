#!/usr/bin/env bash
set -euo pipefail
# FinaSU's own app, from its release. Takes the one with the kernels' build number, or the newest older one.
UPSTREAM=LyraVoid/FinaSU
OUT_DIR="${OUT_DIR:-managers}"
here="$(dirname "${BASH_SOURCE[0]}")"
driver="$(bash "$here/driver_build.sh")"
[ -n "$driver" ] || { echo "::warning::the ${ZIP_TAG:-} AK3 zips do not agree on one driver build; not attaching a manager"; exit 0; }

best=0 tag="" name=""
while IFS=$'\t' read -r t n; do
  b="$(sed -nE 's/^FinaSU_.*_([0-9]+)-release\.apk$/\1/p' <<< "$n")"
  if [[ "$b" =~ ^[0-9]+$ ]] && [ "$b" -le "$driver" ] && [ "$b" -gt "$best" ]; then best="$b" tag="$t" name="$n"; fi
done < <(gh api "repos/$UPSTREAM/releases?per_page=50" --jq '.[] | select(.draft | not) | .tag_name as $t | .assets[].name | "\($t)\t\(.)"')
[ -n "$name" ] || { echo "::warning::no $UPSTREAM release has an app for driver build $driver or older; not attaching a manager"; exit 0; }
[ "$best" = "$driver" ] || echo "::warning::the newest FinaSU app is build $best, the kernels are $driver"

# Attached only once it carries the certificate the kernels trust.
work="$(mktemp -d)"
gh release download "$tag" -R "$UPSTREAM" -p "$name" -D "$work"
if ! python3 -I "$here/apk_signer_digest.py" "$work/$name" "$(jq -er .certificate.sha256 "$here/../pins-finasu.json")"; then
  echo "::warning::$name is not signed by FinaSU; not attaching a manager"
  exit 0
fi
mkdir -p "$OUT_DIR"
cp "$work/$name" "$OUT_DIR/"
echo "attached $name from $UPSTREAM $tag"
