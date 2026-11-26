#!/usr/bin/env bash
set -euo pipefail
review_base=/var/tmp/kqk-20261126
receiver="$review_base/receiver"
candidate=cd5a4965c298db770d35e1e5af50b940f49f0143
frozen=e0b96693baede048a945675e4da22b2c2d67daee
evidence=decisions/evidence/gemini-high-level-kqk-knight-follow-2026-11-26
install -d -m 0750 -o root -g kqkreview "$receiver"
install -d -m 0700 -o kqkreview -g kqkreview "$receiver/work"
install -d -m 0750 -o root -g kqkreview "$receiver/input"
cp "$review_base/review/input/method.md" "$review_base/review/input/prompt.md" "$receiver/input/"
cp -r "$review_base/review/input/companion" "$receiver/input/"
chgrp -R kqkreview "$receiver/input"
chmod -R g+rX "$receiver/input"
git show "$frozen:$evidence/initial-derivation/kqk_method.py" > "$receiver/work/kqk_method.py"
git show "$frozen:$evidence/coordinator-check.py" > "$receiver/work/coordinator-check.py"
git show "$candidate:tools/checks/acyclic_board_history.py" > "$receiver/work/acyclic_board_history.py"
chmod 0444 "$receiver"/work/*.py
sed 's@review_run="$review_base/$review_kind"@review_run="$review_base/receiver"@' "$review_base/offline-launch" > "$review_base/receiver-launch"
chmod 0755 "$review_base/receiver-launch"
sha256sum "$receiver"/work/*.py
runuser -u kqkreview -- "$review_base/receiver-launch" review /usr/bin/python3 /work/coordinator-check.py --limit 200 --output /work/smoke
