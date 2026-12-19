"""EXPERIMENT 'strip' (not the adopted method): the KRK King-Pursuit method plus an edge plan.

Isolated experiment. The adopted rules (phase one 1.1-1.6, phase two 2.1-2.5) are used unchanged
from tools/checks/krk_king_pursuit_all_starts.py; this module adds rule 1.E and phase E.

Edge picture: one of k.PUSHES, read with view(square, picture) = (across, ahead). In the edge picture
the strip edge is file h (across 7), "up" is ahead, and the corner h8 is (7, 7). It is the same
picture as a file push with push corner h8, so phase E hands over to phase two in that picture.
Phase E state: push = ("E",) + picture.

Strip notions, in the edge picture, with the rook on file c (the cut file):
  strip          the files right of the cut file (c+1 .. 7); width 7 - c.
  guards         our king guards the strip if every strip file is his file or next to it
                 (width 1: file h, or file g with the rook above him; width 2: g or h; width 3: g).
  walking file   file h when the strip is 1 or 2 files wide, file g when it is 3 wide.
"""
import sys
sys.path.insert(0, "/Users/claudecode/krk-and-kqk/tools/checks")
import chess
import krk_king_pursuit_all_starts as k
import os
TURN = int(os.environ.get('TURN', 2))
OPP = int(os.environ.get('OPP', 1))
from krk_king_pursuit_all_starts import view, square_at, moves, PUSHES


def V(p, *squares):
    return [view(s, p) for s in squares]


def guards(ka, c):
    """Every strip file (c+1..7) is our king's file or next to it."""
    return ka - 1 <= c + 1 and ka + 1 >= 7


def can_slip(ka, kh, ba, bh, c):
    """Black's king can reach, in one move, a strip square one rank above our king that he does not cover."""
    return any(bh - kh == 2 and abs(ba - a) <= 1 for a in range(c + 1, 8) if abs(a - ka) >= 2)


def edge_distance(square):
    f, r = chess.square_file(square), chess.square_rank(square)
    return min(f, 7 - f, r, 7 - r)


def entry(king, rook, black):
    """Rule 1.E. Returns (rook moves that begin phase E, pictures in which phase E has already begun)."""
    available = moves(king, rook, black)
    d = edge_distance(black)
    if d > 2:
        return [], []
    out, begun = [], []
    for p in PUSHES:
        (ka, kh), (ra, rh), (ba, bh) = V(p, king, rook, black)
        if 7 - ba != d:                       # Black's nearest edge is file h of the picture
            continue
        c = ba - 1                            # cut file: directly left of Black's king
        if ka <= c or bh - kh < 2:            # our king in the strip, at least two ranks below Black
            continue
        if not guards(ka, c) and can_slip(ka, kh, ba, bh, c):
            continue
        if ra == c:
            if guards(ka, c) or abs(rh - bh) >= 3 or chess.square_distance(rook, king) <= 1:
                begun.append(p)
            continue
        for h in range(8):
            t = square_at(c, h, p)
            if t == rook or available.get((king, t)) is None:
                continue
            if not guards(ka, c) and abs(h - bh) < 3:
                continue
            out.append((king, t, ("E",) + p))
    return out, begun


