"""Find start indices (harness order: k*4096 + r*64 + b ascending over legal
positions) whose root candidates are C4 moves including a check. Uses the
frozen selector read-only; prints the first N indices."""
import importlib.util
import sys

import chess

spec = importlib.util.spec_from_file_location('krk_method', '/work/src/krk_method.py')
km = importlib.util.module_from_spec(spec)
spec.loader.exec_module(km)
N = int(sys.argv[1])
idx, found = 0, []
for k in range(64):
    for r in range(64):
        for b in range(64):
            if len({k, r, b}) < 3:
                continue
            bd = chess.Board(None)
            bd.set_piece_at(k, chess.Piece(chess.KING, chess.WHITE))
            bd.set_piece_at(r, chess.Piece(chess.ROOK, chess.WHITE))
            bd.set_piece_at(b, chess.Piece(chess.KING, chess.BLACK))
            if not bd.is_valid():
                continue
            if km.kdist(k, r) > 1 and len(found) < N:
                cs = km.candidates(bd, km.State())
                if cs[0].rule == 'C4' and any(bd.gives_check(c.move) for c in cs):
                    found.append((idx, bd.fen()))
            idx += 1
        if len(found) >= N:
            break
    if len(found) >= N:
        break
print(','.join(str(i) for i, _ in found))
for i, f in found:
    print(i, f, file=sys.stderr)
