"""Check that every written continuation names the rule that is actually played.

Daniel decided on 2026-10-15 that "How to perform the instructions" must not
contain a general check, such as testing the phase Result after every Black
reply. Every exit must stand in the rule that makes the move. This checker
verifies that against the complete exported graph of each method.

For every White move with a Black reply, the rules played at the next state
must be ones the moving rule's written continuation allows. "Proceed to phase
N" allows phase N and the later phases reached by skipping entry conditions.
"Continue with X" allows the current phase's rules from X onwards in order.
A conditional continuation allows the union of its branches; the branch
itself cannot be seen from labels, but the controller selects phases from the
position, so a consistent label is a consistent branch.

`CONTINUATIONS` transcribes the instruction documents as of 2026-10-15.
`PREVIOUS` transcribes the four rules whose continuations changed, as they
read before, and serves as a negative control: it must find the known gaps.

Usage: python tools/checks/explicit_continuations_check.py [--binary-dir DIR]
       [--output PATH]
The default output is target/explicit-continuations.json (ignored).
"""
import argparse
import hashlib
import json
import os
import subprocess
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def rules(*names):
    return set(names)


# KRK quarter-board.
QC = rules("C1", "C2", "C3", "C4")
QB = rules("B1", "B2", "B3", "B4")
QR = rules("R1", "R2", "R3", "R4", "R5")
QF = rules("FR1", "FR2", "FF1", "FF2")
QM = rules("MR1", "MR2", "MF1", "MF2")
QUARTER = {
    "C2": QR | QF | QM,  # proceed to phase three
    "C3": QB | QR | QF | QM,  # proceed to phase two
    "C4": QC,  # continue with C1
    "B2": QR | QF | QM,
    "B3": QR | QF | QM,
    "B4": QB | QR | QF | QM,  # phase three if there is a cage, else B1
    "R1": QR | QF | QM,  # phase four if one-line cage, else R1
    "R2": QR | QF | QM,
    "R3": rules("R2", "R3", "R4", "R5"),  # continue with R2
    "R4": QR,
    "R5": QR,
    "FR1": rules("FR1", "FR2"),
    "FR2": rules("FR1", "FR2") | QM,  # phase five if final cage, else FR1
    "FF1": rules("FF1", "FF2"),
    "FF2": rules("FF1", "FF2") | QM,
    "MR2": rules("MR1"),
    "MF2": rules("MF1"),
}
QUARTER_PREVIOUS = dict(
    QUARTER, B4=QB, FR2=rules("FR1", "FR2"), FF2=rules("FF1", "FF2")
)

# KQK cage-knight.
KC = rules("C1", "C2", "C3")
KK = rules("K1", "K2", "K3")
KF = rules("F1", "F2", "F3", "F4")
KT = rules("T1", "T2", "T3")
KM = rules("M1")
CAGE_KNIGHT = {
    "C1": KK | KF | KT | KM,
    "C2": KC | KK | KF | KT | KM,  # phase two if valid cage, else C1
    "C3": KC,
    "K1": KF | KT | KM,
    "K2": KK | KT | KM,  # phase four if final cage, else K1
    "K3": KT | KM,
    "F1": KT | KM,
    "F2": KF,
    "F3": KF | KT | KM,
    "F4": KF,
    "T1": KM,
    "T2": KT,
    "T3": KT,
}
CAGE_KNIGHT_PREVIOUS = dict(CAGE_KNIGHT, C2=KC)

# Half-board methods: B1-B3, then FR/FF play with a held axis.
HB = rules("B1", "B2", "B3")
FR = rules("FR1", "FR2", "FR3", "FR4", "FR5", "FR6")
FF = rules("FF1", "FF2", "FF3", "FF4", "FF5", "FF6")


def half(b2):
    table = {"B1": FR | FF, "B2": b2, "B3": HB}
    table.update({r: FR for r in FR})
    table.update({r: FF for r in FF})
    return table


KRK_HALF = half(HB)  # never reaches a cage after B2; text unchanged
QUEEN_HALF = half(HB | FR | FF)  # phase two if there is a cage, else B1
QUEEN_HALF_PREVIOUS = half(HB)

