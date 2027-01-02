#!/usr/bin/env bash
# Builds the module that loads KPMs: the release pinned in .github/pins-kpm.json with our fixes,
# kernel_patches/kpm/module, and with the same KPM host as our kernels.
# usage: kpm_module.sh PATCHES OUT
set -euo pipefail
patches=$(realpath "$1") out=$(realpath -m "$2")
here=$(realpath "$(dirname "${BASH_SOURCE[0]}")")
pin="$here/../pins-kpm.json"
tag=$(jq -er .module.tag "$pin") asset=$(jq -er .module.asset "$pin")
w=$(mktemp -d)
trap 'rm -rf "$w"' EXIT

# The programs come from the author's ZIP.
curl -fsSL --retry 5 --retry-delay 3 --retry-all-errors --connect-timeout 15 -o "$w/author.zip" \
  "https://github.com/741afb7/KPatch-Next-Module-EXP/releases/download/$tag/$asset"
sha256sum -c --quiet <<< "$(jq -er .module.sha256 "$pin")  $w/author.zip" || { echo "::error::KPM: $asset is not the pinned file"; exit 1; }
unzip -q "$w/author.zip" 'bin/*' -d "$w/author"

bash "$here/kpm_source.sh" KPatch-Next-Module-EXP "$(jq -er .module.sha "$pin")" "$patches/kpm/module" "$w/src"
bash "$here/kpm_core.sh" "$patches" "$w/core"

# Its page, with exactly the packages of the lock file and without their install scripts.
pnpm=$(jq -er .packageManager "$w/src/webui/package.json")
(cd "$w/src/webui" && npx --yes "$pnpm" install --frozen-lockfile --ignore-scripts && npx --yes "$pnpm" build) > "$w/page.log" 2>&1 ||
  { tail -n 40 "$w/page.log"; echo "::error::KPM: the module's page did not build"; exit 1; }
[ -s "$w/src/module/webroot/index.html" ] || { echo "::error::KPM: the module has no page"; exit 1; }

mkdir "$w/src/module/bin"
cp "$w/author/bin/kpatch" "$w/author/bin/kptools" "$w/author/bin/magiskboot" "$w/core/kpimg" "$w/src/module/bin/"
version=$(sed -n 's/^version=//p' "$w/src/module/module.prop")
[[ "$version" =~ ^"$tag"-nms[0-9]+$ ]] || { echo "::error::KPM: the module's version is $version, not $tag-nms and a number"; exit 1; }
mkdir -p "$out"
rm -f "$out/KPatch-Next-Module-EXP-$version.zip"
(cd "$w/src/module" && zip -qr9X "$out/KPatch-Next-Module-EXP-$version.zip" .)
echo "KPM: built KPatch-Next-Module-EXP-$version.zip"
