#!/usr/bin/env python3
"""Independent model of the KQK knight approach method, from the text alone.

Written from docs/methods/kqk-knight-approach-method.md ("The words" and
"How to play"). The cage, one-line, forbidden, final-cage and table terms
are defined word for word as in the quarter-board document, so they are
reused from kqk_quarter_document_model.py. "Guarded square" is undefined
here too and is read as a square next to our king. Gaps are counted, never
repaired.

  python3 -X utf8 review-process/review/kqk_knight_document_model.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from kqk_common import (  # noqa: E402
    CORNERS, GAPS, NOTES, ROOT, apply, cheb, compare, empty_edge_lines,
    explore, king_moves, knight_distance, on_line, queen_moves, report,
    summarise, white_moves)
from kqk_quarter_document_model import (  # noqa: E402
    cage, final_cage, finishing, forbidden, is_mate, one_line, outside, safe)

STARRED = {'Z2', 'K3', 'F1', 'F2', 'M2'}


def inward_diagonal(corner):
    return (corner[0] + (1 if corner[0] == 0 else -1), corner[1] + (1 if corner[1] == 0 else -1))


def edge_opposition(pos):
    """Our king on a bordering edge with one square between the kings."""
    wk, _, bk = pos
    return bk in CORNERS and ((wk[1] == bk[1] and abs(wk[0] - bk[0]) == 2)
                              or (wk[0] == bk[0] and abs(wk[1] - bk[1]) == 2))


def zero_entry(pos):
    wk, wq, bk = pos
    if bk not in CORNERS:
        return False
    return edge_opposition(pos) or (knight_distance(wq, bk) and cheb(wk, inward_diagonal(bk)) == 1)


def phase_zero(pos):
    if edge_opposition(pos):  # Z1
        out = [m for m in white_moves(*pos) if is_mate(pos, m)]
        if len(out) > 1:
            NOTES['Z1: "the mate in one" has several mating moves'] += 1
        if out:
            return [(m, 'Z1', ('done',)) for m in out]
        GAPS['Z1: no mate in one'] += 1
    target = inward_diagonal(pos[2])  # Z2
    out = [m for m in queen_moves(pos) if m[2] == target]
    if not out:
        GAPS['Z2: inward diagonal square unreachable'] += 1
    return [(m, 'Z2', ('done',)) for m in out]


def keeps_cage(pos, m, c):
    c2 = cage(apply(pos, m))
    return c2 is not None and c2[0] == c[0] and not forbidden(c2)


def phase_one(pos):
    wk, wq, bk = pos
    out = [m for m in queen_moves(pos) if safe(m[2], pos)
           and cage(apply(pos, m)) is not None and not forbidden(cage(apply(pos, m)))]
    if out:  # C1
        return [(m, 'C1', ('proceed', 2)) for m in out]
    lines = empty_edge_lines(wk, bk)
    if wq not in CORNERS and not any(on_line(wq, l) for l in lines):  # C2
        out = [m for m in queen_moves(pos) if any(on_line(m[2], l) for l in lines) and cheb(m[2], bk) > 1]
        if out:
            return [(m, 'C2', ('C2 after',)) for m in out]
    out = [m for m in queen_moves(pos) if m[2] in CORNERS and cheb(m[2], bk) > 1]  # C3
    return [(m, 'C3', ('C1',)) for m in out]


def phase_two(pos):
    wk, wq, bk = pos
    c = cage(pos)
    if c is None:
        GAPS['phase two without a cage'] += 1
    else:
        out = [m for m in queen_moves(pos) if knight_distance(m[2], bk) and keeps_cage(pos, m, c)]
        if out:  # K1
            return [(m, 'K1', ('proceed', 3)) for m in out]
        if abs(bk[1] - wq[1]) > 1 and abs(bk[0] - wq[0]) > 1:  # K2
            out = []
            for m in queen_moves(pos):
                t = m[2]
                if safe(t, pos) and keeps_cage(pos, m, c) and (abs(bk[1] - t[1]) == 1 or abs(bk[0] - t[0]) == 1):
                    out.append(m)
            if out:
                return [(m, 'K2', ('proceed', 4) if final_cage(apply(pos, m)) else ('K1',)) for m in out]
    out = [m for m in queen_moves(pos) if final_cage(apply(pos, m))]  # K3
    if not out:
        GAPS['K3: no move creates the final cage'] += 1
    return [(m, 'K3', ('proceed', 4)) for m in out]


def phase_three(pos):
    wk, wq, bk = pos
    if bk in CORNERS:  # F1
        dist = {(-1, 0): wq[0], (1, 0): 7 - wq[0], (0, -1): wq[1], (0, 1): 7 - wq[1]}
        near = min(dist.values())
        dests = [(wq[0] + d[0], wq[1] + d[1]) for d, v in dist.items() if v == near and v > 0]
        out = [m for m in queen_moves(pos) if m[2] in dests]
        if out:
            return [(m, 'F1', ('proceed', 4)) for m in out]
        GAPS['F1: no step towards the nearest edge'] += 1
    edges = [d for d, on in (((1, 0), wq[0] == 0), ((-1, 0), wq[0] == 7),
                              ((0, 1), wq[1] == 0), ((0, -1), wq[1] == 7)) if on]
    if edges and knight_distance(wq, bk):  # F2
        out = [m for m in queen_moves(pos) if knight_distance(m[2], bk) and any(
            (m[2][0] - wq[0]) * d[0] > 0 and m[2][1] == wq[1] if d[0] else (m[2][1] - wq[1]) * d[1] > 0 and m[2][0] == wq[0]
            for d in edges)]
        if out:
            return [(m, 'F2', ('F1',)) for m in out]
        GAPS['F2: no inward move to knight distance'] += 1
    c = cage(pos)
    if c is None:
        GAPS['phase three without a cage'] += 1
        return []
    out = [m for m in queen_moves(pos) if knight_distance(m[2], bk) and keeps_cage(pos, m, c)]
    if out:  # F3
        return [(m, 'F3', ('proceed', 4) if final_cage(apply(pos, m)) else ('F1',)) for m in out]
    out = [m for m in king_moves(pos) if outside(m[2], c)]  # F4
    if not out:
        GAPS['F4: no king move outside the cage'] += 1
    return [(m, 'F4', ('F1',)) for m in out]


def phase_four(pos):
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
    c = cage(pos)
    if phase <= 1 and (c is None or forbidden(c)):
        return phase_one(pos)
    if phase <= 2 and not final_cage(pos) and not knight_distance(pos[1], pos[2]):
        return phase_two(pos)
    if phase <= 3 and not final_cage(pos):
        return phase_three(pos)
    if final_cage(pos):
        return phase_four(pos)
    GAPS[f'no phase entered (from phase {phase})'] += 1
    return []


def candidates(pos, memory):
    kind = memory[0]
    if kind == 'start':
        return phase_zero(pos) if zero_entry(pos) else proceed(pos, 1)
    if kind == 'proceed':
        return proceed(pos, memory[1])
    if kind == 'C2 after':
        return proceed(pos, 2) if cage(pos) is not None else phase_one(pos)
    if kind == 'C1':
        return phase_one(pos)
    if kind == 'K1':
        return phase_two(pos)
    if kind == 'F1':
        return phase_three(pos)
    if kind == 'M1':
        if not final_cage(pos):
            GAPS['continue with M1 without the final cage'] += 1
            return []
        return phase_four(pos)
    raise ValueError(memory)


def main():
    roots, graph, failures = explore(candidates)
    value, summary = summarise(roots, graph, failures, STARRED)
    comparison = compare(graph, value, roots, [str(ROOT / 'target/release/kqk_daniel'), '--knight-approach', 'graph'])
    report(summary, comparison)


if __name__ == '__main__':
    main()
