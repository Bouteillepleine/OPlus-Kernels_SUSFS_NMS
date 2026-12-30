#!/usr/bin/env bash
set -euo pipefail
# Target the commit that was built, but only while it is still the branch tip.
# Creating a tag whose .github/workflows/ differs from the current ones needs the
# Workflows permission, which GITHUB_TOKEN can never be granted - GitHub answers
# "403 Resource not accessible by integration", which reads like a permissions
# problem and is really "this ref would change a workflow file". That happens
# whenever a workflow edit lands while a build is running. Fall back to the branch,
# whose tip is by definition current, instead of losing the whole release.
TARGET="${GITHUB_SHA}"
HEAD_SHA=$(gh api "repos/${GITHUB_REPOSITORY}/commits/${GITHUB_REF_NAME}" --jq .sha 2>/dev/null || true)
[[ "$HEAD_SHA" =~ ^[0-9a-f]{40}$ ]] || HEAD_SHA=""
if [ -n "$HEAD_SHA" ] && [ "$HEAD_SHA" != "${GITHUB_SHA}" ]; then
  echo "::warning::${GITHUB_REF_NAME} moved to ${HEAD_SHA} since this run started; tagging the branch instead of ${GITHUB_SHA}."
  TARGET="${GITHUB_REF_NAME}"
fi
TITLE="${RELEASE_TITLE:-$RELEASE_NAME}"
# The real title comes after the last upload, so a draft that lacks files shows it.
gh release create "${NEW_TAG}" \
  --repo "${REPO_OWNER}/${REPO_NAME}" \
  --target "$TARGET" \
  --title "INCOMPLETE, do not publish: $TITLE" \
  --notes-file release_notes.md \
  --draft

for file in ./downloaded-artifacts/*.zip ./downloaded-artifacts/*.img; do
  if [ -f "$file" ]; then
    echo "Uploading $file..."
    gh release upload "${NEW_TAG}" "$file" --clobber
  fi
done
for apk in ./managers/*.apk; do
  if [ -f "$apk" ]; then
    echo "Uploading $apk..."
    gh release upload "${NEW_TAG}" "$apk" --clobber
  fi
done
for meta in 00_CHECKSUMS.txt 00_DOWNLOADS.md 00_BUILD_RECORDS.zip; do
  if [ -f "$meta" ]; then
    echo "Uploading $meta..."
    gh release upload "${NEW_TAG}" "$meta" --clobber
  fi
done

gh release edit "${NEW_TAG}" --repo "${REPO_OWNER}/${REPO_NAME}" --title "$TITLE" ||
  gh release edit "${NEW_TAG}" --repo "${REPO_OWNER}/${REPO_NAME}" --title "$TITLE"

cat >> "$GITHUB_STEP_SUMMARY" << EOF

---

## 🎉 Release Created Successfully

**Tag:** [\`${NEW_TAG}\`](${GITHUB_SERVER_URL}/${GITHUB_REPOSITORY}/releases/tag/${NEW_TAG})  
**Kernels:** $(find ./downloaded-artifacts -maxdepth 1 -name "AK3_*.zip" -type f | wc -l)

### 📦 Assets
EOF

for zip in ./downloaded-artifacts/*.zip ./downloaded-artifacts/*.img ./managers/*.apk; do
  if [ -f "$zip" ]; then
    name=$(basename "$zip")
    size=$(stat -c%s "$zip")
    size_mb=$(echo "scale=2; $size / 1024 / 1024" | bc)
    echo "- \`$name\` (${size_mb} MB)" >> "$GITHUB_STEP_SUMMARY"
  fi
done
