"""EXPERIMENT v2 (not the adopted method): the edge plan as an extra rule in phase one.

Phase one, after 1.1: if Black's king is on an edge or next to it, and our king stands
lower than Black's king (picture), enter the edge phase with that frame, kept until mate:
picture file h = Black's nearest edge, push corner = the end of that edge away from our king.
Edge-phase rules (picture: file push, corner h8), the first that supplies a move:
 E1 mate; E2 corner; E3 opposition below Black, not moving back;
 E4 rook along its rank to the file directly left of Black's king;
 E5 if the rook is not left of Black's king: rook along its file to the top rank;
 E6 walk: our king, not moving back, to a square nearer the opposition square;
 E7 wait (rook below our king; else rook down along its file; on the edge, level).
Otherwise the adopted rules apply unchanged.
"""
import sys
sys.path.insert(0, "/Users/claudecode/krk-and-kqk/tools/checks")
import krk_king_pursuit_all_starts as k
import edge
from edge import view, PUSHES, edge_distance

NEAR = 1
def edge_frames(king, black):
    d = edge_distance(black); near = min(d.values())
    if near > NEAR:
        return []
    out = []
    for p in PUSHES:
        right, up, kind = p
        e = ("h" if right == 1 else "a") if kind == "file" else ("8" if up == 1 else "1")
        if d[e] == near and view(black, p)[1] > view(king, p)[1]:
            out.append(p)
    return out

def tagged(lab, mv):
    return lab, [(a, b, ("E",) + p) for a, b, p in mv]

def rule_moves(king, rook, black, push=None):
    if push is not None and push[0] == "E":
        return tagged(*edge.framed(king, rook, black, push[1:]))
    if push is not None:
        return k.rule_moves(king, rook, black, push)
    av = k.moves(king, rook, black)
    mates = [(a, b, None) for (a, b), r in av.items() if r == []]
    if mates:
        return "1.1 mate", mates
    fr = edge_frames(king, black)
    if fr:
        labs, out = [], []
        for p in fr:
            lab, mv = tagged(*edge.framed(king, rook, black, p)); labs.append(lab); out += mv
        return "enter: " + " | ".join(sorted(set(labs))), out
    return k.rule_moves(king, rook, black, None)
