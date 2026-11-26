set -euo pipefail
base=/var/tmp/kqk-strict-20261126
scratch=target/gemini-strict-2026-11-26
evidence=decisions/evidence/gemini-kqk-knight-follow-strict-2026-11-26
stage_one=f71689d52f1599da490687bcf2af834065c556ba
offline="$base/coordinator-measurement"
bash "$scratch/prepare-offline.sh" coordinator-measurement "$stage_one" "$evidence/stage1" selector.py games.md
git show "$stage_one:$evidence/coordinator-strict-measure.py" > "$offline/work/coordinator-strict-measure.py"
git show "a9ccdb84779222d86f982b91f2cdb988f308e7df:tools/checks/acyclic_board_history.py" > "$offline/work/acyclic_board_history.py"
chmod 0444 "$offline"/work/*.py
sha256sum "$offline"/work/*.py
run=(runuser -u kqkreview -- env STRICT_OFFLINE_RUN="$offline" "$base/offline-launch" review /usr/bin/python3 /work/coordinator-strict-measure.py)
"${run[@]}" --limit 200 --output /work/smoke
timeout --signal=INT --kill-after=30s 10m "${run[@]}" --output /work/full > "$offline/run.log" 2>&1
cat "$offline/run.log"
