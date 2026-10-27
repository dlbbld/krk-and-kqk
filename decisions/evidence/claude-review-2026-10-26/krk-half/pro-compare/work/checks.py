#!/usr/bin/env python3
"""Small local checks on hand-chosen positions (python3 checks.py).
Not an enumeration; makes no claim about all positions."""
import random
import chess
from krk_method import Memory, candidates, play, fmt_game, InstructionGap, cheb, half_cage_exists, phase_zero_entry


def show_cands(fen, mem, label):
    b = chess.Board(fen)
    print(f"\n## {label}\nFEN {fen}  memory: {mem}")
    try:
        for c in candidates(b, mem):
            b2 = b.copy(); b2.push(c.move)
            st = " -> STALEMATE" if b2.is_stalemate() else (" -> MATE" if b2.is_checkmate() else "")
            print(f"  {c.move.uci():6s} {c.rule:5s} {c.note}{st}")
    except InstructionGap as g:
        print("  ", g)


def game(fen, label, **kw):
    print(f"\n## {label}")
    print(fmt_game(*play(fen, **kw)))


if __name__ == "__main__":
    game("k1K5/1R6/8/8/8/8/8/8 w - - 0 1", "Z1, rook between kings on b7")
    game("k7/1R6/K7/8/8/8/8/8 w - - 0 1", "Z2, rook on b7 next to Black's king")
    game("8/8/8/8/8/7K/6R1/7k w - - 0 1", "Z2 mirrored to h1, rook on g2")
    show_cands("k1K5/7R/8/8/8/8/8/8 w - - 0 1", Memory(phase="one", next_rule="B1"),
               "B1 under memory 'continue with B1' in a phase-zero pattern (F2)")
    show_cands("k7/8/K7/8/8/8/8/1R6 w - - 0 1", Memory(phase="one", next_rule="B1"),
               "B1 under memory 'continue with B1' in the other phase-zero pattern (F2)")
    show_cands("8/8/8/4k3/R7/8/4K3/8 w - - 0 1", Memory(phase="one", next_rule="B1"),
               "B1 when a half cage already exists, memory 'continue with B1' (F1)")
    show_cands("R7/8/8/8/3k4/8/8/7K w - - 0 1", Memory(), "B1 per-kind minimum (F8)")
    show_cands("8/8/5k2/8/3R4/8/1K6/8 w - - 0 1", Memory(), "Direction tie at phase-two entry (F11)")
    # smoke sample: 40 random legal starts x 2 Black policies
    rng = random.Random(7)
    res = {}
    for i in range(40):
        while True:
            wk, bk, r = rng.sample(range(64), 3)
            if cheb(wk, bk) < 2:
                continue
            b = chess.Board(None)
            b.set_piece_at(wk, chess.Piece(chess.KING, chess.WHITE))
            b.set_piece_at(bk, chess.Piece(chess.KING, chess.BLACK))
            b.set_piece_at(r, chess.Piece(chess.ROOK, chess.WHITE))
            b.turn = chess.WHITE
            if b.is_valid():
                break
        for pol in ("centre", "random"):
            plies, r_, fb = play(b.fen(), black=pol, tie="random", seed=i)
            key = r_.split(" by")[0].split(" at")[0]
            res[key] = res.get(key, 0) + 1
            flags = [f for p in plies for f in p.flags]
            if flags or not r_.startswith("checkmate"):
                print("  ", b.fen(), pol, r_, flags)
            res["max White moves"] = max(res.get("max White moves", 0), len(plies))
    print("\n## smoke sample (40 random starts x 2 Black policies):", res)
