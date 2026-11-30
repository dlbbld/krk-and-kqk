#!/usr/bin/env python3
"""Check the two rule forms of instruction-structure.md in every method.

Daniel's template of 2026-10-27: a rule with a condition states it with
"If"; a rule without one gives its move, with approved final-rule statements
permitted before the move. An unconditional rule always
supplies a move, so it must be the last rule reached by reading in order:
the last rule of its group (a phase, subsection or rank/file block), or a
rule whose next rule is reached only by a continuation that names it.
The last rule of a phase/direction does not start with "If". A condition the
player must check must not be disguised as a statement. R4 and Knight Push's
FR5/FF5 have explicitly approved statements of their guaranteed reached positions.
KRK quarter-board 2.4 (B4) is the approved final rule with a necessary "If":
the player must see whether the rook is on our king's rank or file
(Daniel, 2026-11-13).

The documents are read directly; no controller is used. As a negative
control, the documents at commit CONTROL (before the 2026-10-27 rewrite)
must show the thirteen known colon-form rules and final conditionals Z2/R4.

Usage: rule_form_check.py [--output PATH]
"""
import argparse
import json
from pathlib import Path
import re
import subprocess
import sys

from pathlib import Path as _LabelPath
import sys as _label_sys
_label_sys.path.insert(0, str(_LabelPath(__file__).resolve().parents[1]))
from rule_labels import legacy, legacy_document, legacy_text, path_at

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools/checks"))
from explicit_continuations_check import rule_bullets

DOCUMENTS = {
    "KRK half-board": "krk-half-board-method.md",
    "KRK quarter-board": "krk-quarter-board-method.md",
    "KQK knight follow": "kqk-knight-follow-method.md",
    "KQK knight push": "kqk-knight-push-method.md",
    "KQK half-board": "kqk-half-board-method.md",
    "KQK quarter-board": "kqk-quarter-board-method.md",
}

# Approved preparatory steps before the "If" condition (PROJECT_DNA.md).
PREPARATORY = {
    ("KQK half-board", "B1"): "First exclude ",
    ("KRK half-board", "FR5"): "Determine the king approach square anew",
    ("KRK half-board", "FF5"): "Determine the king approach square anew",
    # 3.2 first determines the king shrink targets (Daniel, 2026-11-14).
    ("KRK quarter-board", "R2"): "Determine the king shrink targets from the rook's current square. ",
    # 3.3 does the same for the queen shrink targets (Daniel, 2026-11-14).
    ("KQK quarter-board", "R5"): "Determine the queen shrink targets from the queen's current square. ",
    # 4.2 first names the line from the cage type (Daniel, 2026-10-31).
    ("KQK knight push", "L2"): "With a one-rank quarter cage, the line is the queen's rank; ",
    ("KQK quarter-board", "L2"): "With a one-rank quarter cage, the line is the queen's rank; ",
}

FINAL_STATEMENTS = {
    ("KQK knight push", "FR5"): "Our king is on the waiting move target. Move our king ",
    ("KQK knight push", "FF5"): "Our king is on the waiting move target. Move our king ",
    ("KQK quarter-board", "R4"): "Our king is at king distance one from a queen shrink target. Move our king ",
}

# A final rule whose "If" is a necessary case distinction, not a test of whether
# the rule applies; it always supplies a move (Daniel, 2026-11-13).
FINAL_CONDITIONALS = {
    ("KRK quarter-board", "B4"): "If the rook is on our king's rank, ",
    # 3.4 King waiting move since 2026-11-29: out of opposition, otherwise into it.
    ("KRK quarter-board", "R3"): "If the kings are in opposition, ",
}

# Switches are conditional extensions, not phase-ending instructions. They left
# the half-board instructions on 2026-11-12; the pinned control document has them.
OPTIONAL_SWITCHES = {"FR0", "FF0"}

