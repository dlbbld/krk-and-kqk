"""EXPERIMENT corner v2: v1 plus: 'rook behind' in 1.4/1.5/1.6 also needs the push corner (Black's side of the rook) on Black's nearest edge."""
from base import *
def corner_sq(rook, black):
    f = 7 if file_of(black) > file_of(rook) else 0
    r = 7 if rank_of(black) > rank_of(rook) else 0
    return chess.square(f, r)
def sq_good(corner, black):
    f, r = file_of(corner), rank_of(corner)
    d = edist(black)
    return abs(file_of(black) - f) == d or abs(rank_of(black) - r) == d
def good_behind(king, rook, black):
    return rook_behind(king, rook, black) and sq_good(corner_sq(rook, black), black)
def good_line_behind(king, sq, black):
    if not on_line_behind(king, sq, black): return False
    # the corner on Black's side of that line must be good: test with a square of the line next to the king diagonal
    return sq_good(corner_sq(sq, black), black) if (file_of(sq) != file_of(black) and rank_of(sq) != rank_of(black)) else False

def rule_moves(king, rook, black, push=None):
    available = moves(king, rook, black)
    mates = [(a, b, push) for (a, b), r in available.items() if r == []]
    if mates: return "mate", mates
    if push: return phase_two(king, rook, black, push, available)
    lab, found = push_starts(king, rook, black, available)
    good = [m for m in found if corner_good(m[2], black)]
    if good: return lab, good
    safe = lambda a, b: available.get((a, b)) is not None
    king_moves = [x for x, r in available if r == rook and x != king and safe(x, r)]
    rook_moves = [r for x, r in available if x == king and r != rook and safe(x, r)]
    if on_edge(king):
        off = [x for x in king_moves if not on_edge(x)]
        if off: return "3 king off the edge", [(x, rook, None) for x in off]
        if in_corner(king) and king_moves: return "3 out of the corner", [(x, rook, None) for x in king_moves]
        beside = set()
        for way in PUSHES:
            k_across, k_ahead = view(king, way)
            if k_ahead != 0: continue
            b_across, b_ahead = view(black, way)
            side = b_across - k_across
            files = {b_across - 1, b_across + 1} if side == 0 else {b_across - (1 if side > 0 else -1)}
            beside |= {r for r in rook_moves if view(r, way)[0] in files and view(r, way)[1] - b_ahead >= 3}
        if beside: return "3 rook beside Black", [(king, r, None) for r in sorted(beside)]
        far = max((steps(r, black) for r in rook_moves), default=0)
        return "3 rook far away", [(king, r, None) for r in rook_moves if steps(r, black) == far]
    if good_behind(king, rook, black):
        targets = [s for s in chess.SQUARES if (abs(file_of(s) - file_of(black)), abs(rank_of(s) - rank_of(black))) in KNIGHT]
        walk = [(min(steps(x, t) for t in targets), x) for x in king_moves if good_behind(x, rook, black)]
        if walk:
            nearest = min(walk)[0]
            return "4 walk", [(x, rook, None) for d, x in walk if d == nearest]
    placed = [r for r in rook_moves if chess.square_distance(r, king) == 1 and good_behind(king, r, black)]
    if placed: return "5 rook behind", [(king, r, None) for r in placed]
    lb = [(king, r, None) for r in rook_moves if good_line_behind(king, r, black)]
    if lb: return "6 line behind", lb
    return "none", []
