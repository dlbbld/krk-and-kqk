"""EXPERIMENT corner v3: adopted, but 1.2 prefers good-corner pushes and 1.5/1.6 prefer rook squares giving a good corner."""
from base import *
from v2 import good_behind, good_line_behind, corner_sq, sq_good
def rule_moves(king, rook, black, push=None):
    available = moves(king, rook, black)
    mates = [(a, b, push) for (a, b), r in available.items() if r == []]
    if mates: return "mate", mates
    if push: return phase_two(king, rook, black, push, available)
    lab, found = push_starts(king, rook, black, available)
    if found:
        good = [m for m in found if corner_good(m[2], black)]
        return lab, good or found
    lab, mv = k.rule_moves(king, rook, black, None)
    if lab == "5 rook behind":
        g = [m for m in mv if good_behind(king, m[1], black)]
        return lab, g or mv
    if lab == "6 line behind":
        g = [m for m in mv if good_line_behind(king, m[1], black)]
        return lab, g or mv
    return lab, mv