METHODS = [
    ("KRK quarter-board", "krk_daniel", "--quarter", QUARTER, QUARTER_PREVIOUS),
    ("KRK half-board", "krk_daniel", "--half", KRK_HALF, KRK_HALF),
    ("KQK cage-knight", "kqk_daniel", "--cage-knight", CAGE_KNIGHT, CAGE_KNIGHT_PREVIOUS),
    ("KQK half-board", "kqk_daniel", "--half", QUEEN_HALF, QUEEN_HALF_PREVIOUS),
]

# Gaps the previous wording must show, per method.
EXPECTED_PREVIOUS = {
    "KRK quarter-board": {"B4 -> R1": 320, "FR2 -> MR1": 4, "FR2 -> MR2": 4,
                          "FF2 -> MF1": 4, "FF2 -> MF2": 4},
    "KRK half-board": {},
    "KQK cage-knight": {"C2 -> K1": 248, "C2 -> F2": 8},
    "KQK half-board": {"B2 -> FF5": 104, "B2 -> FF6": 24, "B2 -> FR5": 104, "B2 -> FR6": 24},
}


def run(binary, *args):
    command = [str(binary), *args]
    if os.name == "nt":
        path = binary.resolve()
        linux = "/mnt/" + str(path)[0].lower() + "/" + str(path)[3:].replace("\\", "/")
        command = ["wsl", "-d", "Ubuntu", "--", linux, *args]
    return subprocess.run(command, check=True, capture_output=True, text=True).stdout


def read_graph(text):
    source, labels, edges = None, defaultdict(set), []
    fens = {}
    for line in text.splitlines():
        parts = line.split("\t")
        if parts[0] == "source":
            source = parts[1]
        elif parts[0] == "node":
            fens[parts[1]] = parts[5]
        elif parts[0] == "edge":
            label = parts[6].split()[0]
            labels[parts[1]].add(label)
            edges.append((parts[1], parts[3], parts[4], parts[5], label))
    return source, fens, labels, edges


def gaps(table, fens, labels, edges):
    found, examples, checked = Counter(), {}, Counter()
    for node, white, black, target, label in edges:
        if target == "-" or label not in table:
            continue
        checked[label] += 1
        following = labels[target]
        if not following <= table[label]:
            for rule in sorted(following - table[label]):
                key = f"{label} -> {rule}"
                found[key] += 1
                examples.setdefault(key, f"{fens[node]} {white} {black}")
    return dict(sorted(found.items())), examples, dict(sorted(checked.items()))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--binary-dir", type=Path, default=ROOT / "target" / "release")
    parser.add_argument("--output", type=Path, default=ROOT / "target" / "explicit-continuations.json")
    args = parser.parse_args()
    checker = Path(__file__).read_bytes().replace(b"\r\n", b"\n")
    result = {"checker_sha256_lf": hashlib.sha256(checker).hexdigest(), "methods": {}}
    ok = True
    for name, binary, flag, current, previous in METHODS:
        binary = args.binary_dir / binary
        graph = run(binary, flag, "graph")
        audit = run(binary, flag, "audit").strip().splitlines()
        source, fens, labels, edges = read_graph(graph)
        now, now_examples, checked = gaps(current, fens, labels, edges)
        before, before_examples, _ = gaps(previous, fens, labels, edges)
        payload = graph.split("\n", 1)[1].encode()
        entry = {
            "source": source,
            "graph_payload_sha256": hashlib.sha256(payload).hexdigest(),
            "audit": audit,
            "edges_checked": checked,
            "gaps_current_wording": now,
            "gaps_current_examples": now_examples,
            "gaps_previous_wording": before,
            "gaps_previous_examples": before_examples,
        }
        result["methods"][name] = entry
        passed = not now and before == EXPECTED_PREVIOUS[name]
        ok &= passed
        print(f"{name}: {sum(checked.values())} edges checked; "
              f"gaps now {sum(now.values())}, previous wording {sum(before.values())} "
              f"{'(as expected)' if before == EXPECTED_PREVIOUS[name] else '(UNEXPECTED)'}")
        for key, count in before.items():
            print(f"    previous {key}: {count}  e.g. {before_examples[key]}")
        print(f"    {audit[0]}")
    result["passed"] = ok
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=1) + "\n")
    print("PASS" if ok else "FAIL", "->", args.output)
    raise SystemExit(0 if ok else 1)


if __name__ == "__main__":
    main()
