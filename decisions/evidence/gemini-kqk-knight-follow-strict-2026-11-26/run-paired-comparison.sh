#!/usr/bin/env bash
set -euo pipefail
base=/var/tmp/kqk-strict-20261126
scratch=target/gemini-strict-2026-11-26
evidence=decisions/evidence/gemini-kqk-knight-follow-strict-2026-11-26
freeze=$1
statistics=$2
offline="$base/paired-comparison"
git cat-file -e "$freeze:$evidence/stage2-result/sha256.json"
bash "$scratch/prepare-offline.sh" paired-comparison "$freeze" "$evidence/stage1" selector.py
git show "$freeze:$evidence/coordinator-paired.py" > "$offline/work/coordinator-paired.py"
chmod 0444 "$offline"/work/*.py
install -m 0440 -o root -g kqkreview "$scratch/author-graph.tsv" "$offline/input/author-graph.tsv"
install -m 0440 -o root -g kqkreview "$statistics" "$offline/input/independent-per-start.tsv"
sha256sum "$offline"/work/*.py "$offline"/input/*tsv
date --utc --iso-8601=seconds > "$offline/started-utc"
set +e
timeout --signal=INT --kill-after=30s 7m runuser -u kqkreview -- env STRICT_OFFLINE_RUN="$offline" \
  "$base/offline-launch" review /usr/bin/python3 -u /work/coordinator-paired.py \
  --graph /input/author-graph.tsv --per-start /input/independent-per-start.tsv \
  --runtime c2ae5cb5aed561e8 --output /work/comparison > "$offline/run.log" 2>&1
status=$?
set -e
date --utc --iso-8601=seconds > "$offline/ended-utc"
printf '%s\n' "$status" > "$offline/exit-code"
cat "$offline/run.log"
exit "$status"
