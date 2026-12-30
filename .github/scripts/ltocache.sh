#!/bin/bash
# ThinLTO backend cache for the vmlinux link. LLVM keys each cached object on its
# module and imports, but not on files pulled in by .incbin (CBL #2021), -mllvm
# options or the linker binary. In an Image build the only C .incbin are
# kernel/configs.c and kernel/kheaders.c (IKHEADERS=y), so the ld-wrapper runs
# prelink just before vmlinux.o links and the cache is dropped when either payload
# changed. A stamp of .config, linker, MLGO flag and tree Makefiles drops it too.
#   eval "$(ltocache.sh enable <.config>)"   in the kernel source root, before make
#   ltocache.sh prelink <ld args>            from the ld-wrapper, before ld.lld
#   ltocache.sh finish                       after the build: prune, print save=
set -u
dir=${NMS_LTO_DIR:-}
mark=${RUNNER_TEMP:-/tmp}/lto-mark
[ -n "$dir" ] || { [ "$1" = finish ] && echo "save=false" >> "$GITHUB_OUTPUT"; exit 0; }

if [ "$1" = enable ]; then
  cfg=$2
  grep -q '^CONFIG_LTO_CLANG_THIN=y' "$cfg" || exit 0
  off() { echo "ThinLTO cache: off, $1" >&2; rm -rf "$dir"; exit 0; }
  for f in configs.c:config_data.gz kheaders.c:kheaders_data.tar.xz; do
    src=kernel/${f%%:*} n=$(grep -c incbin "kernel/${f%%:*}" 2>/dev/null)
    [ "${n:-0}" = 0 ] || { [ "$n" = 1 ] && grep -qF "incbin \\\"kernel/${f#*:}\\\"" "$src"; } \
      || off "$src embeds something other than kernel/${f#*:}"
  done
  other=$(grep -rlF --include='*.[ch]' --exclude-dir={out,.git,tools,scripts,samples,Documentation} '.incbin' . 2>/dev/null \
          | awk -F/ '($2 != "arch" || $3 == "arm64") && $0 != "./kernel/configs.c" && $0 != "./kernel/kheaders.c"')
  [ -z "$other" ] || off "other C code uses .incbin: $(tr '\n' ' ' <<<"$other")"
  lld=$(readlink -f "$(command -v ld.lld)")
  # shellcheck disable=SC2046
  stamp=$( { sha256sum "$cfg" Makefile arch/arm64/Makefile "$lld" \
               $(ldd "$lld" 2>/dev/null | grep -oE '/[^ ]*lib(LLVM|lld)[^ ]*') | cut -d' ' -f1
             printf '%s\n' "$(ld.lld --version)" "${NMS_LD_MLLVM:-}"; } | sha256sum | cut -c1-16)
  if [ "$(cat "$dir/.stamp" 2>/dev/null)" = "$stamp" ]; then
    state="$(find "$dir" -type f -name 'llvmcache-*' | wc -l) entries restored"
  else
    state="cold, stamp $([ -f "$dir/.stamp" ] && echo changed || echo new) $stamp"
    rm -rf "$dir"
    mkdir -p "$dir"
    echo "$stamp" > "$dir/.stamp"
  fi
  find "$dir" -type f -name 'llvmcache-*' -exec touch -a -d '2 days ago' {} +
  rm -f "$mark.dropped"
  touch "$mark"
  echo "ThinLTO cache: on, $state" >&2
  printf 'export NMS_LD_LTO=%q NMS_LTO_PRE=%q NMS_LTO_OBJ=%q\n' "--thinlto-cache-dir=$dir" \
    "$(realpath "$0")" "$(dirname "$(realpath "$cfg")")"
  exit 0
fi

if [ "$1" = prelink ]; then
  shift
  hit='' prev=''
  for a; do [ "$prev" = -o ] && [ "$a" = vmlinux.o ] && hit=1; prev=$a; done
  [ -n "$hit" ] || exit 0
  obj=${NMS_LTO_OBJ:-}
  if [ ! -d "$obj/kernel" ]; then
    echo "ThinLTO cache: object tree not found, cache dropped and not saved" >&2
    rm -rf "$dir"
    exit 0
  fi
  p=$(cd "$obj" && sha256sum kernel/config_data.gz kernel/kheaders_data.tar.xz 2>/dev/null | sha256sum | cut -c1-16)
  old=$(cat "$dir/.payload" 2>/dev/null)
  # no record: only a cache built without IKHEADERS=y can be adopted, its config.gz
  # payload being a function of the stamped .config
  if [ "$old" != "$p" ] && { [ -n "$old" ] || [ -f "$obj/kernel/kheaders_data.tar.xz" ]; }; then
    echo "ThinLTO cache: embedded config/headers changed (${old:-none} -> $p), $(find "$dir" -type f -name 'llvmcache-*' -delete -print | wc -l) entries dropped" >&2
    touch "$mark.dropped"
  else
    echo "ThinLTO cache: embedded payload $p" >&2
  fi
  echo "$p" > "$dir/.payload"
  exit 0
fi

# finish: entries this link neither read nor wrote are stale. Only prune when reads
# show up in atime, so a filesystem that never updates it cannot empty the cache.
if [ ! -f "$dir/.stamp" ] || [ ! -f "$mark" ]; then echo "save=false" >> "$GITHUB_OUTPUT"; exit 0; fi
total=$(find "$dir" -type f -name 'llvmcache-*' | wc -l)
new=$(find "$dir" -type f -name 'llvmcache-*' -newer "$mark" | wc -l)
used=$(find "$dir" -type f -name 'llvmcache-*' -anewer "$mark" | wc -l)
pruned=0
if [ "$used" -gt "$new" ]; then
  pruned=$(find "$dir" -type f -name 'llvmcache-*' ! -anewer "$mark" -print -delete | wc -l)
fi
echo "ThinLTO cache: $total entries, $new new, $((used - new)) reused, $pruned pruned, $(du -sh "$dir" | cut -f1)"
if [ "$new" -gt 0 ] || [ "$pruned" -gt 0 ] || [ -f "$mark.dropped" ]; then echo "save=true"; else echo "save=false"; fi >> "$GITHUB_OUTPUT"
