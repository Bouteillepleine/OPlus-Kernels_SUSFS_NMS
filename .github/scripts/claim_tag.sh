#!/usr/bin/env bash
set -euo pipefail
: "${TAG_BASE:?claim_tag: TAG_BASE is not set}"

# Highest -rN already taken, across BOTH tag refs AND release tag_names
# (drafts included), paginated.
#
# Refs alone were not enough: a DRAFT release owns its tag_name before
# the ref exists, so a run reading only refs picked an N a draft already
# held and `gh release create` refused it -- measured 2026-09-06, run
# 34021057361, which failed with "HTTP 403: Resource not accessible by
# integration". That is GitHub's reply when the tag_name is taken, not a
# permissions problem: the token had Contents: write throughout.
#
# --paginate because both endpoints stop at 30 per page. At five tags
# that was academic; it stops being academic silently, on whichever
# release crosses the boundary.
#
# TAG_BASE is escaped for sed: it contains dots, and an unescaped
# `nm1.30.0` would also match `nm1X30Y0`.
TB_RE=$(printf '%s' "$TAG_BASE" | sed 's/[.[\*^$]/\\&/g')

LATEST_N=$( { gh api --paginate "repos/$REPO_OWNER/$REPO_NAME/tags"     --jq '.[].name'
              gh api --paginate "repos/$REPO_OWNER/$REPO_NAME/releases" --jq '.[].tag_name'
            } | sed -n "s/^${TB_RE}-r\([0-9][0-9]*\)$/\1/p" | sort -n | tail -1 )

# Claim the tag ref atomically: GitHub refuses a ref that exists, so
# parallel releases each get their own -rN.
# It points at the commit that was built. GitHub refuses that if the branch moved on
# with other workflow files; the branch tip is the fallback then.
SHA="$GITHUB_SHA"
HEAD_SHA=$(gh api "repos/$REPO_OWNER/$REPO_NAME/commits/${GITHUB_REF_NAME}" --jq .sha 2>/dev/null || true)
N=$(( ${LATEST_N:-0} + 1 ))
ERR=$(mktemp)
for try in 1 2 3 4 5 6 7 8 9 10; do
  if gh api -X POST "repos/$REPO_OWNER/$REPO_NAME/git/refs" \
       -f ref="refs/tags/${TAG_BASE}-r${N}" -f sha="$SHA" >/dev/null 2>"$ERR"; then
    break
  fi
  if ! grep -q 'Reference already exists' "$ERR"; then
    if [[ "$HEAD_SHA" =~ ^[0-9a-f]{40}$ ]] && [ "$SHA" != "$HEAD_SHA" ]; then
      echo "::warning::GitHub refused a tag on the built commit ${GITHUB_SHA}, tagging the branch tip ${HEAD_SHA}"
      SHA="$HEAD_SHA"; continue
    fi
    echo "::warning::Tag claim failed, using ${TAG_BASE}-r${N} unclaimed: $(cat "$ERR")"; break
  fi
  if [ "$try" = 10 ]; then echo "::error::Could not claim a ${TAG_BASE}-rN tag"; exit 1; fi
  N=$(( N + 1 ))
done
NEW_TAG="${TAG_BASE}-r${N}"

echo "New tag: $NEW_TAG (highest existing suffix: ${LATEST_N:-none})"
echo "NEW_TAG=${NEW_TAG}" >> "$GITHUB_ENV"
