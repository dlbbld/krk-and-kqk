#!/usr/bin/env python3
"""Replay every published example game through the current method graphs.

Each PGN in docs/methods/examples must start at a legal start of its method,
every White move must be a move the method permits in the reached state
(method memory included), every Black reply must be legal, and the game must
end in the method's own mate. Illustrated games' rule tags must match the
selecting rule, too. The method is taken from the file name: krk-quarter, kqk-half,
kqk-quarter, kqk-knight-push and kqk-knight-follow games use those methods; fr0/ff0 games with the optional KRK
half-board optimization, except "decline" games that show the core method;
all other games use KRK half-board.

Usage: example_games_check.py [--binary-dir DIR] [--output PATH]
"""
import argparse
from collections import defaultdict
import json
from pathlib import Path
import re
import subprocess
import sys

import chess
import chess.pgn

ROOT = Path(__file__).resolve().parents[2]
EXAMPLES = ROOT / "docs/methods/examples"
SELECTORS = {
    "krk-half": ("krk_daniel", ["--half"]),
    "krk-half-optimized": ("krk_daniel", ["--half-optimized"]),
    "krk-quarter": ("krk_daniel", ["--quarter"]),
    "kqk-half": ("kqk_daniel", ["--half"]),
    "kqk-quarter": ("kqk_daniel", ["--quarter"]),
    "kqk-knight-push": ("kqk_daniel", ["--knight-push"]),
    "kqk-knight-follow": ("kqk_daniel", ["--knight-follow"]),
}


def method_of(name):
    if name.startswith("krk-quarter"):
        return "krk-quarter"
    if name.startswith("kqk-half"):
        return "kqk-half"
    if name.startswith("kqk-quarter"):
        return "kqk-quarter"
    if name.startswith("kqk-knight-push"):
        return "kqk-knight-push"
    if name.startswith("kqk-knight-follow"):
        return "kqk-knight-follow"
    if name.startswith(("fr0", "ff0")) and "decline" not in name:
        return "krk-half-optimized"
    return "krk-half"


def load(binary_dir, method):
    exe, args = SELECTORS[method]
    out = subprocess.run([str(binary_dir / exe), *args, "graph"], check=True,
                         capture_output=True, text=True).stdout
    roots, kids = {}, defaultdict(list)
    for line in out.splitlines():
        p = line.split("\t")
        if p[0] == "node" and p[2] == "1":
            roots[" ".join(p[5].split()[:4])] = p[1]
        elif p[0] == "edge":
            kids[p[1]].append((p[3], p[4], p[5], p[6].split()[0]))
    return roots, kids


def replay(path, roots, kids):
    game = chess.pgn.read_game(path.open(encoding="utf-8"))
    node = roots.get(" ".join(game.headers["FEN"].split()[:4]))
    if node is None:
        return "start is not a legal start of the method"
    game_nodes = list(game.mainline())
    board, moves = game.board(), [n.move for n in game_nodes]
    for i in range(0, len(moves), 2):
        options = [e for e in kids[node] if e[0] == moves[i].uci()]
        if not options:
            return f"White move {i // 2 + 1}. {moves[i].uci()} is not permitted"
        tag = re.search(r"\[%rule ([\w.()]+)\]", game_nodes[i].comment)
        if tag:
            options = [e for e in options if e[3] == tag[1]]
            if not options:
                return f"White move {i // 2 + 1}. has an incorrect rule annotation {tag[1]}"
        board.push(moves[i])
        if i + 1 == len(moves):
            if board.is_checkmate() and options[0][1] == "-":
                return None
            return "the game does not end in the method's mate"
        nxt = [e for e in options if e[1] == moves[i + 1].uci()]
        if not nxt:
            return f"Black reply {moves[i + 1].uci()} is not a legal reply"
        board.push(moves[i + 1])
        node = nxt[0][2]
    return "the game has no moves"


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--binary-dir", type=Path, default=ROOT / "target/release")
    ap.add_argument("--output", type=Path, default=ROOT / "target/example-games.json")
    args = ap.parse_args()
    files = sorted(EXAMPLES.glob("*.pgn"))
    graphs, failures = {}, {}
    for path in files:
        method = method_of(path.name)
        if method not in graphs:
            graphs[method] = load(args.binary_dir, method)
        problem = replay(path, *graphs[method])
        if problem:
            failures[path.name] = problem
    result = {"examples": len(files), "failures": failures,
              "passed": not failures and len(files) > 0}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=1) + "\n", encoding="utf-8")
    print(f"{len(files) - len(failures)} of {len(files)} example games replay through the current graphs")
    for name, problem in failures.items():
        print(f"  {name}: {problem}")
    return 0 if result["passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
