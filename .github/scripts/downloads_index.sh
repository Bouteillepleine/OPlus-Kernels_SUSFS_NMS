#!/usr/bin/env bash
set -euo pipefail

{
  echo "# 📥 OnePlus / OPPO / Realme Kernel Downloads"
  echo ""
  echo "> Find your phone below, check that its \`uname -r\` matches, then take the ZIP of your root manager."
  echo ""
  echo "## ⚠️ Important"
  echo ""
  echo "- Flashing the wrong ZIP may cause bootloop."
  echo "- Save your stock \`boot.img\` on a computer before flashing, and again after every OTA. It only fits the firmware it came from."
  echo "- If the phone does not start, restore it from the bootloader with \`fastboot flash boot boot.img\`. Do not accept a data wipe first."
  echo "- Use Kernel Flasher or another trusted flashing method."
  echo "- If switching from Magisk, APatch, ${SWITCH_FROM:?downloads_index: SWITCH_FROM is not set}, or another fork, clean old root leftovers carefully."
  echo ""
  echo "## Phones"
  echo ""
  echo "| Kernel | Your \`uname -r\` | Phones |"
  echo "|---|---|---|"
  jq -r 'sort_by(.model | [scan("[0-9]+") | tonumber])[]
    | ((.model | capture("GEN(?<n>[0-9]+)$").n + "-") // "") as $gen
    | (if .kernel_version != "6.1" then "" elif .model | endswith("-MTK") then " (MediaTek)" else " (Snapdragon)" end) as $soc
    | "| `\(.model)` | `\(.kernel_version).*-\(.android_version)-\($gen)*`\($soc) | \(.covers // "-")\(if .bare then " (test build, read the release notes first)" else "" end) |"' downloaded-artifacts/matrix.json
  echo ""
} > 00_DOWNLOADS.md

mapfile -t files < <(find downloaded-artifacts -maxdepth 1 -type f -name "AK3_*.zip" | sort)

if [ "${#files[@]}" -gt 0 ]; then
  {
    echo "## Kernels"
    echo ""
    echo "| Kernel | Version | Root | NoMount | Download | SHA256 |"
    echo "|---|---|---|---|---|---|"
  } >> 00_DOWNLOADS.md

  for file in "${files[@]}"; do
    name="$(basename "$file")"
    zipname="${name%.zip}"
    rest="${zipname#AK3_}"

    IFS='_' read -ra parts <<< "$rest"

    model="${parts[0]:-unknown}"
    kernel_version="$(unzip -p "$file" '*_A1[0-9].txt' 2>/dev/null | head -1)"
    kernel_version="${kernel_version:-unknown}"
    ksu_type="${parts[1]:-unknown}"
    ksu_ver="${parts[2]:-unknown}"

    nm_ver="${NOMOUNT_VERSION:-unknown}"
    if jq -e --arg m "$model" 'any(.[]; .model == $m and .bare)' downloaded-artifacts/matrix.json > /dev/null; then nm_ver=none; fi

    sha="$(sha256sum "$file" | awk '{print $1}')"
    short_sha="${sha:0:12}"
    asset_url="${GITHUB_SERVER_URL}/${GITHUB_REPOSITORY}/releases/download/${NEW_TAG}/${name}"

    echo "| \`${model}\` | \`${kernel_version}\` | \`${ksu_type}-${ksu_ver}\` | \`${nm_ver}\` | [Download](${asset_url}) | \`${short_sha}...\` |" >> 00_DOWNLOADS.md
  done

  echo "" >> 00_DOWNLOADS.md
fi

{
  echo "---"
  echo ""
  echo "## 🔐 Full SHA256 Checksums"
  echo ""
  echo "Use \`00_CHECKSUMS.txt\` from this release to verify downloads."
  echo ""
  echo '```bash'
  echo "sha256sum -c 00_CHECKSUMS.txt"
  echo '```'
} >> 00_DOWNLOADS.md

echo "Generated 00_DOWNLOADS.md:"
cat 00_DOWNLOADS.md
