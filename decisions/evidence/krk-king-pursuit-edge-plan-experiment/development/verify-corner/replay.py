import sys, io
sys.path.insert(0, "/private/tmp/claude-506/s/995144866266/scratchpad/edge")
sys.path.insert(0, "/private/tmp/claude-506/s/995144866266/scratchpad/edge/verify-corner")
import chess, chess.pgn
import harness as H
import corner_verify as C

for kv in sys.argv[1:]:
    key, val = kv.split("="); C.OPT[key] = val == "1"

PGN = """[FEN "8/8/8/8/3k4/8/1R6/K7 w - - 0 1"]
[SetUp "1"]

1. Ka2 Kc3 2. Rf2 Kd4 3. Kb2 Ke3 4. Rf1 Ke4 5. Ra1 Kd4 6. Kb3 Kd5 7. Kb4 Kd4 8. Ra3 Kd5 9. Kb5 Kd4 10. Rb3 Ke4 11. Kc4 Ke5 12. Kc5 Ke4 13. Ra3 Kf4 14. Kd4 Kf5 15. Kd5 Kf4 16. Rb3 Kg4 17. Ke4 Kg5 18. Ke5 Kg4 19. Ra3 Kg5 20. Ra4 Kg6 21. Ke6 Kg5 22. Rb4 Kg6 23. Rb5 Kg7 24. Ke7 Kg6 25. Ra5 Kg7 26. Ra6 Kg8 27. Ke8 Kg7 28. Rb6 Kg8 29. Rb7 Kh8 30. Kf7 Kh7 31. Rb6 Kh8 32. Rh6# 1-0
"""
game = chess.pgn.read_game(io.StringIO(PGN))
board = game.board()
def st(b, p):
    return (b.king(chess.WHITE), next(iter(b.pieces(chess.ROOK, chess.WHITE))), b.king(chess.BLACK), p)
start = st(board, None)
R = H.solve(C.rule_moves, [start])
print("my length for this start:", R["length"].get(start))
phases = {None}
ok = True
for move in game.mainline_moves():
    if board.turn == chess.WHITE:
        newp, labs = set(), set()
        for p in phases:
            kk, r, b, _ = st(board, p)
            after = (move.to_square, r) if move.from_square == kk else (kk, move.to_square)
            lab, mv = C.rule_moves(kk, r, b, p)
            for a1, a2, q in mv:
                if (a1, a2) == after:
                    newp.add(q); labs.add(lab)
        print(board.fullmove_number, board.san(move), "permitted" if newp else "NOT PERMITTED", sorted(labs), sorted(map(str, newp)))
        if not newp:
            ok = False
            print("   my moves:", [ (lab, [(chess.square_name(a), chess.square_name(b_)) for a, b_, _ in mv]) for p in phases for lab, mv in [C.rule_moves(*st(board, p)[:3], p)]])
            break
        phases = newp
    board.push(move)
print("all White moves permitted" if ok else "replay failed", "; mate" if board.is_checkmate() else "")
