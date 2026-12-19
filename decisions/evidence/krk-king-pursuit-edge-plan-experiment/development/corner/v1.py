"""EXPERIMENT corner v1: adopted phase one, but 1.2 starts only pushes whose corner is on an edge nearest Black."""
from base import *
GOOD = corner_good
def rule_moves(king, rook, black, push=None):
    available = moves(king, rook, black)
    mates = [(a, b, push) for (a, b), r in available.items() if r == []]
    if mates: return "mate", mates
    if push: return phase_two(king, rook, black, push, available)
    lab, found = push_starts(king, rook, black, available)
    if found:
        good = [m for m in found if GOOD(m[2], black)]
        if good: return lab, good
    return k.rule_moves(king, rook, black, None) if not found else rest(king, rook, black)
def rest(king, rook, black):
    # adopted rules 1.3-1.6 (call adopted with black in corner trick is hard) -> reimplement via adopted after filtering
    lab, mv = k.rule_moves(king, rook, black, None)
    if lab.startswith("2"):
        # adopted would start a bad push; skip to its later rules
        return later(king, rook, black)
    return lab, mv
def later(king, rook, black):
    available = moves(king, rook, black)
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
    if rook_behind(king, rook, black):
        targets = [s for s in chess.SQUARES if (abs(file_of(s) - file_of(black)), abs(rank_of(s) - rank_of(black))) in KNIGHT]
        walk = [(min(steps(x, t) for t in targets), x) for x in king_moves if rook_behind(x, rook, black)]
        if walk:
            nearest = min(walk)[0]
            return "4 walk", [(x, rook, None) for d, x in walk if d == nearest]
    placed = [r for r in rook_moves if chess.square_distance(r, king) == 1 and rook_behind(king, r, black)]
    if placed: return "5 rook behind", [(king, r, None) for r in placed]
    return "6 line behind", [(king, r, None) for r in rook_moves if on_line_behind(king, r, black)]
