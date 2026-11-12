#!/usr/bin/env bash
set -euo pipefail
umask 077
base=/var/tmp/kqk-knight-follow-7cba5bc-coordinator
candidate=7cba5bc267711c0c1aee5c89335c87f7e58fe1a8
independent_commit=$1
evidence=decisions/evidence/gemini-kqk-knight-follow-review-2026-11-11
git cat-file -e "$independent_commit:$evidence/independent-full/manifest.json"
git show "$independent_commit:$evidence/independent-full/summary.json" |
    python3 -c 'import json,sys; result=json.load(sys.stdin); assert result["full_domain"] is True and result["starts"] == 144508'
git merge-base --is-ancestor "$candidate" "$independent_commit"
source="$base/author-source"
output="$base/author-verification"
mkdir "$source" "$output"
git archive "$candidate" Cargo.toml Cargo.lock src tests tools | tar -xf - -C "$source"
cd "$source"
export CARGO_TARGET_DIR="$base/author-target"
cargo=/root/.cargo/bin/cargo
binary="$CARGO_TARGET_DIR/release/kqk_daniel"
{
    date --iso-8601=seconds
    "$cargo" --version
    /root/.cargo/bin/rustc --version
    uname -r
} > "$output/environment.txt"
"$cargo" test --locked --offline knight_follow > "$output/cargo-test.stdout.log" 2> "$output/cargo-test.stderr.log"
"$cargo" build --locked --offline --release --bin kqk_daniel > "$output/cargo-build.stdout.log" 2> "$output/cargo-build.stderr.log"
"$binary" --knight-follow build-id > "$output/build-id.txt"
"$binary" --knight-follow graph > "$output/author-graph.tsv" 2> "$output/graph.stderr.log"
test ! -s "$output/graph.stderr.log"
PYTHONPATH="$source/tools:$source/tools/checks:/var/tmp/kqk-knight-follow-7cba5bc-isolated/mechanics" \
METHOD_BINARY_DIR="$CARGO_TARGET_DIR/release" \
PYTHONDONTWRITEBYTECODE=1 python3 - "$output" "$candidate" "$independent_commit" <<'PY'
import hashlib
import json
from pathlib import Path
import sys
from acyclic_board_history import graph_history
from method_graph import verify
from method_tools import artifact_identity

output = Path(sys.argv[1])
graph = output / "author-graph.tsv"
identity, binary = artifact_identity("queen")
with graph.open(encoding="utf-8") as stream:
    total, always_mates, longest = verify(stream, "queen")
history = graph_history(graph)
with graph.open("rb") as stream:
    graph_sha = hashlib.file_digest(stream, "sha256").hexdigest()
summary = {
    "author_source_commit": sys.argv[2],
    "independent_evidence_frozen_in": sys.argv[3],
    "author_runtime_source_identity": identity,
    "author_binary_sha256": binary,
    "author_graph_sha256": graph_sha,
    "legal_starts": total,
    "always_mates": always_mates,
    "max_white_moves": longest,
    "author_both_turn_history": history,
    "clock_assumption": "Halfmove clock zero. Every verified terminal line has at most 2*max_white_moves-1 plies.",
}
assert total == always_mates and history["passed"] and 2 * longest - 1 < 100
with (output / "author-verification.json").open("x", encoding="utf-8") as stream:
    json.dump(summary, stream, indent=2)
    stream.write("\n")
print(json.dumps(summary, indent=2))
PY
date --iso-8601=seconds > "$output/end.txt"