def phase_e(king, rook, black, p):
    available = moves(king, rook, black)
    ok = lambda kk, r: available.get((kk, r)) is not None
    tag = ("E",) + p
    mates = [(kk, r, tag) for (kk, r), replies in available.items() if replies == []]
    if mates:
        return "E1 mate", mates
    (ka, kh), (ra, rh), (ba, bh) = V(p, king, rook, black)
    c = ra
    walking = 6 if c == 4 else 7
    attacked = lambda s: chess.square_distance(s, black) <= 1 and chess.square_distance(s, king) > 1

    # E2 Start the push (only when the strip is file h alone).
    if c == 6:
        if (ba, bh) == (7, 7):
            t = square_at(6, 5, p)
            if ok(t, rook):
                return "E2 corner", [(t, rook, p)]
        if ka == ba and bh - kh == 2 and ra < ka and rh < kh:
            rule, permitted = k.rule_moves(king, rook, black, p)
            return "E2 push begun: " + rule, permitted
        t = square_at(ba, bh - 2, p)
        if (t is not None and t != king and ok(t, rook) and k.forward(king, t, p)
                and ra < ba and rh < bh - 2):
            return "E2 start the push", [(t, rook, p)]

    # E3 Rook closer.
    if ba > c + 1 and (ka > c + 1 or (ka == c + 1 and rh > kh and guards(ka, c + 1))):
        s = square_at(c + 1, rh, p)
        if ok(king, s):
            return "E3 rook closer", [(king, s, tag)]

    # E4 Guard the strip.
    if not guards(ka, c):
        got = []
        for a in range(c + 1, 8):
            if guards(a, c):
                for h in (kh, kh + 1):
                    s = square_at(a, h, p)
                    if s is not None and s != king and ok(s, rook) and h <= bh - 2:
                        got.append((s, rook, tag))
        if got:
            return "E4 guard the strip", got

    # E5 Rook away.
    if attacked(rook):
        got = [(king, square_at(c, h, p), tag) for h in range(kh + 1)
               if square_at(c, h, p) != rook and ok(king, square_at(c, h, p))]
        if got:
            return "E5 rook away", got
        far = [(abs(h - bh), h) for h in range(8)
               if square_at(c, h, p) != rook and ok(king, square_at(c, h, p))]
        if far:
            most = max(far)[0]
            return "E5 rook away (far)", [(king, square_at(c, h, p), tag) for d, h in far if d == most]

    # E6 King to the walking file.
    if ka != walking:
        got = []
        for h in (kh, kh + 1):
            s = square_at(walking, h, p)
            if s is not None and ok(s, rook) and h <= bh - 2:
                got.append((s, rook, tag))
        if got:
            return "E6 king to the walking file", got

    # E7 Walk.
    if bh - kh >= 3 and ka == walking:
        s = square_at(ka, kh + 1, p)
        if s is not None and ok(s, rook):
            return "E7 walk", [(s, rook, tag)]

    # E8 Rook down.
    if rh > kh:
        got = [(king, square_at(c, h, p), tag) for h in range(kh + 1) if ok(king, square_at(c, h, p))]
        if got:
            return "E8 rook down", got

    # E9 Wait.
    got = [(king, square_at(c, h, p), tag) for h in (rh - 1, rh + 1)
           if 0 <= h <= kh and ok(king, square_at(c, h, p))]
    if got:
        return "E9 wait", got
    far = [(abs(h - bh), h) for h in range(8) if h != rh and ok(king, square_at(c, h, p))]
    if far:
        most = max(far)[0]
        return "E9 wait (far)", [(king, square_at(c, h, p), tag) for d, h in far if d == most]
    return "E none", []


def rule_moves(king, rook, black, push=None):
    if push is not None and push[0] == "E":
        return phase_e(king, rook, black, push[1:])
    if push is not None:
        if TURN:
            (ka, kh), (ra, rh), (ba, bh) = V(push, king, rook, black)
            if ba <= TURN and ka == ba and rh < kh and ra < ba and (bh - kh == 2 or not OPP or (OPP == 2 and bh - kh == 3)):
                available = moves(king, rook, black)
                if not any(r == [] for r in available.values()):
                    t = square_at(ba + 1, rh, push)
                    if available.get((king, t)) is not None:
                        right, up, kind = push
                        new = (-right, up, kind) if kind == "file" else (right, -up, kind)
                        return "2.0 turn the push", [(king, t, new)]
        return k.rule_moves(king, rook, black, push)
    available = moves(king, rook, black)
    mates = [(a, b, None) for (a, b), replies in available.items() if replies == []]
    if mates:
        return "1.1 mate", mates
    out, begun = entry(king, rook, black)
    rules = []
    for p in begun:
        rule, permitted = phase_e(king, rook, black, p)
        rules.append("begun/" + rule.split(":")[0])
        out += permitted
    if out:
        return "1.E " + " | ".join(sorted(set(rules))), out
    rule, permitted = k.rule_moves(king, rook, black, None)
    return "adopted 1." + rule, permitted
