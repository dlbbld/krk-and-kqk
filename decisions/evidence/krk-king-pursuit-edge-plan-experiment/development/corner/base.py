"""EXPERIMENT 'corner': shared helpers (copy of the adopted rules with hooks)."""
import sys
sys.path.insert(0, "/Users/claudecode/krk-and-kqk/tools/checks")
import chess
import krk_king_pursuit_all_starts as k
from krk_king_pursuit_all_starts import (view, square_at, forward, moves, PUSHES, file_of, rank_of,
                                      on_edge, in_corner, steps, rook_behind, on_line_behind, push_rook, KNIGHT)

def edist(sq):
    f, r = file_of(sq), rank_of(sq)
    return min(f, 7 - f, r, 7 - r)

def corner_of(push):
    right, up, kind = push
    return square_at(7, 7, push)

def corner_good(push, black):
    """push corner lies on an edge nearest to Black's king"""
    a, h = view(black, push)
    return min(7 - a, 7 - h) == edist(black)

def rook_drive_good(push, black):
    a, h = view(black, push)
    return 7 - a == edist(black)

def phase_two(king, rook, black, push, available):
    if view(black, push) == (7, 7):
        target = square_at(6, 5, push)
        if (target, rook) in available:
            return "push: corner", [(target, rook, push)]
    across, ahead = view(black, push)
    target = square_at(across, ahead - 2, push)
    if target is not None and (target, rook) in available and forward(king, target, push):
        return "push: opposition", [(target, rook, push)]
    return "push: rook", push_rook(king, rook, black, push)

def push_starts(king, rook, black, available):
    """adopted 1.2: list of (label, moves)"""
    safe = lambda a, b: available.get((a, b)) is not None
    found = []
    if in_corner(black):
        return None, []
    for way in PUSHES:
        across, ahead = view(black, way)
        target = square_at(across, ahead - 2, way)
        r_across, r_ahead = view(rook, way)
        if (target is not None and safe(target, rook) and forward(king, target, way)
                and r_across < across and r_ahead < ahead - 2):
            found.append((target, rook, way))
    if found:
        return "2 opposition", found
    if rook_behind(king, rook, black):
        for way in PUSHES:
            (k_across, k_ahead), (r_across, r_ahead), (b_across, b_ahead) = (
                view(s, way) for s in (king, rook, black))
            if (k_across == b_across and b_ahead - k_ahead == 2
                    and r_across < k_across and r_ahead < k_ahead):
                found += push_rook(king, rook, black, way)
        if found:
            return "2 already in opposition", found
    return None, []
