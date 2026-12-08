#!/usr/bin/env python3
"""Replay every published example game through the current method graphs.

Each PGN in docs/methods/examples must start at a legal start of its method,
every White move must be a move the method permits in the reached state
(method memory included), every Black reply must be legal, and the game must
end in the method's own mate. Illustrated games' rule tags must match the
selecting rule, too. The method is taken from the file name: krk-quarter and
kqk-knight-follow games use those methods; fr0/ff0 games with the optional KRK
half-board optimization, except "decline" games that show the core method;
all other games use KRK half-board.

The three complete games of the paper's Appendix B are checked the same way,
read from paper/paper.tex: the main line and every side line of each PGN block
must be permitted and end in mate, and the move table beside it must give the
same moves and, for each White move, the full rule label the graph gives.
The shading marks (\\shortreply) on the main line's Black replies are checked
against the graph, too: a reply is marked exactly when another legal reply to
the same White move would delay mate against White's fastest permitted play,
that is the fewest White moves to mate when Black always defends longest.

Usage: example_games_check.py [--binary-dir DIR] [--output PATH]
"""
import argparse
from collections import defaultdict
import json
import os
from pathlib import Path
import re
import subprocess
import sys

import io

import chess
import chess.pgn

ROOT = Path(__file__).resolve().parents[2]
BINARY_DIR = Path(os.environ.get("METHOD_BINARY_DIR", ROOT / "target/release"))
EXAMPLES = ROOT / "docs/methods/examples"
PAPER = ROOT / "paper/paper.tex"
PAPER_GAMES = {"app:game-half": "krk-half", "app:game-quarter": "krk-quarter",
               "app:game-follow": "kqk-knight-follow"}
SELECTORS = {
    "krk-half": ("krk_daniel", ["--half"]),
    "krk-half-optimized": ("krk_daniel", ["--half-optimized"]),
    "krk-quarter": ("krk_daniel", ["--quarter"]),
    "kqk-knight-follow": ("kqk_daniel", ["--knight-follow"]),
}


def method_of(name):
    if name.startswith("krk-quarter"):
        return "krk-quarter"
    if name.startswith("kqk-knight-follow"):
        return "kqk-knight-follow"
    if name.startswith(("fr0", "ff0")) and "decline" not in name:
        return "krk-half-optimized"
    return "krk-half"


def graph_executable(binary_dir, method):
    name, _ = SELECTORS[method]
    return binary_dir / (name + (".exe" if os.name == "nt" else ""))


def load(binary_dir, method):
    _, args = SELECTORS[method]
    out = subprocess.run([str(graph_executable(binary_dir, method)), *args, "graph"], check=True,
                         capture_output=True, text=True).stdout
    roots, kids = {}, defaultdict(list)
    for line in out.splitlines():
        p = line.split("\t")
        if p[0] == "node" and p[2] == "1":
            roots[" ".join(p[5].split()[:4])] = p[1]
        elif p[0] == "edge":
            kids[p[1]].append((p[3], p[4], p[5], p[6].split()[0], p[6]))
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


def paper_games(tex):
    """Return (label, method, PGN text, table rows) for each Appendix B game.

    A table row is (move number, White SAN, Black SAN or "", rule label)."""
    games = []
    for label, method in PAPER_GAMES.items():
        start = tex.index("\\label{%s}" % label)
        end = min([tex.index(f"\\label{{{other}}}") for other in PAPER_GAMES
                   if tex.index(f"\\label{{{other}}}") > start] + [len(tex)])
        part = tex[start:end]
        pgn = re.search(r"\\begin\{verbatim\}\n(.*?)\\end\{verbatim\}", part, re.S)[1]
        body = part[part.index("\\midrule"):part.index("\\bottomrule")]
        rows = []
        for line in body.splitlines():
            m = re.match(r"\s*(\d+) & (.*?) & (.*?) & (.*?) \\\\\s*$", line)
            if m:
                clean = lambda s: re.sub(r"\\shortreply\{(.*?)\}", r"\1", s).replace("\\#", "#").strip()
                rows.append((int(m[1]), clean(m[2]), clean(m[3]), m[4].strip()))
        games.append((label, method, pgn, rows))
    return games


def reply_marks(tex):
    """Return {label: [marked?]} for the Black replies of each Appendix B table."""
    marks = {}
    for label in PAPER_GAMES:
        start = tex.index("\\label{%s}" % label)
        end = min([tex.index(f"\\label{{{other}}}") for other in PAPER_GAMES
                   if tex.index(f"\\label{{{other}}}") > start] + [len(tex)])
        part = tex[start:end]
        body = part[part.index("\\midrule"):part.index("\\bottomrule")]
        marks[label] = []
        for line in body.splitlines():
            m = re.match(r"\s*(\d+) & (.*?) & (.*?) & (.*?) \\\\\s*$", line)
            if m and m[3].strip():
                marks[label].append(m[3].strip().startswith("\\shortreply{"))
    return marks


def fastest(node, kids, memo):
    """White moves to mate from a graph node when White mates as fast as the
    method permits and Black always chooses the reply that delays mate longest."""
    if node not in memo:
        values = defaultdict(int)
        for white, black, child, _, _ in kids[node]:
            values[white] = max(values[white], 1 if black == "-" else 1 + fastest(child, kids, memo))
        memo[node] = min(values.values())
    return memo[node]


