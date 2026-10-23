"""Check that splitting the quarter-board king rule changed only labels.

On 2026-10-15 Daniel split FR2/FF2 "Position the king" into FR2/FF2 "Build
the final cage" and FR3/FF3 "Approach". This checker exports the current
quarter-board graph, maps both new labels back to the old one, and requires
the payload to equal the graph recorded before the split. It also requires
the other three methods' graphs to be byte-identical to that record.

Usage: python tools/checks/krk_quarter_final_cage_split_check.py
       [--binary-dir DIR] [--output PATH]
Default output: target/krk-quarter-final-cage-split.json (ignored).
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
# 0fa00e1aa6006342, before the split, in explicit-continuations-results.json.
BEFORE = {
    "KRK quarter-board": "89208037b02b518da22c00099d57b34a6f4544447bdebaaf9d6e1d61b334be88",
    "KRK half-board": "8ff78d178a04803d253386731404e1d0221e5362f672c5bd51d9795e38d3937b",
    "KQK cage-knight": "783f67ba3ae11d80751e88b4c09974de5e656f372dcf73a00de15013d4c038dd",
    "KQK half-board": "113c6a4fc49d6eec8c28380870f607d20348af0503025f8499fdab5f69f81070",
}
RECORD = ROOT / "decisions" / "evidence" / "explicit-continuations-results.json"
OLD_LABEL = {
    "FR2 Build the final cage": "FR2 Position the king",
    "FR3 Approach": "FR2 Position the king",
    "FF2 Build the final cage": "FF2 Position the king",
    "FF3 Approach": "FF2 Position the king",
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
                        default=ROOT / "target" / "krk-quarter-final-cage-split.json")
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
