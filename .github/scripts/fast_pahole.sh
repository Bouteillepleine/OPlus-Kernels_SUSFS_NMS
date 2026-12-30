#!/bin/bash
# The pahole version of the OnePlus tree, but it loads one group of linked units at a time. The original loads
# all debug info at once, and the runner then swaps for minutes, most of all with the speed profile.
# Usage: fast_pahole.sh <dir> <version>, leaves <dir>/pahole
set -euo pipefail
mkdir -p "$1"
dir=$(cd "$1" && pwd)
case "$2" in
  v1.23) commit=c2b7b8c20877d267159ace36119f6340b9d12823 ;;
  v1.25) commit=81558a5a996005df0d607dd33f74ec5b7bdb619d ;;
  *) echo "No fast version of pahole $2"; exit 1 ;;
esac
here=$(cd "$(dirname "$0")/.." && pwd)
src=$(mktemp -d)
trap 'rm -rf "$src"' EXIT
run() { env -i PATH=/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin HOME="$src" GIT_TERMINAL_PROMPT=0 "$@"; }

run git init -q "$src/s"
cd "$src/s"
for n in 1 2 3; do
  run timeout 60 git fetch -q --depth 1 https://github.com/acmel/dwarves "$commit" && break
  [ "$n" -lt 3 ] || exit 1
  sleep 5
done
run git -c advice.detachedHead=false checkout -q FETCH_HEAD
run timeout 120 git submodule update -q --init --depth 1
run git apply "$here/patches/pahole-${2#v}-one-group-at-a-time.patch"
run cmake -S . -B ../b -DCMAKE_BUILD_TYPE=Release -D__LIB=lib -DBUILD_SHARED_LIBS=OFF -DCMAKE_POLICY_VERSION_MINIMUM=3.5 > ../log 2>&1 &&
  run make -C ../b -j"$(nproc)" pahole >> ../log 2>&1 || { tail -20 ../log; exit 1; }
[ "$(../b/pahole --version)" = "$2" ]
install -m 755 ../b/pahole "$dir/pahole"
