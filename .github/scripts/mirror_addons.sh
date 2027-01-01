#!/usr/bin/env bash
set -euo pipefail

MOD_REPO="Bouteillepleine/NoMount-Suite"
# The release whose engine the kernels were built from, when they were.
MOD_REL="latest" MOD_PAGE="releases/latest"
[ -z "${NOMOUNT_TAG:-}" ] || { MOD_REL="tags/$NOMOUNT_TAG"; MOD_PAGE="releases/tag/$NOMOUNT_TAG"; }
MOD_JSON=$(curl -fsSL --retry 5 --retry-delay 3 --retry-all-errors --connect-timeout 15 -H "Authorization: Bearer $GH_TOKEN" "https://api.github.com/repos/${MOD_REPO}/releases/${MOD_REL}" 2>/dev/null || true)
MOD_ASSET=$(printf '%s' "$MOD_JSON" | grep -oE '"name": *"00_NoMount-Module-[^"]+\.zip"' | head -1 | sed 's/.*"\(00_NoMount[^"]*\)"/\1/' || true)
MOD_URL=$(printf '%s' "$MOD_JSON" | grep -oE '"browser_download_url": *"[^"]*/00_NoMount-Module-[^"]+\.zip"' | head -1 | sed 's/.*: *"//; s/"$//' || true)

# The release is known, so its zip can still be fetched when the API does not answer.
if [ -n "${NOMOUNT_TAG:-}" ] && [ -z "$MOD_ASSET" ]; then
  MOD_ASSET="00_NoMount-Module-$NOMOUNT_TAG.zip"
  MOD_URL="$GITHUB_SERVER_URL/$MOD_REPO/releases/download/$NOMOUNT_TAG/$MOD_ASSET"
fi

# The zip has to match the SHA256SUMS published next to it.
mod_verified() {
  local want got
  want=$(curl -fsSL --retry 5 --retry-delay 3 --retry-all-errors --connect-timeout 15 "${MOD_URL%/*}/SHA256SUMS" \
    | awk -v f="$MOD_ASSET" '{n=$2; sub(/^\*/, "", n)} n==f {print $1; exit}') || want=""
  [[ "$want" =~ ^[0-9a-f]{64}$ ]] || { echo "::warning::no published SHA256 for $MOD_ASSET"; return 1; }
  got=$(sha256sum "./downloaded-artifacts/$MOD_ASSET" | cut -d' ' -f1)
  [ "$got" = "$want" ] || { echo "::warning::$MOD_ASSET is $got, SHA256SUMS says $want"; return 1; }
}

MOD_MIRRORED=false
if [ -n "$MOD_ASSET" ] && [ -n "$MOD_URL" ]; then
  if curl -fsSL --retry 5 --retry-delay 3 --retry-all-errors --connect-timeout 15 \
       "$MOD_URL" -o "./downloaded-artifacts/${MOD_ASSET}" && \
     [ -s "./downloaded-artifacts/${MOD_ASSET}" ] && \
     unzip -tqq "./downloaded-artifacts/${MOD_ASSET}" && mod_verified; then
    MOD_MIRRORED=true
    echo "✅ mirrored $MOD_ASSET, SHA256 verified ($(stat -c%s "./downloaded-artifacts/${MOD_ASSET}") bytes)"
  else
    rm -f "./downloaded-artifacts/${MOD_ASSET}"
    MOD_URL="${GITHUB_SERVER_URL}/${MOD_REPO}/${MOD_PAGE}"
    echo "::warning::Could not get a verified ${MOD_ASSET} from ${MOD_REPO}; the release links the Suite's own page instead."
  fi
fi

if [ -z "$MOD_ASSET" ]; then
  MOD_VER=$(curl -fsSL "https://raw.githubusercontent.com/${MOD_REPO}/main/module/module.prop" 2>/dev/null | awk -F= '/^version=/{print $2}' || true)
  MOD_VER="${MOD_VER:-v1.0.5}"
  MOD_ASSET="00_NoMount-Module-${MOD_VER}.zip"
fi
if [ -z "$MOD_URL" ]; then
  MOD_URL="${GITHUB_SERVER_URL}/${MOD_REPO}/${MOD_PAGE}"
  echo "::warning::Could not read the NoMount Suite asset URL from ${MOD_REPO}; linking the releases page instead."
fi
MOD_VER=$(printf '%s' "$MOD_ASSET" | sed 's/^00_NoMount-Module-//; s/\.zip$//')

