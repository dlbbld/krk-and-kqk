#!/usr/bin/env python3
"""Independent model of the KQK quarter-board method, from the text alone.

Written from docs/methods/kqk-quarter-board-method.md ("The words" and "How
to play"). Two undefined terms are read as follows and reported: a
"guarded square" is next to our king (as KRK quarter-board defines it), and
a "rank cage"/"file cage" is a one-line cage with one interior rank/file.
Gaps are counted, never repaired.

  python3 -X utf8 review-process/review/kqk_quarter_document_model.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from kqk_common import (  # noqa: E402
    CORNERS, GAPS, NOTES, ROOT, apply, black_in_check, black_moves, cheb,
    compare, empty_edge_lines, explore, king_moves, knight_distance, on_line,
    opposition, queen_moves, report, sign, sq, summarise, white_moves)

LOCK = {  # (corner, orientation) -> (cage lock, support mating square, mating square)
    ((0, 7), 'R'): (sq('d7'), sq('b6'), sq('b7')), ((7, 7), 'R'): (sq('e7'), sq('g6'), sq('g7')),
    ((0, 0), 'R'): (sq('d2'), sq('b3'), sq('b2')), ((7, 0), 'R'): (sq('e2'), sq('g3'), sq('g2')),
    ((0, 7), 'F'): (sq('b5'), sq('c7'), sq('b7')), ((7, 7), 'F'): (sq('g5'), sq('f7'), sq('g7')),
    ((0, 0), 'F'): (sq('b4'), sq('c2'), sq('b2')), ((7, 0), 'F'): (sq('g4'), sq('f2'), sq('g2')),
}
STARRED = {'Z2', 'Z3', 'Z4', 'R1', 'L1', 'L2', 'M2'}


def guarded(s, wk):
    return cheb(s, wk) == 1


def safe(s, pos):
    """A guarded square or a square not attacked by Black."""
    return guarded(s, pos[0]) or cheb(s, pos[2]) > 1


# ---- The words -------------------------------------------------------------

def cage(pos):
    """(corner, size, interior files, interior ranks, files, ranks) or None."""
    wk, wq, bk = pos
    if bk[0] == wq[0] or bk[1] == wq[1]:
        return None
    corner = (0 if bk[0] < wq[0] else 7, 0 if bk[1] < wq[1] else 7)
    files = range(min(wq[0], corner[0]), max(wq[0], corner[0]) + 1)
    ranks = range(min(wq[1], corner[1]), max(wq[1], corner[1]) + 1)
    if wk[0] in files and wk[1] in ranks:
        return None
    return corner, len(files) * len(ranks), len(files) - 1, len(ranks) - 1, files, ranks


def forbidden(c):
    return c is not None and c[1] == 6


def outside(s, c):
    return not (s[0] in c[4] and s[1] in c[5])


def orientation(c):
    """'R' for one interior rank, 'F' for one interior file, 'both', or None."""
    rank, file = c[3] == 1, c[2] == 1
    return 'both' if rank and file else 'R' if rank else 'F' if file else None


def one_line(pos):
    c = cage(pos)
    return c if c is not None and orientation(c) else None


def finishing(pos):
    """(lock, support, mating square) for the current one-line cage, or None."""
    c = one_line(pos)
    if c is None:
        return None
    o = orientation(c)
    if o == 'both':
        GAPS['one-line cage with one interior rank and one interior file: table ambiguous'] += 1
        return None
    return LOCK[(c[0], o)]


def final_cage(pos):
    f = finishing(pos)
    return f is not None and pos[1] == f[0]


def shrink_targets(pos):
    c = cage(pos)
    if c is None:
        return []
    wk, wq, bk = pos
    out = []
    if c[2] > 1:
        out.append((wq[0] + sign(bk[0] - wq[0]), wq[1]))
    if c[3] > 1:
        out.append((wq[0], wq[1] + sign(bk[1] - wq[1])))
    return out


def is_mate(pos, m):
    after = apply(pos, m)
    return not black_moves(*after) and black_in_check(*after)


# ---- Phase zero --------------------------------------------------------------

def zero_entry(pos):
    wk, wq, bk = pos
    return bk in CORNERS and (opposition(wk, bk) or knight_distance(wq, bk))


def edge_neighbour(lock, corner):
    """The lock square's orthogonal neighbour on the board edge."""
    for d in ((0, 1), (0, -1), (1, 0), (-1, 0)):
        n = (lock[0] + d[0], lock[1] + d[1])
        if 0 <= n[0] < 8 and 0 <= n[1] < 8 and (n[0] == corner[0] or n[1] == corner[1]):
            return n
    return None


