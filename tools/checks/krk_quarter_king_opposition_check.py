"""Check that the quarter-board King opposition rule changed only labels.

On 2026-10-15 Daniel split FR3/FF3 "Approach" into FR3/FF3 "King opposition"
(kings across the edge: our king steps onto the rook's line, guarding it) and
FR4/FF4 "Approach". This checker exports the current graphs, maps both new
labels back to "Approach", and requires every payload to equal the graphs
recorded after the final-cage split, at runtime source f5accd12f6d7093e.

Usage: python tools/checks/krk_quarter_king_opposition_check.py
       [--binary-dir DIR] [--output PATH]
Default output: target/krk-quarter-king-opposition.json (ignored).
"""
import argparse
import hashlib
import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools" / "checks"))
from explicit_continuations_check import run  # noqa: E402

# Graph payloads (without the source line) recorded at runtime source
# f5accd12f6d7093e in krk-quarter-final-cage-split-results.json.
BEFORE = {
    "KRK quarter-board": "5e5035c14df59f0a642b53601292ce6f56ab81f0dc0fc6182ab2b5e918689ea4",
    "KRK half-board": "8ff78d178a04803d253386731404e1d0221e5362f672c5bd51d9795e38d3937b",
    "KQK cage-knight": "783f67ba3ae11d80751e88b4c09974de5e656f372dcf73a00de15013d4c038dd",
    "KQK half-board": "113c6a4fc49d6eec8c28380870f607d20348af0503025f8499fdab5f69f81070",
}
RECORD = ROOT / "decisions" / "evidence" / "krk-quarter-final-cage-split-results.json"
OLD_LABEL = {
    "FR3 King opposition": "FR3 Approach",
    "FR4 Approach": "FR3 Approach",
    "FF3 King opposition": "FF3 Approach",
    "FF4 Approach": "FF3 Approach",
}
METHODS = [
    ("KRK quarter-board", "krk_daniel", "--quarter"),
    ("KRK half-board", "krk_daniel", "--half"),
    ("KQK cage-knight", "kqk_daniel", "--cage-knight"),
    ("KQK half-board", "kqk_daniel", "--half"),
]


def relabel(payload):
    lines, counts = [], Counter()
    for line in payload.split("\n"):
        parts = line.split("\t")
        if parts[0] == "edge" and parts[6] in OLD_LABEL:
            counts[parts[6]] += 1
            parts[6] = OLD_LABEL[parts[6]]
        lines.append("\t".join(parts))
    return "\n".join(lines), dict(sorted(counts.items()))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--binary-dir", type=Path, default=ROOT / "target" / "release")
    parser.add_argument("--output", type=Path,
                        default=ROOT / "target" / "krk-quarter-king-opposition.json")
    args = parser.parse_args()
    recorded = json.loads(RECORD.read_text())["methods"]
    checker = Path(__file__).read_bytes().replace(b"\r\n", b"\n")
    result = {"checker_sha256_lf": hashlib.sha256(checker).hexdigest(), "methods": {}}
    ok = True
    for name, binary, flag in METHODS:
        graph = run(args.binary_dir / binary, flag, "graph")
        source, payload = graph.split("\n", 1)
        before = BEFORE[name]
        assert before == recorded[name]["graph_payload_sha256"], name
        compared, counts = relabel(payload) if name == "KRK quarter-board" else (payload, {})
        same = hashlib.sha256(compared.encode()).hexdigest() == before
        ok &= same
        result["methods"][name] = {
            "source": source.split("\t")[1],
            "graph_payload_sha256": hashlib.sha256(payload.encode()).hexdigest(),
            "relabelled_edges": counts,
            "equal_to_previous_graph": same,
            "audit": run(args.binary_dir / binary, flag, "audit").strip().splitlines(),
        }
        print(f"{name}: equal to the previous graph{' after relabelling' if counts else ''}: "
              f"{same} {counts or ''}")
    result["passed"] = ok
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=1) + "\n")
    print("PASS" if ok else "FAIL", "->", args.output)
    raise SystemExit(0 if ok else 1)


if __name__ == "__main__":
    main()
