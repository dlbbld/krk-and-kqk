#!/usr/bin/env python3
"""Check that every method defines only the words its playing rules use.

Daniel's rule of 2026-10-27: a method stays lean. It takes a term from the
glossary only when its playing instructions need it. A defined term is used
when one of its forms occurs in the playing instructions ("## How to play" up
to the explanations), or in the definition of another used term (for
example "one-rank cage" inside "cage lock square of a one-line cage").

The documents are read directly; no controller is used. The forms come from
tools/glossary_inventory.json, plus the USAGE forms below for terms the
rules name in another grammatical form. As a negative control, the documents
at commit CONTROL must show exactly the known unused definitions.

Usage: unused_definition_check.py [--output PATH]
"""
import argparse
import json
from pathlib import Path
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
from glossary_gate import HEADING, pattern  # noqa: E402
from make_instruction_litmus import METHODS  # noqa: E402
from rule_labels import path_at  # noqa: E402

# Forms in which the rules use a term without repeating its defined name.
USAGE = {
    "size": ["smaller {piece} quarter cage", "smallest {piece} quarter cage"],
    "rook_size": ["smaller quarter cage", "smallest quarter cage", "smaller valid quarter cage", "smallest valid quarter cage"],
    "queen_size": ["smaller quarter cage", "smallest quarter cage", "smaller valid quarter cage", "smallest valid quarter cage"],
    "tightening": ["tighten", "tightening"],
    "king_towards": ["our king towards", "move it towards"],
    "queen_line_lock": ["one-line quarter cage's queen cage lock square"],
    "line_lock": ["cage lock square of the one-line cage", "one-line cage's cage lock square",
                  "cage lock square of the one-line quarter cage",
                  "one-line quarter cage's cage lock square",
                  "its cage lock square"],
}

# Verb forms of the two square definitions, as the KRK half-board rules have
# used them since 2026-11-28. They apply to the current documents only, so the
# pinned control keeps its findings.
CURRENT_USAGE = {
    "attacked": ["Black's king does not attack", "Black's king attacks"],
    "guarded": ["our king guards", "our own king guards"],
}

CONTROL = "d59b26d"  # before the 2026-10-27 removal of unused definitions
# Preserve the old vocabulary for the unchanged historical negative controls.
CONTROL_INVENTORY = "34954ed806558311fb56ea91695701f6a25d3ba5"
CONTROL_FINDINGS = {
    "krk-half": ["available", "guarded", "king_distance"],
    "krk-quarter": ["available", "empty_edge"],
    "kqk-knight-follow": ["size"],
    # Depth counts as unused in the old text only because its old "Tightening a
    # half cage" definition no longer matches the renamed glossary entry.
    "kqk-half": ["depth", "guarded"],
    "kqk-quarter": [],
}


def sections(text):
    text = text.replace("## How to follow the instructions", "## How to play")
    words = text.replace("## Definitions", "## The words").split("## The words", 1)[-1].split("## How to play", 1)[0]
    play = re.split(r"(?m)^## Explanations?\b", text.split("## How to play", 1)[1])[0]
    return words, play


def definitions(words, by_name):
    """Defined inventory id -> its definition text, in document order."""
    result = {}
    headings = list(HEADING.finditer(words))
    for index, match in enumerate(headings):
        key = by_name.get(match[1])
        if key is None:
            continue
        end = headings[index + 1].start() if index + 1 < len(headings) else len(words)
        result[key] = re.split(r"(?m)^### |^\|", words[match.end():end], maxsplit=1)[0]
    return result


def unused(text, method, inventory, current=False):
    group = "krk" if method.piece == "rook" else "kqk"
    inventory = [e for e in inventory if e.get("group", group) == group]
    by_name = {e["name"]: e["id"] for e in inventory}
    forms = {e["id"]: e["forms"] + USAGE.get(e["id"], [])
             + (CURRENT_USAGE.get(e["id"], []) if current else []) for e in inventory}
    words, play = sections(text)
    defined = definitions(words, by_name)

    def occurs(key, prose):
        prose = prose.replace("**", "")
        return any(pattern(f.replace("{piece}", method.piece)).search(prose) for f in forms[key])

    needed = {key for key in defined if occurs(key, play)}
    grew = True
    while grew:
        grew = False
        for key in set(defined) - needed:
            if any(occurs(key, defined[user]) for user in needed):
                needed.add(key)
                grew = True
    return sorted(set(defined) - needed)


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--output", type=Path, default=ROOT / "target/unused-definitions.json")
    args = ap.parse_args()
    inventory = json.loads((ROOT / "tools/glossary_inventory.json").read_text(encoding="utf-8"))
    control_inventory = json.loads(subprocess.check_output(
        ["git", "show", f"{CONTROL_INVENTORY}:tools/glossary_inventory.json"],
        cwd=ROOT, encoding="utf-8"))
    ok, report = True, {}
    for method in METHODS:
        now = unused((ROOT / "docs/methods" / method.source).read_text(encoding="utf-8"),
                     method, inventory, current=True)
        if method.key not in CONTROL_FINDINGS:
            ok &= not now
            report[method.key] = {"unused": now, "control": "method introduced after the pinned control"}
            print(f"{method.key}: unused {now or 'none'}; no historical document at {CONTROL}")
            continue
        old = subprocess.run(["git", "show", f"{CONTROL}:" + path_at(CONTROL, f"docs/methods/{method.source}")], cwd=ROOT,
                             check=True, capture_output=True, encoding="utf-8").stdout
        before = unused(old, method, control_inventory)
        control_ok = before == CONTROL_FINDINGS[method.key]
        ok &= not now and control_ok
        report[method.key] = {"unused": now, "control_unused": before,
                              "control_as_expected": control_ok}
        print(f"{method.key}: unused {now or 'none'}; control {before} "
              f"{'(as expected)' if control_ok else '(UNEXPECTED)'}")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps({"passed": ok, "methods": report}, indent=1) + "\n",
                           encoding="utf-8")
    print("PASS" if ok else "FAIL", "->", args.output)
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
