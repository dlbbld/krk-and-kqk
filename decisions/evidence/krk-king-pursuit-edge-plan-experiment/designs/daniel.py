"""EXPERIMENT (label: daniel) -- NOT the adopted method.

Daniel's edge plan (rook cut towards Black's nearest edge, then our king walks along the edge)
added to the adopted KRK King-Pursuit rules as a committed phase E between phase one and phase two.

Picture of phase E (an edge frame; `push` in the checker's sense): Black's edge is the right-hand
edge (across 7), our king's end of that edge is the bottom (ahead 0), the push corner is h8 = (7,7).
The frame is fixed by the move that enters phase E and kept until phase two begins.

Phase one: 1.1 mate; 1.2E cut towards the edge (enters phase E); 1.2 start the push; 1.3-1.6 adopted.
Phase E:   E.1 mate; E.2 start the push (as 1.2; -> phase two); E.3 corner; E.4 rook out of reach;
           E.5 rook closer; E.6 king walk; E.7 wait.
Phase two: adopted 2.1-2.5 unchanged.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[4] / "tools" / "checks"))
import krk_king_pursuit_all_starts as k
from krk_king_pursuit_all_starts import view, square_at, moves, PUSHES


def files_ranks(a, b):
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


def king_dist(a, b):
    return max(abs(a[0] - b[0]), abs(a[1] - b[1]))


def clear(p, frm, to, king, black):
    (x0, y0), (x1, y1) = frm, to
    dx = (x1 > x0) - (x1 < x0); dy = (y1 > y0) - (y1 < y0)
    x, y = x0 + dx, y0 + dy
    occ = {view(king, p), view(black, p)}
    while (x, y) != (x1, y1):
        if (x, y) in occ:
            return False
        x += dx; y += dy
    return True


def guards_strip(K, ra):
    """Our king stands in the strip right of the rook's line ra and is on or next to every file of
    the strip (files ra+1..h), or he stands on the bottom rank of the strip."""
    ka, kh = K
    return ka > ra and (kh == 0 or (ka - 1 <= ra + 1 and ka + 1 >= 7))


def cut_line_ok(K, R, B):
    """R is on a file left of Black's king, at most three files from the edge (file e or right),
    and our king is right of that file -- or, for the g-file, on g1 with the rook above him."""
    (ka, kh), (ra, rh), (ba, bh) = K, R, B
    if not (4 <= ra < ba):
        return False
    if ka == ra:
        return ra == 6 and kh == 0 and rh > kh
    return ka > ra


def cut_moves(king, rook, black, p, av, gap):
    K, B = view(king, p), view(black, p)
    out = []
    for (kk, r), rep in av.items():
        if kk == king and r != rook and rep is not None:
            R = view(r, p)
            if R[0] == B[0] - 1 and cut_line_ok(K, R, B) and (
                    abs(R[1] - B[1]) >= gap or king_dist(K, R) == 1):
                out.append((king, r))
    return out


def along_line(king, black, p, R, av):
    """The rook along its file as far as it goes downwards; if that gives no permitted move,
    as far as it goes upwards."""
    occ = {view(king, p), view(black, p)}
    for step in (-1, 1):
        h, last = R[1] + step, None
        while 0 <= h <= 7 and (R[0], h) not in occ:
            last = h; h += step
        if last is not None:
            s = square_at(R[0], last, p)
            if av.get((king, s)) is not None:
                return [s]
    return []


def rule_1_2e(king, rook, black, av):
    """1.2E: cut towards the edge; the move enters phase E with that picture."""
    near = min(7 - view(black, p)[0] for p in PUSHES)
    found = []
    if near > 2:
        return found
    for p in PUSHES:
        (ka, kh), (ba, bh) = view(king, p), view(black, p)
        if 7 - ba != near or not kh < bh:
            continue
        if not (ka >= ba or (ba == 7 and ka == 6 and kh == 0)):
            continue
        guarding = ka >= ba and ka - 1 <= ba and ka + 1 >= 7
        if not (guarding or (kh == 0 and bh >= 3) or (ka == ba and bh - kh >= 2)):
            continue
        found += [(a, b, ("E", p)) for a, b in cut_moves(king, rook, black, p, av, 3)]
    return found


def phase_e(king, rook, black, p, av):
    ok = lambda kk, r: av.get((kk, r)) is not None
    st = ("E", p)
    K, R, B = (ka, kh), (ra, rh), (ba, bh) = [view(s, p) for s in (king, rook, black)]
    if B == (7, 7):                                               # E.3 corner
        t = square_at(6, 5, p)
        if ok(t, rook):
            return "E.3 corner", [(t, rook, st)]
    if king_dist(R, B) == 1 and king_dist(K, R) > 1:              # E.4 rook out of reach
        got = along_line(king, black, p, R, av)
        if got:
            return "E.4 rook out of reach", [(king, got[0], st)]
    if ra != ba - 1:                                              # E.5 rook closer
        got = cut_moves(king, rook, black, p, av, 2)
        if got:
            return "E.5 rook closer", [(a, b, st) for a, b in got]
    if bh >= 2:                                                   # E.6 king walk
        T = (min(7, ra + 2), bh - 2)
        here = files_ranks(K, T)
        walk = []
        for (kk, r), rep in av.items():
            if r == rook and kk != king and rep is not None:
                K2 = view(kk, p)
                if kh <= K2[1] < bh and guards_strip(K2, ra):
                    d = files_ranks(K2, T)
                    if d < here:
                        walk.append((d, kk))
        if walk:
            m = min(walk)[0]
            return "E.6 king walk", [(kk, rook, st) for d, kk in walk if d == m]
    got = []                                                      # E.7 wait
    if rh < kh:
        got = [s for s in (square_at(ra, h, p) for h in (rh - 1, rh + 1) if 0 <= h < kh) if ok(king, s)]
        if not got and rh + 1 == kh and ok(king, square_at(ra, kh, p)):
            got = [square_at(ra, kh, p)]
    else:
        got = along_line(king, black, p, R, av)
    if not got:
        for h in (rh - 1, rh + 1):
            s = square_at(ra, h, p)
            if s is not None and ok(king, s):
                got = [s]; break
    if got:
        return "E.7 wait", [(king, s, st) for s in got]
    return "E none", []


NAMES = {"mate": "1.1 mate", "2 opposition": "1.2 start the push", "2 already in opposition": "1.2 start the push",
         "3 king off the edge": "1.3a", "3 out of the corner": "1.3b", "3 rook beside Black": "1.3c",
         "3 rook far away": "1.3d", "4 walk": "1.4 walk", "5 rook behind": "1.5 rook behind",
         "6 line behind": "1.6 prepare", "push: corner": "2.2 corner", "push: opposition": "2.3 opposition",
         "push: rook": "2.4/2.5 rook"}


def rule_moves(king, rook, black, push=None):
    if push is not None and push[0] == "E":
        av = moves(king, rook, black)
        mates = [(a, b, push) for (a, b), rep in av.items() if rep == []]
        if mates:
            return "E.1 mate", mates
        lab, mv = k.rule_moves(king, rook, black, None)
        if lab in ("2 opposition", "2 already in opposition"):
            return "E.2 start the push", mv
        return phase_e(king, rook, black, push[1], av)
    if push is not None:
        lab, mv = k.rule_moves(king, rook, black, push)
        return ("2.1 mate" if lab == "mate" else NAMES.get(lab, lab)), mv
    lab, mv = k.rule_moves(king, rook, black, None)
    if lab == "mate":
        return "1.1 mate", mv
    got = rule_1_2e(king, rook, black, moves(king, rook, black))
    if got:
        return "1.2E cut towards the edge", got
    return NAMES.get(lab, lab), mv
