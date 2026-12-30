#!/usr/bin/env bash
# Resolve the NoMount engine ref. "release" (or the older "pinned") is the commit
# of NoMount-Suite's latest published release, so the engine in the kernels and
# the Suite module attached to the release come from one tag; drafts and
# prereleases never count. Any other ref becomes the
# commit it points at now, so every job of the run builds the same one.
# Prints "<ref> <tag>", the tag empty for a ref given by hand.
set -euo pipefail
REPO="${NOMOUNT_REPO:-Bouteillepleine/NoMount-Suite}"
in="${1:-release}"
case "$in" in
  release|pinned)
    tag="$(gh api "repos/$REPO/releases/latest" --jq .tag_name)"
    sha="$(gh api "repos/$REPO/commits/$tag" --jq .sha)"
    [[ "$sha" =~ ^[0-9a-f]{40}$ ]] || { echo "::error::cannot resolve $REPO release ${tag:-?} to a commit" >&2; exit 1; }
    echo "$sha $tag" ;;
  *)
    sha="$(gh api "repos/$REPO/commits/$in" --jq .sha)"
    [[ "$sha" =~ ^[0-9a-f]{40}$ ]] || { echo "::error::$REPO ref '$in' did not resolve" >&2; exit 1; }
    echo "$sha" ;;
esac
