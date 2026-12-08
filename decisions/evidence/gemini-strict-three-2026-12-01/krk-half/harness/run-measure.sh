#!/usr/bin/env bash
# Full-domain KRK half-board measurement invocation (to be run offline after Git freeze).
set -uo pipefail
cd /work

mkdir -p /work/blind-results

sha256sum \
  /work/instructions.md \
  /work/prompt.md \
  /work/02-measure.md \
  /work/reading.md \
  /work/selector.py \
  /work/measure_harness.py \
  /work/test_controls.py \
  /work/run-controls.sh \
  /work/run-measure.sh \
  > /work/blind-results/frozen-hashes.sha256

START_UTC="$(date -u +%Y-%m-%dT%H:%M:%SZ)"
echo "started_at_utc=${START_UTC}" > /work/blind-results/exit-status.txt

python3 -u /work/measure_harness.py \
  --all-starts \
  --resume \
  --checkpoint-every 50000 \
  --out-dir /work/blind-results \
  --report-md /work/measurement.md \
  "$@" 2>&1 | tee -a /work/blind-results/run.log

STATUS="${PIPESTATUS[0]}"
END_UTC="$(date -u +%Y-%m-%dT%H:%M:%SZ)"
{
  echo "completed_at_utc=${END_UTC}"
  echo "exit_status=${STATUS}"
} >> /work/blind-results/exit-status.txt

exit "${STATUS}"