def phase_zero(pos):
    wk, wq, bk = pos
    corner = bk
    if opposition(wk, bk):  # Z1
        out = [m for m in white_moves(*pos) if is_mate(pos, m)]
        if out:
            return [(m, 'Z1', ('done',)) for m in out]
        GAPS['Z1: opposition without a mate in one'] += 1
    lock = None
    for o in 'RF':
        L = LOCK[(corner, o)][0]
        orth = (L[0] == wq[0]) != (L[1] == wq[1])
        if orth and cheb(L, wq) == 1 and cheb(L, corner) > cheb(wq, corner):
            lock = L
    if lock is None:
        GAPS['Z2: no cage lock square one step from the queen'] += 1
        return []
    edge = edge_neighbour(lock, corner)
    if wk not in (lock, edge):  # Z2
        out = [m for m in queen_moves(pos) if m[2] == lock]
        return [(m, 'Z2', ('proceed', 5)) for m in out]
    if lock[1] == wq[1]:  # Z3: perpendicular to Z2's direction, away from the nearer edge
        dest = (wq[0], wq[1] + (1 if wq[1] < 7 - wq[1] else -1))
    else:
        dest = (wq[0] + (1 if wq[0] < 7 - wq[0] else -1), wq[1])
    out = [m for m in queen_moves(pos) if m[2] == dest]
    if not out:
        GAPS['Z3: destination unreachable'] += 1
    return [(m, 'Z3', ('Z4', corner, lock)) for m in out]


def z4(pos, corner, blocked):
    wk = pos[0]
    other = [LOCK[(corner, o)][0] for o in 'RF' if LOCK[(corner, o)][0] != blocked][0]
    if wk not in (blocked, edge_neighbour(blocked, corner)):
        GAPS['Z4: our king no longer on the blocked squares'] += 1
    out = [m for m in queen_moves(pos) if m[2] == other
           and abs(m[2][0] - m[1][0]) == abs(m[2][1] - m[1][1]) == 1]
    if not out:
        GAPS['Z4: no diagonal step to the other cage lock square'] += 1
    return [(m, 'Z4', ('proceed', 5)) for m in out]


# ---- Phases one to five ------------------------------------------------------

def phase_one(pos):
    wk, wq, bk = pos
    out = [m for m in queen_moves(pos) if safe(m[2], pos)
           and cage(apply(pos, m)) is not None and not forbidden(cage(apply(pos, m)))]
    if out:  # B1
        return [(m, 'B1', ('proceed', 2)) for m in out]
    lines = empty_edge_lines(wk, bk)
    if not any(on_line(wq, line) for line in lines):  # B2
        out = [m for m in queen_moves(pos) if any(on_line(m[2], l) for l in lines) and cheb(m[2], bk) > 1]
        if out:
            return [(m, 'B2', ('B2 after',)) for m in out]
    if wq not in CORNERS:  # B3
        out = [m for m in queen_moves(pos) if m[2] in CORNERS and cheb(m[2], bk) > 1]
        if out:
            return [(m, 'B3', ('B1',)) for m in out]
    out = [m for m in queen_moves(pos) if m[2] in CORNERS and cheb(m[2], bk) > 1]  # B4
    return [(m, 'B4', ('B1',)) for m in out]


def shrinks(pos):
    """A1's eligible moves: (size, move) for smaller same-corner cages."""
    c = cage(pos)
    if c is None:
        return []
    out = []
    for m in queen_moves(pos):
        if safe(m[2], pos):
            c2 = cage(apply(pos, m))
            if c2 and c2[0] == c[0] and c2[1] < c[1] and not forbidden(c2):
                out.append((c2[1], m))
    return out


def phase_two(pos):
    out = shrinks(pos)
    best = min(x for x, _ in out)
    return [(m, 'A1', ('done',) if is_mate(pos, m) else ('proceed', 3)) for x, m in out if x == best]


def phase_three(pos):
    wk, wq, bk = pos
    c = cage(pos)
    if c is None:
        GAPS['phase three without a cage'] += 1
        return []
    out = []
    for m in queen_moves(pos):  # R1
        if cheb(m[1], m[2]) == 1 and safe(m[2], pos):
            c2 = one_line(apply(pos, m))
            if c2 is not None and not forbidden(c2):
                if c2[0] != c[0]:
                    NOTES['R1: one-line cage with another corner'] += 1
                out.append((c2[1], m))
    if out:
        best = min(x for x, _ in out)
        return [(m, 'R1', ('R1 after',)) for x, m in out if x == best]
    out = []
    for m in queen_moves(pos):  # R2
        t = m[2]
        towards = (t[1] == wq[1] and t[0] - wq[0] == sign(bk[0] - wq[0])) or \
                  (t[0] == wq[0] and t[1] - wq[1] == sign(bk[1] - wq[1]))
        if towards and safe(t, pos):
            c2 = cage(apply(pos, m))
            if c2 and c2[0] == c[0] and not forbidden(c2):
                out.append(m)
    if out:
        return [(m, 'R2', ('R1',)) for m in out]
    targets = shrink_targets(pos)
    if not targets:
        GAPS['R3/R4: no queen shrink target'] += 1
        return []
    near = min(cheb(wk, t) for t in targets)
    nearest = [t for t in targets if cheb(wk, t) == near]
    if len(nearest) > 1:
        NOTES[f'R3/R4: two nearest queen shrink targets (distance {"one" if near == 1 else ">1"})'] += 1
    if near > 1:  # R3
        out = [m for m in king_moves(pos) if outside(m[2], c)
               and min(cheb(m[2], t) for t in nearest) < near]
        if out:
            return [(m, 'R3', ('R1',)) for m in out]
        GAPS['R3: no king move reduces the distance'] += 1
        return []
    out = [m for m in king_moves(pos) if outside(m[2], c)
           and any(cheb(m[2], t) == 1 for t in nearest)]  # R4
    if not out:
        GAPS['R4: no king move keeps guarding the target'] += 1
    return [(m, 'R4', ('R1',)) for m in out]


