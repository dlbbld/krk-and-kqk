import chess
b = chess.Board("1k1K4/8/8/8/2Q5/8/8/8 w - - 0 1")
assert b.is_valid()
b.push_san("Qc6")
assert chess.Move.from_uci("b8a8") not in b.legal_moves
assert b.is_attacked_by(chess.WHITE, chess.A8)
print("After Qc6, the legal Black replies are", ", ".join(b.san(m) for m in b.legal_moves))
print("a8 is attacked by the queen on c6. The tentative ...Ka8 transition is illegal.")