def check_reply_marks(pgn, marks, roots, kids, memo):
    """Compare the marks with the graph; return (problem or None, marked, unmarked)."""
    game = chess.pgn.read_game(io.StringIO(pgn))
    node = roots[" ".join(game.headers["FEN"].split()[:4])]
    moves = [n.move.uci() for n in game.mainline()]
    expected = []
    for i in range(0, len(moves) - 1, 2):
        replies = {}
        for white, black, child, _, _ in kids[node]:
            if white == moves[i] and black != "-":
                replies[black] = fastest(child, kids, memo)
        played = replies[moves[i + 1]]
        expected.append(max(replies.values()) > played)
        node = [e[2] for e in kids[node] if e[0] == moves[i] and e[1] == moves[i + 1]][0]
    if len(expected) != len(marks):
        return f"the table has {len(marks)} Black replies, the PGN {len(expected)}", 0, 0
    wrong = [str(k + 1) for k, (want, got) in enumerate(zip(expected, marks)) if want != got]
    if wrong:
        return "shading marks differ from the graph at Black's reply to move " + ", ".join(wrong), 0, 0
    return None, sum(expected), len(expected) - sum(expected)


def lines_of(game):
    """Every line of a PGN from the start to a leaf, main line first."""
    out, stack = [], [(game, [])]
    while stack:
        node, moves = stack.pop()
        if not node.variations:
            out.append((moves, node.is_mainline()))
        for child in reversed(node.variations):
            stack.append((child, moves + [child]))
    return sorted(out, key=lambda x: not x[1])


def replay_line(start_fen, nodes, roots, kids, labels=None):
    """Replay one line; labels gives the full rule label of each White move."""
    node = roots.get(" ".join(start_fen.split()[:4]))
    if node is None:
        return "start is not a legal start of the method"
    board = chess.Board(start_fen)
    moves = [n.move for n in nodes]
    for i in range(0, len(moves), 2):
        options = [e for e in kids[node] if e[0] == moves[i].uci()]
        if not options:
            return f"White move {i // 2 + 1}. {moves[i].uci()} is not permitted"
        if labels is not None:
            want = labels[i // 2] if i // 2 < len(labels) else None
            options = [e for e in options if e[4] == want]
            if not options:
                return f"White move {i // 2 + 1}. has an incorrect rule label {want}"
        board.push(moves[i])
        if i + 1 == len(moves):
            if board.is_checkmate() and options[0][1] == "-":
                return None
            return "the line does not end in the method's mate"
        nxt = [e for e in options if e[1] == moves[i + 1].uci()]
        if not nxt:
            return f"Black reply {moves[i + 1].uci()} is not a legal reply"
        board.push(moves[i + 1])
        node = nxt[0][2]
    return "the line does not end in the method's mate" if moves else "the line has no moves"


def check_paper_game(pgn, rows, roots, kids):
    game = chess.pgn.read_game(io.StringIO(pgn))
    if game is None or game.errors:
        return "the PGN block does not parse"
    main = list(game.mainline())
    board, sans = game.board(), []
    for n in main:
        sans.append(board.san(n.move))
        board.push(n.move)
    table = []
    for number, white, black, _ in rows:
        table += [white] + ([black] if black else [])
    if [r[0] for r in rows] != list(range(1, len(rows) + 1)) or table != sans:
        return "the move table does not match the PGN main line"
    for moves, is_main in lines_of(game):
        problem = replay_line(game.headers["FEN"], moves, roots, kids,
                              [r[3] for r in rows] if is_main else None)
        if problem:
            return ("main line: " if is_main else "side line: ") + problem
    return None


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--binary-dir", type=Path, default=BINARY_DIR)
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
    tex = PAPER.read_text(encoding="utf-8")
    games, marks, counted = paper_games(tex), reply_marks(tex), {}
    for label, method, pgn, rows in games:
        if method not in graphs:
            graphs[method] = load(args.binary_dir, method)
        problem = check_paper_game(pgn, rows, *graphs[method])
        if not problem:
            problem, marked, unmarked = check_reply_marks(pgn, marks[label], *graphs[method], {})
            counted[label] = {"marked_replies": marked, "unmarked_replies": unmarked}
        if problem:
            failures[f"paper.tex {label}"] = problem
    result = {"examples": len(files), "paper_games": len(games), "reply_marks": counted,
              "failures": failures,
              "passed": not failures and len(files) > 0 and len(games) == len(PAPER_GAMES)}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=1) + "\n", encoding="utf-8")
    total = len(files) + len(games)
    print(f"{total - len(failures)} of {total} example games replay through the current graphs"
          f" ({len(files)} example files, {len(games)} Appendix B games of the paper)")
    if counted:
        marked = sum(c["marked_replies"] for c in counted.values())
        replies = marked + sum(c["unmarked_replies"] for c in counted.values())
        print(f"shading marks agree with the graphs: {marked} of {replies} Black replies marked")
    for name, problem in failures.items():
        print(f"  {name}: {problem}")
    return 0 if result["passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
