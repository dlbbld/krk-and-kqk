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

from pathlib import Path as _LabelPath
import sys as _label_sys
_label_sys.path.insert(0, str(_LabelPath(__file__).resolve().parents[1]))
from rule_labels import legacy, legacy_document, legacy_text

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
from method_tools import artifact_identity, command, source_digest

LEGEND = "(*) When this instruction applies, it allows exactly one move."
MARKERS = r"(?m)(?<=\*\*) \*(?= |$)| \*$"
# KRK half-board 2.R5/2.F5 Check with mate trap (FR7/FF7 internally): the
# check is the rule's own move, marked on the title. Since 2026-11-30 the two
# moves that follow a refusal (FR7.2, FR7.3) stand in separate sections
# after phase two, for rank play and for file play; each ends with the mark.
STEP_MARKERS = r"(?m)^  [123]\. \*(?= )"   # the former "1. * Move" form; now unused
TRAP_STEPS = {"krk-half-board-method.md": ("FR7", "FF7")}
TRAP_MATE_MARKERS = 4
# KRK half-board 0.1 and 0.2 Stalemate trap (Z1/Z2 internally, 2026-11-14) are
# three-move manoeuvres. The controller labels the moves Z1.1-Z1.3 and
# Z2.1-Z2.3; a move ends with the mark exactly when it always allows one move.
CASE_STEPS = {"krk-half-board-method.md": ("Z1", "Z2")}
# KRK quarter-board 1.1 and 2.1 (C1/B1) start the rare corner start mate, whose
# later moves the controller labels Quick. Every task move is a single
# prescribed move. 1.1/2.1 carry no (*); since 2026-11-14 (Daniel) each of the
# task's eight numbered steps ends with one.
TASK_MARKERS = 8
MATING_TASK = {"C1", "B1", "Quick"}
DOCUMENTS = {
    "krk-half-board-method.md": ("half",),
    "krk-quarter-board-method.md": ("quarter",),
    "kqk-knight-follow-method.md": ("queen",),
    "kqk-knight-push-method.md": ("queen-push",),
    "kqk-half-board-method.md": ("queen-half",),
    "kqk-quarter-board-method.md": ("queen-quarter",),
}


def verify_markers(results):
    counts = {}
    for filename, methods in DOCUMENTS.items():
        flags = {}
        for method in methods:
            for label, row in results["methods"][method]["rules"].items():
                flags.setdefault(label, []).append(row["always_one_move"])
        expected = {label for label, values in flags.items() if all(values)}
        if "R2.2" in expected:
            assert "R2" in expected
            expected.remove("R2.2")
        # KRK quarter-board 5.R2/5.F2: wait, then mate, as two numbered steps.
        for parent in ("MR2", "MF2"):
            if parent + ".2" in expected:
                assert parent in expected
                expected.remove(parent + ".2")
        if "R5.2" in expected:
            assert "R5" in expected
            expected.remove("R5.2")
        for parent in TRAP_STEPS.get(filename, ()):
            parts = {parent, parent + ".2", parent + ".3"}
            if parts & expected:
                assert parts <= expected, (filename, parent, parts - expected)
                expected -= parts - {parent}
        case_rules = CASE_STEPS.get(filename, ())
        case_marked = {rule: {i for i in (1, 2, 3) if f"{rule}.{i}" in expected}
                       for rule in case_rules}
        expected -= {f"{rule}.{i}" for rule in case_rules for i in (1, 2, 3)}
        text = legacy_document((ROOT / "docs/methods" / filename).read_text(encoding="utf-8"), methods[0])
        instructions = re.split(r"^## (?:Explanations?|Understanding the method)",
                                text, maxsplit=1, flags=re.M)[0]
        task = filename == "krk-quarter-board-method.md"
        if task:
            assert MATING_TASK <= expected, (filename, MATING_TASK - expected)
            expected -= MATING_TASK
            verify_mating_task(instructions)
        legend = ("An instruction marked (*) allows exactly one move when it applies."
                  if filename in {"krk-half-board-method.md", "krk-quarter-board-method.md",
                                  "kqk-knight-follow-method.md"} else LEGEND)
        assert " ".join(instructions.split()).count(legend) == 1, filename
        assert "This rule allows exactly one move per White turn." not in instructions
        # The mating task follows the last rule; its marks are counted apart.
        rule_text = re.split(r"(?m)^#{3,4} Rare corner start mate", instructions, maxsplit=1)[0] if task else instructions
        # So are the marks of the half-board's trap mate.
        trap_mate = bool(TRAP_STEPS.get(filename))
        if trap_mate:
            rule_text, trap_section = re.split(r"(?m)(?=^### Trap mate in rank play )", rule_text, maxsplit=1)
            verify_trap_mate(trap_section)
        rules = list(re.finditer(r"^- \*\*([A-Z]+\d+)\b", rule_text, re.M))
        found = set()
        markers = 0
        for i, rule in enumerate(rules):
            label = rule.group(1)
            end = rules[i+1].start() if i+1 < len(rules) else len(rule_text)
            block = rule_text[rule.start():end]
            title = re.match(r"- \*\*.*?\*\*", block, re.S)
            assert title, (filename, label)
            on_title = block[title.end():].startswith(" *")
            steps = (2 if filename == "krk-quarter-board-method.md" and label in ("R2", "MR2", "MF2")
                     or filename == "kqk-quarter-board-method.md" and label == "R5"
                     else 0)
            if label in case_rules:
                assert not on_title, (filename, label)
                numbered = list(re.finditer(
                    r"^  ([123])\. [^\n]*(?:\n     [^\n]*)*", block, re.M))
                assert [int(step.group(1)) for step in numbered] == [1, 2, 3], (filename, label)
                assert [step.group().endswith(" *") for step in numbered] == [
                    i in case_marked[label] for i in (1, 2, 3)], (filename, label)
                assert len(re.findall(MARKERS, block)) == len(case_marked[label])
                markers += len(case_marked[label])
                continue
            wanted = steps or 1
            actual = len(re.findall(MARKERS, block))
            if label not in expected:
                assert actual == 0, (filename, label, actual)
                if task and label in MATING_TASK:
                    assert block.rstrip().endswith("perform the rare corner start mate."), (filename, label)
                continue
            assert actual == wanted, (filename, label, actual, wanted)
            if steps:
                assert not on_title, (filename, label)
                numbered = list(re.finditer(
                    r"^  ([123])\. [^\n]*(?:\n     [^\n]*)*", block, re.M))
                assert [int(step.group(1)) for step in numbered] == list(range(1, steps+1))
                assert all(step.group().endswith(" *") for step in numbered)
            else:
                assert on_title, (filename, label)
            found.add(label)
            markers += actual
        assert found == expected, (filename, found, expected)
        if task:
            markers += TASK_MARKERS
        if trap_mate:
            markers += TRAP_MATE_MARKERS
        assert (len(re.findall(MARKERS, instructions))
                + len(re.findall(STEP_MARKERS, instructions))) == markers, filename
        assert r"\*" not in instructions, filename
        counts[filename] = markers
    return counts


