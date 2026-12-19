import io, pickle, sys
sys.path.insert(0, ".")
import chess, chess.pgn
import verify as v, krk_king_pursuit_all_starts as k
PGN = '''[FEN "8/8/8/8/8/2k5/3R4/K7 w - - 0 1"]
[SetUp "1"]
[Result "1-0"]

1. Rf2 Kb3 2. Kb1 Kc3 3. Rf8 Kd4 4. Kc2 Ke5 5. Rb8 Kd5 6. Rb1 Kd4 7. Kd2 Kc4 8. Rb2 Kc5 9. Kc3 Kd5 10. Kd3 Kc5 11. Rb1 Kc6 12. Kc4 Kd6 13. Kd4 Kc6 14. Rb2 Kc7 15. Kc5 Kd7 16. Kd5 Kc7 17. Rb1 Kd7 18. Rc1 Ke7 19. Ke5 Kd7 20. Rc2 Ke7 21. Rd2 Kf7 22. Kf5 Ke7 23. Rd1 Kf7 24. Re1 Kg7 25. Kg5 Kf7 26. Re2 Kg7 27. Rf2 Kh7 28. Kh5 Kg7 29. Rf1 Kh7 30. Rg1 Kh8 31. Kg6 Kg8 32. Rf1 Kh8 33. Rf8# 1-0'''
L = pickle.load(open("lengths.pkl", "rb"))
g = chess.pgn.read_game(io.StringIO(PGN)); b = g.board(); p = None
st = (b.king(1), next(iter(b.pieces(chess.ROOK, 1))), b.king(0), None)
print("start length", L[st])
for m in g.mainline_moves():
    if b.turn:
        K, R, B = b.king(1), next(iter(b.pieces(chess.ROOK, 1))), b.king(0)
        after = (m.to_square, R) if m.from_square == K else (K, m.to_square)
        lab, perm = v.rule_moves(K, R, B, p)
        ps = [q for a, r, q in perm if (a, r) == after]
        print(b.fullmove_number, b.san(m), lab, "OK" if ps else "NOT PERMITTED", "phase", "1" if ps and ps[0] is None else ("edge" if ps and ps[0][0]=="edge" else "2"))
        if not ps: sys.exit(1)
        p = ps[0]
    b.push(m)
print("mate", b.is_checkmate(), "moves", b.fullmove_number)
