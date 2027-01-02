#!/usr/bin/env bash
# Fetches one commit of a 741afb7 repo and puts our fixes on it. Every fix has to apply.
# usage: kpm_source.sh REPO SHA FIXES DIR
set -euo pipefail
repo=$1 sha=$2 fixes=$3 dir=$4

compgen -G "$fixes/*.patch" > /dev/null || { echo "::error::KPM: no fixes in $fixes"; exit 1; }
git init -q "$dir"
for try in 1 2 3; do
  if git -C "$dir" fetch -q --depth 1 "https://github.com/741afb7/$repo" "$sha"; then break; fi
  if [ "$try" = 3 ]; then echo "::error::KPM: could not fetch $repo $sha"; exit 1; fi
  sleep 15
done
git -C "$dir" checkout -q FETCH_HEAD
for p in "$fixes"/*.patch; do
  git -C "$dir" apply --whitespace=nowarn "$p" || { echo "::error::KPM: $(basename "$p") does not fit $repo ${sha:0:8}"; exit 1; }
done