def phase_four(pos):
    wk, wq, bk = pos
    c = one_line(pos)
    lock, support, _ = finishing(pos)

    def keeps(m):
        c2 = one_line(apply(pos, m))
        return c2 is not None and c2[0] == c[0]

    ok = lambda s: cheb(s, bk) > 1 or guarded(s, wk)
    out = [m for m in queen_moves(pos) if m[2] == lock and ok(lock) and keeps(m)]
    if out:  # L1
        return [(m, 'L1', ('proceed', 5)) for m in out]
    out = []
    for m in queen_moves(pos):  # L2
        t = m[2]
        if (t[0] == wq[0] or t[1] == wq[1]) and ok(t) and cheb(t, lock) < cheb(wq, lock) \
                and keeps(m) and not forbidden(cage(apply(pos, m))):
            out.append((cheb(t, lock), m))
    if out:
        best = min(x for x, _ in out)
        return [(m, 'L2', ('L1',)) for x, m in out if x == best]
    if wk == support:  # L3
        out = [m for m in king_moves(pos) if outside(m[2], c) and cheb(m[2], support) == 1]
    else:
        cand = [m for m in king_moves(pos) if outside(m[2], c)]
        best = min((cheb(m[2], support) for m in cand), default=None)
        out = [m for m in cand if cheb(m[2], support) == best]
    if not out:
        GAPS['L3: no available square'] += 1
    return [(m, 'L3', ('L1',)) for m in out]


def l1_continue(pos):
    """Continue with L1: L1, L2, L3 without rechecking phase four's entry."""
    if one_line(pos) is None or finishing(pos) is None:
        GAPS['continue with L1 without a one-line cage'] += 1
        return []
    return phase_four(pos)


def phase_five(pos):
    wk, wq, bk = pos
    c = one_line(pos)
    _, support, mating = finishing(pos)
    if wk != support:  # M1
        cand = [m for m in king_moves(pos) if outside(m[2], c)]
        best = min((cheb(m[2], support) for m in cand), default=None)
        out = [m for m in cand if cheb(m[2], support) == best]
        if not out:
            GAPS['M1: no available square'] += 1
        return [(m, 'M1', ('M1',)) for m in out]
    out = [m for m in queen_moves(pos) if m[2] == mating]  # M2
    if not out:
        GAPS['M2: mating square unreachable'] += 1
    return [(m, 'M2', ('done',)) for m in out]


def proceed(pos, phase):
    if phase <= 1 and cage(pos) is None:
        return phase_one(pos)
    if phase <= 2 and cage(pos) is not None and shrinks(pos):
        return phase_two(pos)
    if phase <= 3 and one_line(pos) is None:
        return phase_three(pos)
    if phase <= 4 and one_line(pos) is not None and not final_cage(pos):
        return phase_four(pos)
    if final_cage(pos):
        return phase_five(pos)
    GAPS[f'no phase entered (from phase {phase})'] += 1
    return []


def candidates(pos, memory):
    kind = memory[0]
    if kind == 'start':
        return phase_zero(pos) if zero_entry(pos) else proceed(pos, 1)
    if kind == 'proceed':
        return proceed(pos, memory[1])
    if kind == 'B2 after':
        return proceed(pos, 2) if cage(pos) is not None else phase_one(pos)
    if kind == 'B1':
        return phase_one(pos)
    if kind == 'R1 after':
        return proceed(pos, 5) if final_cage(pos) else proceed(pos, 4)
    if kind == 'R1':
        return phase_three(pos)
    if kind == 'L1':
        return l1_continue(pos)
    if kind == 'M1':
        if not final_cage(pos):
            GAPS['continue with M1 without the final cage'] += 1
            return []
        return phase_five(pos)
    if kind == 'Z4':
        return z4(pos, memory[1], memory[2])
    raise ValueError(memory)


def main():
    roots, graph, failures = explore(candidates)
    value, summary = summarise(roots, graph, failures, STARRED)
    comparison = compare(graph, value, roots, [str(ROOT / 'target/release/kqk_daniel'), '--quarter', 'graph'])
    report(summary, comparison)


if __name__ == '__main__':
    main()
