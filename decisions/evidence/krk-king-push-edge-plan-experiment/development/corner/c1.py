"""EXPERIMENT corner c1: e10 edge phase + phase-one corner preferences (1.2, 1.5, 1.6)."""
from base import *
import e10
from v2 import good_behind, good_line_behind
import os
BLOCK = int(os.environ.get("BLOCK", "-1"))   # block bad-corner push starts when Black's edge distance <= BLOCK

def phase_one(king, rook, black, available):
    lab, found = push_starts(king, rook, black, available)
    if found:
        good = [m for m in found if corner_good(m[2], black)]
        if good: return lab, good
        if edist(black) > BLOCK: return lab, found
    lab, mv = k.rule_moves(king, rook, black, None)
    if lab.startswith("2"):
        from v1 import later
        lab, mv = later(king, rook, black)
    if lab == "5 rook behind":
        g = [m for m in mv if good_behind(king, m[1], black)]
        return lab, g or mv
    if lab == "6 line behind":
        g = [m for m in mv if good_line_behind(king, m[1], black)]
        return lab, g or mv
    return lab, mv

def rule_moves(king, rook, black, push=None):
    available = moves(king, rook, black)
    mates = [(a, b, push) for (a, b), r in available.items() if r == []]
    if mates: return "mate", mates
    if push and push[0] == "E":
        return e10.edge_rules(king, rook, black, push[1], available)
    if push: return phase_two(king, rook, black, push, available)
    fr = e10.edge_frames(king, rook, black)
    if fr:
        labs, out = [], []
        for p in fr:
            lab, mv = e10.edge_rules(king, rook, black, p, available)
            B = view(black, p)
            mv = [m for m in mv if m[2] == p or (e10.cuts(view(m[0], p), view(m[1], p), B) and view(m[1], p)[0] == B[0] - 1
                                                 and e10.blocks(view(m[0], p)[0], view(m[1], p)[0]))]
            if mv: labs.append(lab); out += mv
        if out: return "enter " + "|".join(sorted(set(labs))), out
    return phase_one(king, rook, black, available)
