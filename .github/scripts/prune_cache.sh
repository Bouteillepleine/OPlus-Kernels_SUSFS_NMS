#!/usr/bin/env bash
# Keep the KEEP newest cache keys under PREFIX in the BUCKET release and delete the rest.
# The key just saved (CURRENT) always counts as one of them. A changed flag fingerprint
# starts a new key and nothing else ever deletes the old one.
set -euo pipefail
: "${BUCKET:?prune_cache: BUCKET is not set}" "${PREFIX:?prune_cache: PREFIX is not set}" "${CURRENT:?prune_cache: CURRENT is not set}"
KEEP="${KEEP:-2}"
REPO="${GITHUB_REPOSITORY:?prune_cache: GITHUB_REPOSITORY is not set}"

id=$(gh api --paginate "repos/$REPO/releases" --jq ".[] | select(.tag_name == \"$BUCKET\") | .id" | head -n1)
[ -n "$id" ] || { echo "no $BUCKET release"; exit 0; }

# asset id, base key, updated_at
rows=$(gh api --paginate "repos/$REPO/releases/$id/assets?per_page=100" \
         --jq '.[] | select(.state == "uploaded") | [.id, .name, .updated_at] | @tsv' |
       awk -F'\t' -v p="cache-$PREFIX" 'index($2, p) == 1 {
         b = $2; sub(/^cache-/, "", b); sub(/\.(tzst|tar)(\.part[a-z][a-z])?$/, "", b); print $1 "\t" b "\t" $3 }')

mapfile -t bases < <(sort -t$'\t' -k3,3r <<<"$rows" | awk -F'\t' 'NF && !seen[$2]++ { print $2 }')
if ! grep -qxF "$CURRENT" <<< "$(printf '%s\n' "${bases[@]}")"; then
  echo "$CURRENT is not in $BUCKET; nothing pruned"
  exit 0
fi

keep=("$CURRENT")
for b in "${bases[@]}"; do
  [ "${#keep[@]}" -lt "$KEEP" ] || break
  [ "$b" = "$CURRENT" ] || keep+=("$b")
done
echo "$BUCKET keys under $PREFIX: ${#bases[@]}, keeping ${#keep[@]}:"
printf '  %s\n' "${keep[@]}"

freed=0
while IFS=$'\t' read -r aid base _; do
  [ -n "$aid" ] || continue
  grep -qxF "$base" <<< "$(printf '%s\n' "${keep[@]}")" && continue
  if [ "${DRY_RUN:-}" = 1 ]; then
    echo "  would delete $base"
  elif gh api -X DELETE "repos/$REPO/releases/assets/$aid" >/dev/null; then
    echo "  deleted $base"; freed=$((freed + 1))
  else
    echo "::warning::could not delete $BUCKET asset $aid ($base)"
  fi
done <<<"$rows"
echo "deleted $freed asset(s)"