# Ways a rule names the rule where the next scan starts.
TARGET = re.compile(r"(?:continue with|play|starting with) ([A-Z]+\d+)\b")
# A declarative opening: a condition stated as a fact.
STATEMENT = re.compile(r"^(?:The|There|Our|Black's|Black|Moving)\b")

CONTROL = "0b31e3b"
CONTROL_FINDINGS = {
    "KRK half-board": ["B3", "FF3", "FR3", "Z2"],
    "KRK quarter-board": ["MF1", "MF2", "MR1", "MR2"],
    "KQK knight follow": ["K3"],
    "KQK half-board": ["B3", "FF2", "FR2"],
    "KQK quarter-board": ["B3", "R4", "ZB2"],
}


def groups(markdown):
    """Rule labels in reading order, split where a heading or block line intervenes."""
    instructions = re.split(r"^##+ Explanations", markdown, flags=re.M)[0]
    result, current = [], []
    for line in instructions.splitlines():
        rule = re.match(r"^- \*\*([A-Z]+\d+)\b", line)
        if rule:
            current.append(rule.group(1))
        elif line.startswith("#") or re.match(r"^\*\*(?:For|Otherwise)\b", line):
            if current:
                result.append(current)
            current = []
    if current:
        result.append(current)
    return result


def check(markdown, name):
    markdown = legacy_document(markdown, name)
    bodies = rule_bullets(markdown)
    targets = {t for body in bodies.values() for t in TARGET.findall(body)}
    problems = {}
    for group in groups(markdown):
        for i, rule in enumerate(group):
            body = bodies[rule]
            final = i + 1 == len(group) or group[i + 1] in targets
            prefix = PREPARATORY.get((name, rule))
            # An approved preparatory step applies only where the text uses it;
            # otherwise (e.g. an older document) the ordinary forms are checked.
            if prefix and body.startswith(prefix):
                if " If " not in body:
                    problems[rule] = "approved preparatory step no longer followed by If"
                continue
            if body.startswith("If "):
                approved = FINAL_CONDITIONALS.get((name, rule))
                if final and rule not in OPTIONAL_SWITCHES and not (approved and body.startswith(approved)):
                    problems[rule] = "final rule starts with If"
                continue
            statement = FINAL_STATEMENTS.get((name, rule))
            if statement and body.startswith(statement) and final:
                continue
            first = re.split(r"(?<=\.) ", body)[0]
            if STATEMENT.match(body) or re.match(r"^[^.]*?: [a-z]", first):
                problems[rule] = "condition stated as a fact, not with If"
            elif i + 1 < len(group) and group[i + 1] not in targets:
                problems[rule] = (f"unconditional, but {group[i + 1]} follows and is "
                                  "named by no continuation")
    return problems


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--output", type=Path, default=ROOT / "target/rule-form.json")
    args = ap.parse_args()
    ok, report = True, {}
    for name, filename in DOCUMENTS.items():
        path = ROOT / "docs/methods" / filename
        now = check(path.read_text(encoding="utf-8"), name)
        if name not in CONTROL_FINDINGS:
            ok &= not now
            report[name] = {"problems": now, "control": "method introduced after the pinned control"}
            print(f"{name}: problems {now or 'none'}; no historical document at {CONTROL}")
            continue
        old_text = subprocess.run(["git", "show", f"{CONTROL}:" + path_at(CONTROL, f"docs/methods/{filename}")],
                                  cwd=ROOT, check=True, capture_output=True, text=True).stdout
        before = check(old_text, name)
        control_ok = sorted(before) == CONTROL_FINDINGS[name]
        ok &= not now and control_ok
        report[name] = {"problems": now, "control_findings": before, "control_as_expected": control_ok}
        print(f"{name}: problems {now or 'none'}; control {sorted(before)} "
              f"{'(as expected)' if control_ok else '(UNEXPECTED)'}")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps({"passed": ok, "methods": report}, indent=1) + "\n",
                           encoding="utf-8")
    print("PASS" if ok else "FAIL", "->", args.output)
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
