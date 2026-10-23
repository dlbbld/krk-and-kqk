"""Check FR1/FF1 of the quarter-board method as written, in two readings.

Codex's review of 2026-10-15 (finding Q1) noted that "move along its rank
towards the black king" can be read as a direction, letting the rook pass
Black's file. The text now adds "without crossing Black's file" (FR1) and
"without crossing Black's rank" (FF1). This checker computes FR1/FF1 from the
text in both readings, for every phase-four state of the exported graph:

- in an FR1/FF1 state, the computed move set must equal the one played;
- in an FR2-FR4/FF2-FF4 state, FR1/FF1 must supply no move.

The non-crossing reading must agree everywhere; the directional reading must
show the recorded disagreements, as a negative control.

Usage: python tools/checks/krk_quarter_fr1_reading_check.py
       [--binary-dir DIR] [--output PATH]
Default output: target/krk-quarter-fr1-reading.json (ignored).
"""
import argparse
import hashlib
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools" / "checks"))
from explicit_continuations_check import (  # noqa: E402
    adjacent, beyond, pieces, quarter_cage, read_graph, run,
)

EXPECTED_DIRECTIONAL = {"FF3": 12, "FR3": 12}


def name(s):
    return "abcdefgh"[s % 8] + str(s // 8 + 1)


def cage_size(r, b):
    """Squares in the cage, including the rook's rank and file."""
    width, height, _ = beyond(r, b)
    return (width + 1) * (height + 1)


def final_rook_target(r, b):
    width, height, (cf, cr) = beyond(r, b)
    df, dr = (1 if cf == 0 else -1), (1 if cr == 0 else -1)
    if height == 1:
        return (cf + 2 * df) + 8 * (cr + dr)
    return (cf + df) + 8 * (cr + 2 * dr)


def shrink(k, r, b, rank, noncrossing):
    """FR1 (rank) or FF1 (file) as written; empty if the rule does not apply."""
    target = final_rook_target(r, b)
    if r == target:
        return []
    along = (lambda s: s % 8) if rank else (lambda s: s // 8)
    step = 1 if rank else 8
    direction = (along(b) > along(r)) - (along(b) < along(r))
    found, s = [], r
    while True:
        nxt = s + direction * step
        if not 0 <= along(s) + direction <= 7 or nxt in (k, b):
            break
        s = nxt
        if (along(target) - along(s)) * direction < 0:
            break  # past the final rook target
        if noncrossing and (along(b) - along(s)) * direction <= 0:
            break  # on or beyond Black's file (rank)
        safe = not adjacent(s, b) or adjacent(s, k)
        if safe and quarter_cage(k, s, b) and cage_size(s, b) < cage_size(r, b):
            found.append(s)
    if not found:
        return []
    smallest = min(cage_size(s, b) for s in found)
    return sorted(name(r) + name(s) for s in found if cage_size(s, b) == smallest)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--binary-dir", type=Path, default=ROOT / "target" / "release")
    parser.add_argument("--output", type=Path,
                        default=ROOT / "target" / "krk-quarter-fr1-reading.json")
    args = parser.parse_args()
    graph = run(args.binary_dir / "krk_daniel", "--quarter", "graph")
    source, fens, labels, edges = read_graph(graph)
    played = defaultdict(set)
    for node, white, _black, _target, label in edges:
        played[node].add((label, white))
    states, disagree, examples = Counter(), {"directional": Counter(), "non-crossing": Counter()}, []
    for node, labs in labels.items():
        rule = next((l for l in labs if l[:2] in ("FR", "FF")), None)
        if rule is None:
            continue
        states[rule] += 1
        k, r, b = pieces(fens[node])
        actual = sorted(w for _, w in played[node])
        for reading in disagree:
            moves = shrink(k, r, b, rule.startswith("FR"), reading == "non-crossing")
            expected = actual if rule.endswith("1") else []
            if moves != expected:
                disagree[reading][rule] += 1
                if len(examples) < 6:
                    examples.append({"fen": fens[node], "reading": reading,
                                     "text_moves": moves, "rule": rule, "played": actual})
    ok = (not disagree["non-crossing"]
          and dict(disagree["directional"]) == EXPECTED_DIRECTIONAL)
    checker = Path(__file__).read_bytes().replace(b"\r\n", b"\n")
    result = {
        "checker_sha256_lf": hashlib.sha256(checker).hexdigest(),
        "source": source,
        "graph_payload_sha256": hashlib.sha256(graph.split("\n", 1)[1].encode()).hexdigest(),
        "phase_four_states": dict(sorted(states.items())),
        "disagreements": {k: dict(sorted(v.items())) for k, v in disagree.items()},
        "examples": examples,
        "passed": ok,
    }
    print(f"{source}: {sum(states.values())} phase-four states; disagreements "
          f"non-crossing {dict(disagree['non-crossing'])}, "
          f"directional {dict(disagree['directional'])}")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=1) + "\n")
    print("PASS" if ok else "FAIL", "->", args.output)
    raise SystemExit(0 if ok else 1)


if __name__ == "__main__":
    main()
