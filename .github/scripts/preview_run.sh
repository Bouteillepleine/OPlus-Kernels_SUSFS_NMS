#!/usr/bin/env bash
# Release dry run. "find" picks the run, "plan" turns its saved release inputs into
# the shape the release job gets from a real run.
set -euo pipefail
api="repos/${GITHUB_REPOSITORY:?}/actions/runs"

case "${1:-}" in
find)
  if [ -n "${RUN_ID:-}" ]; then
    [[ "$RUN_ID" =~ ^[0-9]+$ ]] || { echo "::error::run_id must be the number in the run's URL"; exit 1; }
    candidates="$RUN_ID"
  else
    candidates=$(gh api "$api?status=completed&per_page=50" \
      --jq '.workflow_runs[] | select(.path | test("/build-kernel-[a-z]+\\.yml$")) | .id')
  fi
  for id in $candidates; do
    names=$(gh api --paginate "$api/$id/artifacts?per_page=100" --jq '.artifacts[] | select(.expired | not) | .name')
    if grep -q '^release-.*\.json$' <<< "$names" && grep -q '^AK3_' <<< "$names"; then
      echo "previewing run $id"
      echo "run_id=$id" >> "$GITHUB_OUTPUT"
      exit 0
    fi
  done
  if [ -n "${RUN_ID:-}" ]; then what="run $RUN_ID has no"; else what="no build run with"; fi
  echo "::error::$what kernel ZIPs and release inputs. Artifacts are kept for 7 days."
  exit 1
  ;;
plan)
  names=$(gh api --paginate "$api/$RUN_ID/artifacts?per_page=100" --jq '.artifacts[] | select(.expired | not) | .name')
  export names
  # Same rule as a real release: a manager is in only when all of its kernels were built.
  builds=$(jq -cs '(env.names | split("\n")) as $names
    | {ksun: "KSUN", ksu: "KSU", sukisu: "SUKISU", bakasu: "BAKASU", finasu: "FINASU"} as $tags
    | map(. as $m | ([$names[] | select(test("^AK3_[^_]+_" + $tags[$m.manager] + "_"))] | length) as $built
        | {($m.manager): {outputs: $m.outputs, result: (if $built == $m.kernels then "success" else "failure" end)}})
    | add' plan/release-*.json)
  flags=$(jq -cs '.[0].inputs | {optimize_level, enable_mlgo, enable_afdo, enable_adios, enable_bore, bore_default_on, debug}
      | with_entries(if .key != "optimize_level" then .value = (.value | tostring == "true") else . end)' plan/release-*.json)
  jq . <<< "$builds"
  jq -c . <<< "$flags"
  { echo "builds=$builds"; echo "flags=$flags"; } >> "$GITHUB_OUTPUT"
  ;;
*) echo "usage: preview_run.sh find|plan" >&2; exit 2 ;;
esac
