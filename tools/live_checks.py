#!/usr/bin/env python3
"""Run every current method checker against the built controllers.

Part of the release verification commands in README.md. Build first with
`cargo build --release --bins`. The script exports all seven complete graphs
into target/live/graphs/, then runs:

- the document models and pairings: KQK knight approach, KQK quarter-board
  and KRK quarter-board;
- continuation texts, rule forms (If-conditions), move-choice markers,
  finishing tables, Knight Push's own finishing detector on every legal start
  with its geometry and board-symmetry audit, queen terminal
  choices, the KQK quarter-board L1 replay and the KQK half-board corner
  alignment;
- the optional KRK half-board optimization replay and all example games;
- per method: exit states, skipped conditions, and third-occurrence board
  history for both turns.

All results go to target/live/; no permanent evidence is written. Checkers
that compare their inputs with Git require a clean, committed checkout.
Exit status 0 means every check passed.

Usage: live_checks.py [--only NAME ...]
"""
import argparse
from collections import defaultdict
import json
from pathlib import Path
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
BIN = ROOT / "target/release"
OUT = ROOT / "target/live"
GRAPHS = OUT / "graphs"
PY = sys.executable

METHODS = {  # name: (binary, selector); names follow exit_state_check.py
    "krk-half": ("krk_daniel", "--half"),
    "krk-half-optimized": ("krk_daniel", "--half-optimized"),
    "krk-quarter": ("krk_daniel", "--quarter"),
    "kqk-half": ("kqk_daniel", "--half"),
    "kqk-quarter": ("kqk_daniel", "--quarter"),
    "kqk-knight-approach": ("kqk_daniel", "--knight-approach"),
    "kqk-knight-push": ("kqk_daniel", "--knight-push"),
}
DOCUMENTED = [m for m in METHODS if m != "krk-half-optimized"]  # exit-state scope


def checker_commands():
    c = "tools/checks/"
    out = lambda name: str(OUT / f"{name}.json")
    commands = [
        ("knight-document-model", [PY, c + "kqk_knight_document_model.py", "--output", out("knight-document-model")]),
        ("knight-push-document-model", [PY, c + "kqk_knight_push_document_model.py", "--output", out("knight-push-document-model")]),
        ("kqk-quarter-document-model", [PY, c + "kqk_quarter_document_model.py", "--output", out("kqk-quarter-document-model")]),
        ("krk-quarter-pairing", [PY, c + "krk_quarter_continuation_check.py", "--output", out("krk-quarter-pairing")]),
        ("continuations", [PY, c + "explicit_continuations_check.py"]),
        ("rule-forms", [PY, c + "rule_form_check.py", "--output", out("rule-forms")]),
        ("unused-definitions", [PY, c + "unused_definition_check.py", "--output", out("unused-definitions")]),
        ("move-choice-markers", [PY, c + "move_choice_counts.py", "--output", out("move-choice-markers")]),
        ("finishing-tables", [PY, c + "kqk_final_cage_table_check.py", "--output", out("finishing-tables")]),
        ("knight-push-finishing-and-symmetry", [PY, c + "knight_push_review_check.py",
                                                "--graph", str(GRAPHS / "kqk-knight-push.tsv"),
                                                "--binary-dir", str(BIN),
                                                "--output", out("knight-push-finishing-and-symmetry")]),
        ("queen-terminal-choices", [PY, c + "kqk_terminal_choices_check.py", "--output", out("queen-terminal-choices")]),
        ("kqk-quarter-l1-replay", [PY, c + "kqk_quarter_l1_check.py", "--output", out("kqk-quarter-l1-replay")]),
        ("krk-half-optional-optimization", [PY, c + "krk_half_optional_optimization_check.py", "--output", out("krk-half-optional-optimization")]),
        ("example-games", [PY, c + "example_games_check.py", "--output", out("example-games")]),
    ]
    for m in DOCUMENTED:
        graph = str(GRAPHS / f"{m}.tsv")
        commands.append((f"exit-state-{m}", [PY, c + "exit_state_check.py", m, graph, "--json", out(f"exit-state-{m}")]))
        commands.append((f"skipped-condition-{m}", [PY, c + "skipped_condition_check.py", m, graph]))
    return commands


def export_graphs():
    GRAPHS.mkdir(parents=True, exist_ok=True)
    for name, (binary, selector) in METHODS.items():
        with (GRAPHS / f"{name}.tsv").open("w", encoding="utf-8") as stream:
            subprocess.run([str(BIN / binary), selector, "graph"], stdout=stream, check=True)


def board_history(name):
    """Third occurrence of a board on one path, for both turns, ignoring method memory."""
    sys.path.insert(0, str(ROOT / "tools/checks"))
    from acyclic_board_history import controls, repetition_groups
    from exit_state_check import Pos
    positions, lengths, children = [], [], []
    white, black = defaultdict(dict), defaultdict(dict)
    with (GRAPHS / f"{name}.tsv").open(encoding="utf-8") as stream:
        for line in stream:
            f = line.rstrip("\n").split("\t")
            if f[0] == "node":
                index = int(f[1])
                p = Pos.from_fen(f[5])
                positions.append(p)
                lengths.append(int(f[4]))
                children.append(set())
                white[p.wk, p.wp, p.bk][index] = children[index]
            elif f[0] == "edge":
                parent = int(f[1])
                p = positions[parent].after(f[3])
                targets = black[p.wk, p.wp, p.bk].setdefault(parent, set())
                if f[5] != "-":
                    children[parent].add(int(f[5]))
                    targets.add(int(f[5]))
    order = sorted(range(len(positions)), key=lambda i: -lengths[i])
    rows = {"white": repetition_groups(children, white, order),
            "black": repetition_groups(children, black, order)}
    passed = all(r["groups_with_a_third_visit_on_one_path"] == 0 for r in rows.values())
    return passed, {"controls": controls(), **rows}


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--only", nargs="*", help="run only the named checks")
    args = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    started = time.monotonic()
    export_graphs()
    results = {}
    for name, command in checker_commands():
        if args.only and name not in args.only:
            continue
        t = time.monotonic()
        with (OUT / f"{name}.log").open("w", encoding="utf-8") as log:
            code = subprocess.run(command, cwd=ROOT, stdout=log, stderr=subprocess.STDOUT).returncode
        results[name] = {"passed": code == 0, "exit": code, "seconds": round(time.monotonic() - t, 1)}
        print(f"{'PASS' if code == 0 else 'FAIL'}  {name}  ({results[name]['seconds']} s)", flush=True)
    for m in METHODS:
        name = f"board-history-{m}"
        if args.only and name not in args.only:
            continue
        t = time.monotonic()
        passed, detail = board_history(m)
        (OUT / f"{name}.json").write_text(json.dumps(detail, indent=1) + "\n", encoding="utf-8")
        results[name] = {"passed": passed, "seconds": round(time.monotonic() - t, 1)}
        print(f"{'PASS' if passed else 'FAIL'}  {name}  ({results[name]['seconds']} s)", flush=True)
    failed = [n for n, r in results.items() if not r["passed"]]
    summary = {"results": results, "failed": failed, "passed": not failed,
               "seconds": round(time.monotonic() - started, 1)}
    (OUT / "summary.json").write_text(json.dumps(summary, indent=1) + "\n", encoding="utf-8")
    print(f"\n{len(results) - len(failed)} of {len(results)} live checks passed" +
          (f"; failed: {', '.join(failed)}" if failed else ""))
    return 0 if not failed else 1


if __name__ == "__main__":
    sys.exit(main())
