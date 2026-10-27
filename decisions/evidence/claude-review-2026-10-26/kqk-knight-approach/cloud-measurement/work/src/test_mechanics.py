"""Small mechanics self-test (no chess library available in this sandbox).
Run: python3 src/test_mechanics.py
"""
import kqk_mechanics as M


def check(fen, expect_status=None, expect_moves=None, check=None):
    p = M.from_fen(fen)
    assert p.fen().split()[0] == fen.split()[0], (p.fen(), fen)
    if expect_status:
        assert M.black_status(p) == expect_status, (fen, M.black_status(p))
    if expect_moves is not None:
        got = sorted(M.name(s) for s in M.black_king_destinations(p))
        assert got == sorted(expect_moves), (fen, got)
    if check is not None:
        assert M.black_in_check(p) == check, fen


check("8/8/8/8/8/K7/1Q6/k7 b - - 0 1", "mate", [], True)               # Qb2# with Ka3
check("k7/2Q5/1K6/8/8/8/8/8 b - - 0 1", "stalemate", [], False)         # classic stalemate
check("k7/8/8/8/K7/8/8/Q7 b - - 0 1", "play", ["a7", "b7", "b8"], False)  # a-file blocked by Ka4
check("8/8/8/8/8/8/1Q6/k6K b - - 0 1", "play", ["b2"], True)            # unprotected queen capturable
check("8/8/8/8/8/2K5/1Q6/k7 b - - 0 1", "mate", [], True)               # Qb2# with Kc3
check("8/8/8/8/8/1K6/8/k2Q4 b - - 0 1", "mate", [], True)               # back-rank mate
check("8/8/8/8/8/1K6/3Q4/k7 b - - 0 1", "play", ["b1"], False)          # final-cage shuffle
# White moves: queen cannot pass through kings
p = M.from_fen("8/8/8/8/8/8/8/Q1K4k w - - 0 1")
assert "d1" not in [M.name(s) for s in M.queen_destinations(p)]
assert M.is_legal_white_to_move(M.from_fen("8/8/8/8/8/8/8/Q1K4k w - - 0 1"))
assert not M.is_legal_white_to_move(M.from_fen("8/8/8/8/8/8/8/Q5Kk w - - 0 1"))
print("mechanics self-test passed")