{
  echo "MOD_REPO=$MOD_REPO"
  echo "MOD_ASSET=$MOD_ASSET"
  echo "MOD_URL=$MOD_URL"
  echo "MOD_VER=$MOD_VER"
  echo "MOD_MIRRORED=$MOD_MIRRORED"
} >> "$GITHUB_ENV"

# The module that loads KPMs, for kernels built with "kpm". Same pin file as the part in the kernel.
if jq -e 'any(.[]; .kpm == true and .bare != true)' downloaded-artifacts/matrix.json > /dev/null 2>&1; then
  PIN="$(dirname "${BASH_SOURCE[0]}")/../pins-kpm.json"
  KPM_REPO="$GITHUB_SERVER_URL/741afb7/KPatch-Next-Module-EXP/releases"
  KPM_MOD_ASSET=$(jq -er .module.asset "$PIN") KPM_MOD_TAG=$(jq -er .module.tag "$PIN")
  KPM_MOD_URL="$KPM_REPO/download/$KPM_MOD_TAG/$KPM_MOD_ASSET" KPM_MOD_MIRRORED=false
  if curl -fsSL --retry 5 --retry-delay 3 --retry-all-errors --connect-timeout 15 "$KPM_MOD_URL" -o "./downloaded-artifacts/$KPM_MOD_ASSET" \
     && sha256sum -c --quiet <<< "$(jq -er .module.sha256 "$PIN")  ./downloaded-artifacts/$KPM_MOD_ASSET"; then
    KPM_MOD_MIRRORED=true
    echo "✅ mirrored $KPM_MOD_ASSET, SHA256 verified"
  else
    rm -f "./downloaded-artifacts/$KPM_MOD_ASSET"
    KPM_MOD_URL="$KPM_REPO/tag/$KPM_MOD_TAG"
    echo "::warning::Could not get the pinned KPM module; the release links its page instead."
  fi
  {
    echo "KPM_MOD_ASSET=$KPM_MOD_ASSET"
    echo "KPM_MOD_URL=$KPM_MOD_URL"
    echo "KPM_MOD_MIRRORED=$KPM_MOD_MIRRORED"
  } >> "$GITHUB_ENV"
fi

# SUSFS module (sidex15): ships ksu_susfs and applies the uname spoof at boot.
SUSFS_MOD_REPO="sidex15/susfs4ksu-module"
# Its scripts run as root, so it is pinned. Kernels without SUSFS have no use for it.
[ -n "${RN_SUSFS_VERSION:-}" ] || { echo "no SUSFS in these kernels, SUSFS module left out"; exit 0; }
PIN="$(dirname "${BASH_SOURCE[0]}")/../pins-susfs-module.json"
SUSFS_MOD_ASSET=$(jq -r .asset "$PIN")
SUSFS_MOD_PAGE=$(jq -r --arg r "$SUSFS_MOD_REPO" '"\(env.GITHUB_SERVER_URL)/\($r)/releases/tag/\(.tag | @uri)"' "$PIN")
SUSFS_MOD_URL=$(jq -r --arg r "$SUSFS_MOD_REPO" '"\(env.GITHUB_SERVER_URL)/\($r)/releases/download/\(.tag | @uri)/\(.asset | @uri)"' "$PIN")
SUSFS_MOD_MIRRORED=false
if curl -fsSL --retry 5 --retry-delay 3 --retry-all-errors --connect-timeout 15 \
        "$SUSFS_MOD_URL" -o "./downloaded-artifacts/${SUSFS_MOD_ASSET}" \
   && sha256sum -c --quiet <<< "$(jq -r .sha256 "$PIN")  ./downloaded-artifacts/${SUSFS_MOD_ASSET}"; then
  SUSFS_MOD_MIRRORED=true
  echo "✅ mirrored $SUSFS_MOD_ASSET, SHA256 verified"
else
  rm -f "./downloaded-artifacts/${SUSFS_MOD_ASSET}"
  SUSFS_MOD_URL="$SUSFS_MOD_PAGE"
  echo "::warning::Could not get the pinned SUSFS module from ${SUSFS_MOD_REPO}; the release links its page instead."
fi
{
  echo "SUSFS_MOD_ASSET=$SUSFS_MOD_ASSET"
  echo "SUSFS_MOD_URL=$SUSFS_MOD_URL"
  echo "SUSFS_MOD_MIRRORED=$SUSFS_MOD_MIRRORED"
} >> "$GITHUB_ENV"
