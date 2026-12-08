#!/usr/bin/env bash
set -euo pipefail
base=/var/tmp/kqk-strict-20261126
scratch=target/gemini-strict-2026-11-26
evidence=decisions/evidence/gemini-kqk-knight-follow-strict-2026-11-26
freeze=$1
run_name=$2
offline="$base/$run_name"
bash "$scratch/prepare-offline.sh" "$run_name" "$freeze" "$evidence/stage2-source" selector.py reading.md measure_harness.py
date --utc --iso-8601=seconds > "$offline/started-utc"
set +e
timeout --signal=INT --kill-after=30s 7m runuser -u kqkreview -- env STRICT_OFFLINE_RUN="$offline" \
  "$base/offline-launch" review /usr/bin/python3 -u /work/measure_harness.py --run-controls --full \
  --tsv /work/per-start.tsv --summary /work/summary.json --witness /work/witness.md > "$offline/run.log" 2>&1
status=$?
set -e
date --utc --iso-8601=seconds > "$offline/ended-utc"
printf '%s\n' "$status" > "$offline/exit-code"
cat "$offline/run.log"
exit "$status"
