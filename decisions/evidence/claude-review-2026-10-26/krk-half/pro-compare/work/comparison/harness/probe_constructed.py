#!/usr/bin/env python3
"""probe_constructed.py - constructed-state comparison (OUTSIDE the reachable domain).

For every legal White-to-move KRK position, pair a constructed independent memory with the
author's ordinary-play entry point `krk_daniel --half half-moves <axis>` (allowed_moves with a
held axis, no Z sequence). These pairings are NOT reachable states in general; they only
locate code differences that the reachable-domain comparison cannot exercise. Nothing here
bears on the equivalence verdict, which rests on compare_paired.py.

Classes (independent memory  <->  author half-moves argument):
  one_B1     phase=one continue_at=B1              <-> none
  one_P2     phase=one proceed_to=phase two        <-> none
  two_rank   phase=two play=rank continue_at=FR1   <-> rank
  two_file   phase=two play=file continue_at=FF1   <-> file
Compared item per position: the set of (move, next axis 0/1/2).

Usage: PYTHONPATH=/mechanics PYTHONDONTWRITEBYTECODE=1 python3 comparison/harness/probe_constructed.py \
          --author-bin author-build/release/krk_daniel --out comparison/results/constructed
"""
import argparse
import collections
import json
import os
import subprocess
import sys

import chess

WORK = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, WORK)
import krk_method as km  # noqa: E402  frozen selector, unchanged

AX = {None: 0, "rank": 1, "file": 2}
CLASSES = [
    ("one_B1", km.Memory(phase="one", next_rule="B1"), "none"),
    ("one_P2", km.Memory(phase="one", proceed_to="two"), "none"),
    ("two_rank", km.Memory(phase="two", direction="rank", next_rule="FR1"), "rank"),
    ("two_file", km.Memory(phase="two", direction="file", next_rule="FF1"), "file"),
]


def cages(board):
    wk, r, bk = board.king(chess.WHITE), next(iter(board.pieces(chess.ROOK, chess.WHITE))), board.king(chess.BLACK)
    out = []
    for name, f in (("rank", chess.square_rank), ("file", chess.square_file)):
        if (f(bk) - f(r)) * (f(wk) - f(r)) < 0:
            out.append(name)
    return "+".join(out) or "none"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--author-bin", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    fens = []
    for wk in range(64):
        for wr in range(64):
            for bk in range(64):
                if len({wk, wr, bk}) < 3:
                    continue
                b = chess.Board.empty()
                b.set_piece_at(wk, chess.Piece(chess.KING, chess.WHITE))
                b.set_piece_at(wr, chess.Piece(chess.ROOK, chess.WHITE))
                b.set_piece_at(bk, chess.Piece(chess.KING, chess.BLACK))
                b.turn = chess.WHITE
                if b.is_valid():
                    fens.append(b.fen())
    print("positions", len(fens), flush=True)
    report = {"positions": len(fens), "classes": {}}
    for name, mem, axis in CLASSES:
        out = subprocess.run([a.author_bin, "--half", "half-moves", axis], input="\n".join(fens) + "\n",
                             capture_output=True, text=True, check=True).stdout.splitlines()
        assert len(out) == len(fens)
        cat = collections.Counter()
        examples = collections.defaultdict(list)
        with open(os.path.join(a.out, name + "-differences.jsonl"), "w") as fh:
            for fen, line in zip(fens, out):
                f2, moves = line.split(" | ", 1) if " | " in line else (line.rstrip(" |"), "")
                assert f2.strip() == fen
                amoves = sorted(tuple(x.split(":")) for x in moves.split() if x)
                amoves = [(m, int(x)) for m, x in amoves]
                board = chess.Board(fen)
                gap = None
                try:
                    cs = km.candidates(board, mem)
                except km.InstructionGap as g:
                    cs, gap = [], g.rule
                mmoves = sorted((c.move.uci(), AX[c.memory_after.direction]) for c in cs)
                rules = sorted({c.rule for c in cs})
                if mmoves == amoves:
                    if mmoves:
                        cat["same"] += 1
                        continue
                    # both sides supply no move: independent labelled gap vs author empty list
                    k2 = "both empty | cages=%s | independent=%s | author=empty" % (cages(board), ("GAP " + gap) if gap else "empty")
                    cat[k2] += 1
                    if len(examples[k2]) < 3:
                        examples[k2].append({"fen": fen, "mem_independent": str(mem), "author_axis_arg": axis,
                                             "independent_gap": gap, "cages": cages(board)})
                    continue
                key = "%s | cages=%s | independent=%s | author=%s" % (
                    "moves differ" if [m for m, _ in mmoves] != [m for m, _ in amoves] else "axis differs",
                    cages(board), ("GAP " + gap) if gap else ",".join(rules) or "empty",
                    "empty" if not amoves else "moves")
                cat[key] += 1
                rec = {"fen": fen, "mem_independent": str(mem), "author_axis_arg": axis,
                       "independent": mmoves, "independent_rules": rules, "independent_gap": gap,
                       "author": amoves, "cages": cages(board)}
                if len(examples[key]) < 3:
                    examples[key].append(rec)
                fh.write(json.dumps(rec) + "\n")
        report["classes"][name] = {"independent_memory": str(mem), "author_half_moves": axis,
                                   "categories": dict(cat), "examples": dict(examples)}
        print(name, dict(cat), flush=True)
    json.dump(report, open(os.path.join(a.out, "constructed_report.json"), "w"), indent=1)


if __name__ == "__main__":
    main()
