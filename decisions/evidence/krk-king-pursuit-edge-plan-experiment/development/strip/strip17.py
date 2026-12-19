"""v15 = v14 + preference among phase-one rook moves (1.3c, 1.3d, 1.5, 1.6): push corner nearest Black."""
import os
from strip16 import *
import strip16
PREF = os.environ.get("PREF", "56")
from krk_king_pursuit_all_starts import file_of, rank_of

def corner_dist(r, black):
    fs = [7] if file_of(black) > file_of(r) else [0] if file_of(black) < file_of(r) else [0, 7]
    rs = [7] if rank_of(black) > rank_of(r) else [0] if rank_of(black) < rank_of(r) else [0, 7]
    return min(abs(f - file_of(black)) + abs(q - rank_of(black)) for f in fs for q in rs)

def rule_moves(king, rook, black, push=None):
    lab, mv = strip16.rule_moves(king, rook, black, push)
    if push is None and lab.startswith("adopted") and len(mv) > 1:
        key = lab.split()[1]
        if key in PREF and all(kk == king for kk, r, p in mv):
            best = min(corner_dist(r, black) for kk, r, p in mv)
            mv = [m for m in mv if corner_dist(m[1], black) == best]
    return lab, mv
