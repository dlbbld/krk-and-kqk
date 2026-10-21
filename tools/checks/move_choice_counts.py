"""Count distinct White moves per selected rule on complete production graphs.

Scope is reachable position-and-method states, including every legal start and
all permitted choices/replies. This is a cardinality check, not a fresh proof
that the controller implements the prose or that the method is usable by humans.
"""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
from method_tools import artifact_identity, command

NOTE = "**Note:** This rule allows exactly one move per White turn."
DOCUMENTS = {
    "krk-half-board-method.md": ("half", "half-optimized"),
    "krk-quarter-board-method.md": ("quarter",),
    "kqk-cage-knight-method.md": ("queen",),
    "kqk-half-board-method.md": ("queen-half",),
    "kqk-quarter-board-method.md": ("queen-quarter",),
}


def verify_notes(results):
    counts = {}
    for filename, methods in DOCUMENTS.items():
        flags = {}
        for method in methods:
            for label, row in results["methods"][method]["rules"].items():
                flags.setdefault(label, []).append(row["always_one_move"])
        expected = {label for label, values in flags.items() if all(values)}
        if "R3.2" in expected:
            assert "R3" in expected
            expected.remove("R3.2")
        text = (ROOT / "docs/methods" / filename).read_text(encoding="utf-8")
        instructions = re.split(r"^## (?:Explanations?|Understanding the method)",
                                text, maxsplit=1, flags=re.M)[0]
        current = None
        found = []
        for line in instructions.splitlines():
            rule = re.match(r"^- \*\*([A-Z]+\d+)\b", line)
            if rule:
                current = rule.group(1)
            elif line.strip() == NOTE:
                assert line.startswith("  ") and current, (filename, line)
                found.append(current)
            elif line and not line[0].isspace():
                current = None
        assert len(found) == len(set(found)) and set(found) == expected, (
            filename, found, expected)
        counts[filename] = len(found)
    return counts


def count_method(method):
    source, binary = artifact_identity(method)
    process = subprocess.Popen(command(method, "graph"), stdout=subprocess.PIPE,
                               text=True, encoding="utf-8")
    rules = {}
    current = None
    choices = {}
    roots = states = edges = 0

    def finish():
        if current is None:
            return
        assert choices, current
        for label, moves in choices.items():
            row = rules.setdefault(label, {"counts": Counter(), "examples": {}})
            row["counts"][len(moves)] += 1
            row["examples"].setdefault(str(len(moves)), {
                "fen": current[1], "memory": current[2], "moves": sorted(moves)})

    assert process.stdout is not None
    for line in process.stdout:
        fields = line.rstrip("\n").split("\t")
        if fields[0] == "source":
            assert fields[1] == source
        elif fields[0] == "node":
            finish()
            assert int(fields[1]) == states
            assert fields[3] == "0" and fields[4] != "-", fields
            states += 1
            roots += int(fields[2])
            current = (fields[1], fields[5], fields[6])
            choices = {}
        elif fields[0] == "edge":
            assert current is not None and fields[1] == current[0]
            choices.setdefault(fields[6].split()[0], set()).add(fields[3])
            edges += 1
        else:
            assert fields[0] == "method", fields
    finish()
    assert process.wait() == 0
    assert roots == (175168 if method in ("half", "half-optimized", "quarter")
                     else 144508), roots
    for row in rules.values():
        row["counts"] = dict(sorted(row["counts"].items()))
        row["always_one_move"] = set(row["counts"]) == {1}
    return {"source": source, "binary_sha256": binary, "roots": roots,
            "states": states, "reply_edges": edges, "rules": rules}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    results = {"checker_sha256_lf": hashlib.sha256(
        Path(__file__).read_bytes().replace(b"\r\n", b"\n")).hexdigest(),
        "methods": {}}
    for method in ("half", "half-optimized", "quarter", "queen", "queen-half",
                   "queen-quarter"):
        result = count_method(method)
        results["methods"][method] = result
        print(method, result["states"], "states; one-move rules:",
              ", ".join(label for label, row in result["rules"].items()
                        if row["always_one_move"]), flush=True)
    results["document_note_counts"] = verify_notes(results)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(results, indent=2, sort_keys=True) + "\n",
                           encoding="utf-8")


if __name__ == "__main__":
    main()