def verify_trap_mate(section):
    """Rank play and file play: a numbered two-move manoeuvre each, every
    move a single prescribed move ending with the mark."""
    parts = re.split(r"^### Trap mate in ", section, flags=re.M)[1:]
    assert [p.split("\n", 1)[0] for p in parts] == ["rank play (FR7)", "file play (FF7)"], parts
    for part in parts:
        assert "Perform this two-move manoeuvre:" in part, part
        steps = re.findall(r"(?m)^(\d)\. [^\n]*(?:\n   [^\n]*)*", part)
        assert [int(n) for n in re.findall(r"(?m)^(\d)\. ", part)] == [1, 2], part
        assert part.count(": mate. *") == 1, part
    steps = re.findall(r"(?m)^\d\. [^\n]*(?:\n   [^\n]*)*", section)
    assert len(steps) == TRAP_MATE_MARKERS and all(step.endswith(" *") for step in steps), steps
    assert len(re.findall(MARKERS, section)) == TRAP_MATE_MARKERS


def verify_mating_task(instructions):
    """The task text prescribes each move: per orientation a numbered
    three-move sequence and a numbered one-move alternative, no search."""
    section = re.split(r"(?m)^#{3,4} Rare corner start mate", instructions, maxsplit=1)[1]
    parts = re.split(r"^#{4,5} ", section, flags=re.M)[1:]
    assert [p.split("\n", 1)[0] for p in parts] == [
        "A: kings sharing a file", "B: kings sharing a rank"], parts
    for part in parts:
        sequence, other = part.split("Otherwise:", 1)
        assert [int(n) for n in re.findall(r"(?m)^(\d)\. ", sequence)] == [1, 2, 3], part
        assert [int(n) for n in re.findall(r"(?m)^(\d)\. ", other)] == [1], part
        assert sequence.count("This is mate.") == 1 and other.count("This is mate.") == 1, part
    assert "No mating search is required." in section
    steps = re.findall(r"(?m)^\d\. [^\n]*(?:\n   [^\n]*)*", section)
    assert len(steps) == TASK_MARKERS and all(step.endswith(" *") for step in steps), steps
    assert len(re.findall(MARKERS, section)) == TASK_MARKERS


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
            choices.setdefault(legacy(method, fields[6].split()[0]), set()).add(fields[3])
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
    parser.add_argument("--output", type=Path)
    parser.add_argument("--verify-only", type=Path,
                        help="Check current markers against retained graph counts without rerunning graphs")
    args = parser.parse_args()
    if args.verify_only:
        retained = json.loads(args.verify_only.read_text(encoding="utf-8"))
        source = source_digest()
        assert all(row["source"] == source for row in retained["methods"].values())
        result = {
            "source": source,
            "checker_sha256_lf": hashlib.sha256(
                Path(__file__).read_bytes().replace(b"\r\n", b"\n")).hexdigest(),
            "retained_counts_sha256_lf": hashlib.sha256(
                args.verify_only.read_bytes().replace(b"\r\n", b"\n")).hexdigest(),
            "document_marker_counts": verify_markers(retained),
        }
        output = json.dumps(result, indent=2, sort_keys=True) + "\n"
        if args.output:
            args.output.parent.mkdir(parents=True, exist_ok=True)
            args.output.write_text(output, encoding="utf-8")
        print(output, end="")
        return
    if args.output is None:
        parser.error("--output is required unless --verify-only is used")
    results = {"checker_sha256_lf": hashlib.sha256(
        Path(__file__).read_bytes().replace(b"\r\n", b"\n")).hexdigest(),
        "methods": {}}
    for method in ("half", "half-optimized", "quarter", "queen", "queen-half",
                   "queen-quarter", "queen-push"):
        result = count_method(method)
        results["methods"][method] = result
        print(method, result["states"], "states; one-move rules:",
              ", ".join(label for label, row in result["rules"].items()
                        if row["always_one_move"]), flush=True)
    results["document_marker_counts"] = verify_markers(results)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(results, indent=2, sort_keys=True) + "\n",
                           encoding="utf-8")


if __name__ == "__main__":
    main()
