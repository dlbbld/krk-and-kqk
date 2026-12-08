#!/usr/bin/env bash
# Full-domain Stage-3 comparison invocation (to be run offline after Git freeze).
# Emits `/work/comparison-results/comparison-summary.json` and the complete
# `/work/comparison-results/comparison-states.jsonl` (pass `--mismatches-only`
# to emit only mismatching records if desired).
set -uo pipefail
cd /work

mkdir -p /work/comparison-results

sha256sum \
  /work/instructions.md \
  /work/03-compare.md \
  /work/reading.md \
  /work/selector.py \
  /work/measure_harness.py \
  /work/author-graph.tsv \
  /work/author-source/src/krk/half.rs \
  /work/author-source/src/bin/support/measurement.rs \
  /work/compare_harness.py \
  /work/test_compare_controls.py \
  /work/run-compare-controls.sh \
  /work/run-compare.sh \
  > /work/comparison-results/frozen-hashes.sha256

START_UTC="$(date -u +%Y-%m-%dT%H:%M:%SZ)"
echo "started_at_utc=${START_UTC}" > /work/comparison-results/exit-status.txt

python3 -u /work/compare_harness.py \
  --author-graph /work/author-graph.tsv \
  --all-starts \
  --verify-frozen-per-start /work/blind-results/per-start.tsv \
  --out-dir /work/comparison-results \
  "$@" 2>&1 | tee -a /work/comparison-results/run.log

STATUS="${PIPESTATUS[0]}"
END_UTC="$(date -u +%Y-%m-%dT%H:%M:%SZ)"
{
  echo "completed_at_utc=${END_UTC}"
  echo "exit_status=${STATUS}"
} >> /work/comparison-results/exit-status.txt

exit "${STATUS}"
