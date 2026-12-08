#!/usr/bin/env bash
set -euo pipefail
stage=$1
commit=$2
snapshot=$3
shift 3
review_base=/var/tmp/kqk-strict-20261126
case "$stage" in *[!a-z0-9-]*|'') exit 2;; esac
offline="$review_base/$stage"
install -d -m 0750 -o root -g kqkreview "$offline" "$offline/input"
install -d -m 0700 -o kqkreview -g kqkreview "$offline/work"
for name in instructions.md prompt.md; do
  install -m 0440 -o root -g kqkreview "$review_base/review/input/$name" "$offline/input/$name"
done
git show "$commit:$snapshot/sha256.json" > "$offline/source-manifest.json"
for name in "$@"; do
  case "$name" in *[!A-Za-z0-9._-]*|'') exit 2;; esac
  git show "$commit:$snapshot/$name" > "$offline/work/$name"
  chmod 0444 "$offline/work/$name"
done
python3 - "$offline" "$@" <<'PY'
from pathlib import Path
import hashlib, json, sys
root = Path(sys.argv[1])
expected = json.loads((root / "source-manifest.json").read_text())
for name in sys.argv[2:]:
    data = (root / "work" / name).read_bytes()
    assert hashlib.sha256(data).hexdigest() == expected[name], name
print("All executable inputs match their frozen Git blobs and SHA-256 manifest.")
PY
