#!/usr/bin/env bash
set -euo pipefail
review_base=/var/tmp/kqk-20261126
measurement="$review_base/measurement"
frozen=2aa03cb57abbd864085fe861b6ac9aa094ad0c6a
evidence=decisions/evidence/gemini-high-level-kqk-knight-follow-2026-11-26/measurement-source
install -d -m 0750 -o root -g kqkreview "$measurement"
install -d -m 0700 -o kqkreview -g kqkreview "$measurement/work"
install -d -m 0750 -o root -g kqkreview "$measurement/input"
for file in method.md prompt.md; do
  install -m 0444 "$review_base/review/input/$file" "$measurement/input/$file"
done
cp -r "$review_base/review/input/companion" "$measurement/input/"
chgrp -R kqkreview "$measurement/input"
chmod -R g+rX "$measurement/input"
for file in kqk_method.py measure.py finish_measurement.py; do
  git show "$frozen:$evidence/$file" > "$measurement/work/$file"
done
chmod 0444 "$measurement"/work/*.py
git show "$frozen:$evidence/sha256.json" > "$measurement/source-sha256.json"
python3 - "$measurement" <<'PY'
import hashlib, json, sys
from pathlib import Path
d = Path(sys.argv[1])
expected = json.loads((d / "source-sha256.json").read_text())
for p in sorted((d / "work").glob("*.py")):
    assert hashlib.sha256(p.read_bytes()).hexdigest() == expected[p.name], p.name
print("All frozen executable source hashes match Git.")
PY
sed 's@review_run="$review_base/$review_kind"@review_run="$review_base/measurement"@' "$review_base/offline-launch" > "$review_base/measurement-launch"
chmod 0755 "$review_base/measurement-launch"
export TIMEFORMAT='Real seconds: %3R'
set +e
{
  time timeout --signal=INT --kill-after=30s 12m runuser -u kqkreview -- "$review_base/measurement-launch" review /usr/bin/python3 /work/finish_measurement.py \
    --limit 0 --per-start /work/per-start.tsv --reached /work/reached.tsv --summary /work/summary.json
} > "$measurement/run.log" 2>&1
exit_status=$?
printf '%s\n' "$exit_status" > "$measurement/exit-code"
exit "$exit_status"
