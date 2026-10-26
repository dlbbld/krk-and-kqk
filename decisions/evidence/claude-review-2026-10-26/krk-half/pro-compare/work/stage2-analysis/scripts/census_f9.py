#!/usr/bin/env python3
"""census_f9.py - stage-two supplementary census for reading.md F9 (separate identity).

Question: at reached B1 positions (frozen reading), does any B1 candidate make a rank cage AND a
file cage at once, whatever its depth? The F9 alternatives (assign such a move to one kind only)
can change a B1 candidate set only through such a candidate. If there is none, they can only
remove non-minimal moves from a pool, which leaves the minima and the candidate set unchanged.

The script explores phase one only: every start, and every 'continue with B1' position reached
through B2/B3/B4 and any Black reply. It uses the unchanged frozen selector.

Run:  PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=/mechanics python3 stage2-analysis/scripts/census_f9.py
"""
import collections
import hashlib
import sys

import chess

sys.path.insert(0, "/work")
import krk_method as km  # noqa: E402

print("script sha256", hashlib.sha256(open(__file__, "rb").read()).hexdigest())
print("krk_method.py sha256", hashlib.sha256(open("/work/krk_method.py", "rb").read()).hexdigest())

queue = collections.deque()
seen = set()
for wk in range(64):
    for wr in range(64):
        for bk in range(64):
            if len({wk, wr, bk}) < 3:
                continue
            b = chess.Board.empty()
            b.set_piece_at(wk, chess.Piece(chess.KING, chess.WHITE))
            b.set_piece_at(wr, chess.Piece(chess.ROOK, chess.WHITE))
            b.set_piece_at(bk, chess.Piece(chess.KING, chess.BLACK))
            if b.is_valid():
                queue.append((b.fen(), km.Memory()))
print("starts:", len(queue))
cnt = collections.Counter()
examples = {}
while queue:
    fen, mem = queue.popleft()
    if (fen, mem) in seen:
        continue
    seen.add((fen, mem))
    b = chess.Board(fen)
    cands = km.candidates(b, mem)
    if not cands or cands[0].rule not in ("B1", "B2", "B3", "B4"):
        continue
    if cands[0].rule == "B1":
        cnt["reached B1 positions"] += 1
        wk, wr, bk = km.pieces(b)
        both_c = [c for c in cands if km.cage_depth(c.move.to_square, bk, wk, "rank") is not None
                  and km.cage_depth(c.move.to_square, bk, wk, "file") is not None]
        both_q = [m for m in km.rook_moves(b, wr)
                  if (not km.bk_attacks(m.to_square, bk) or km.wk_guards(m.to_square, wk))
                  and km.cage_depth(m.to_square, bk, wk, "rank") is not None
                  and km.cage_depth(m.to_square, bk, wk, "file") is not None]
        if both_c:
            cnt["B1 positions with a CANDIDATE making both kinds"] += 1
            examples.setdefault("candidate", (fen, str(mem), [c.move.uci() for c in both_c]))
        if both_q:
            cnt["B1 positions with a qualifying (safe) rook move making both kinds"] += 1
            examples.setdefault("qualifying", (fen, str(mem), [m.uci() for m in both_q]))
        continue
    for c in cands:
        b.push(c.move)
        if not (b.is_checkmate() or b.is_stalemate()):
            for r in b.legal_moves:
                if b.is_capture(r):
                    continue
                b.push(r)
                queue.append((b.fen(en_passant="legal").rsplit(" ", 2)[0] + " 0 1", c.memory_after))
                b.pop()
        b.pop()
print("phase-one positions examined:", len(seen))
for k, v in cnt.items():
    print(f"{k}: {v}")
for k, v in examples.items():
    print("example", k, v)
