import sys, io, json, pickle
sys.path.insert(0, "/private/tmp/claude-506/s/995144866266/scratchpad/edge")
sys.path.insert(0, "/private/tmp/claude-506/s/995144866266/scratchpad/edge/verify-daniel/mine")
import chess, chess.pgn
import harness as H
import mine

for arg in sys.argv[1:]:
    key, val = arg.split("=")
    mine.OPT[key] = {"True": True, "False": False}.get(val, val)
name = ",".join(sys.argv[1:]) or "default"

PGN = """[Event "longest game, variant daniel (EXPERIMENT)"]
[FEN "8/8/8/8/8/8/2k5/K2R4 w - - 0 1"]
[SetUp "1"]
[Result "1-0"]

1. Rf1 Kb3 2. Kb1 Kc3 3. Rf8 Kd4 4. Kc2 Ke5 5. Rb8 Kd5 6. Rb1 Kd4 7. Kd2 Kc4 8. Rb2 Kc5 9. Kc3 Kd5 10. Kd3 Kc5 11. Rb1 Kc6 12. Kc4 Kd6 13. Kd4 Kc6 14. Rb2 Kc7 15. Kc5 Kd7 16. Kd5 Kc7 17. Rb1 Kd7 18. Rc1 Ke7 19. Ke5 Kd7 20. Rc2 Ke7 21. Rd2 Kf7 22. Kf5 Ke7 23. Rd1 Kf7 24. Re1 Kg7 25. Kg5 Kf7 26. Re2 Kg7 27. Rf2 Kh7 28. Kh5 Kg7 29. Rf1 Kh7 30. Rg1 Kh8 31. Kg6 Kg8 32. Rf1 Kh8 33. Rf8# 1-0
"""

R = H.solve(mine.rule_moves)
H.report(name, R)
L = [R["length"][s] for s in R["starts"] if s in R["length"]]
print("mean exact", repr(sum(L) / len(L)))
unsolved = [s for s in R["starts"] if s not in R["length"]]
for s in unsolved[:5]:
    print("  unsolved start", H.fen(s))

# replay designer's longest game
game = chess.pgn.read_game(io.StringIO(PGN))
board = game.board()
phases = {None}
ok = True
for move in game.mainline_moves():
    if board.turn == chess.WHITE:
        rook = next(iter(board.pieces(chess.ROOK, chess.WHITE)))
        king, black = board.king(chess.WHITE), board.king(chess.BLACK)
        after = (move.to_square, rook) if move.from_square == king else (king, move.to_square)
        new, labs = set(), set()
        for ph in phases:
            lab, perm = mine.rule_moves(king, rook, black, ph)
            for kk, r, p in perm:
                if (kk, r) == after:
                    new.add(p); labs.add(lab)
        if not new:
            print("  NOT permitted:", board.fullmove_number, board.san(move), board.fen(), "phases", phases)
            ok = False
            break
        print(f"  {board.fullmove_number}. {board.san(move)}: {sorted(labs)}")
        phases = new
    board.push(move)
start = (chess.A1, chess.D1, chess.C2, None)
print("replay ok" if ok and board.is_checkmate() else "replay FAILED", "; my length for its start:", R["length"].get(start))
best = max(L)
print("longest starts (first 5):", [H.fen(s) for s in R["starts"] if R["length"].get(s) == best][:5])
pickle.dump({s: R["length"][s] for s in R["starts"] if s in R["length"]},
            open(f"/private/tmp/claude-506/s/995144866266/scratchpad/edge/verify-daniel/mine/len_{name}.pkl", "wb"))
