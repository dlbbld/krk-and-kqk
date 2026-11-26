#!/usr/bin/env bash
set -euo pipefail
review_base=/var/tmp/kqk-strict-20261126
review_stage=$1
review_model=$2
review_prompt=$3
shift 3
case "$review_stage" in *[!a-z0-9-]*|'') exit 2;; esac
review_run="$review_base/review"
[[ ! -e "$review_run/$review_stage.stdout.jsonl" ]]
args=(--new-project)
if [[ $# == 1 ]]; then args=(--conversation "$1"); fi
exec runuser -u kqkreview -- "$review_base/launch" review /agy "${args[@]}" --add-dir /work --sandbox \
  --mode accept-edits --settings /settings.json --disable-slash-commands --model "$review_model" \
  --effort high --output-format stream-json --print-timeout 0 --print "$(cat "$review_prompt")" \
  > "$review_run/$review_stage.stdout.jsonl" 2> "$review_run/$review_stage.stderr.log"
