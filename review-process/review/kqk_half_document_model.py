#!/usr/bin/env python3
"""Independent model of the KQK half-board method, from the text alone.

Written from docs/methods/kqk-half-board-method.md ("The words" and "How to
play", including the corner finish procedure adopted on 2026-10-23). Gaps are counted, never repaired.

  python3 -X utf8 review-process/review/kqk_half_document_model.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from kqk_common import (  # noqa: E402
    CORNERS, GAPS, NOTES, ROOT, any_cage, apply, black_in_check, black_moves,
    cheb, compare, empty_edge_lines, explore, file_cage, king_moves,
    knight_distance, on_line, opposition, queen_moves, rank_cage, report, sign,
    sq, summarise, tmove, tpos, tr, white_moves)

TABLE = {  # corner -> [(cage lock square, support mating square)], mating square
    (0, 7): ([(sq('d7'), sq('b6')), (sq('b5'), sq('c7'))], sq('b7')),
    (7, 7): ([(sq('e7'), sq('g6')), (sq('g5'), sq('f7'))], sq('g7')),
    (0, 0): ([(sq('d2'), sq('b3')), (sq('b4'), sq('c2'))], sq('b2')),
    (7, 0): ([(sq('e2'), sq('g3')), (sq('g4'), sq('f2'))], sq('g2')),
}
STARRED = {'P1', 'P2', 'P3', 'P4', 'M2', 'FR2', 'FR4', 'FR5', 'FR6', 'FR7', 'FF2', 'FF4', 'FF5', 'FF6', 'FF7'}


def in_rectangle(s, q, corner):
    """The corner rectangle from the queen's rank and file to `corner`."""
    return (min(q[0], corner[0]) <= s[0] <= max(q[0], corner[0])
            and min(q[1], corner[1]) <= s[1] <= max(q[1], corner[1]))


def is_mate(pos, m):
    after = apply(pos, m)
    return not black_moves(*after) and black_in_check(*after)


def mating_moves(pos):
    out = []
    for m in white_moves(*pos):
        after = apply(pos, m)
        if not black_moves(*after) and black_in_check(*after):
            out.append(m)
    return out


# ---- Phase zero -------------------------------------------------------------

def zero_entry(pos):
    wk, wq, bk = pos
    return bk in CORNERS and (opposition(wk, bk) or knight_distance(wq, bk))


def final_cage(pos, corner):
    """Corner-finish final cage: queen on a cage lock square of `corner`,
    Black inside the corner rectangle but off the queen's lines, our king
    outside it."""
    wk, wq, bk = pos
    locks = [lock for lock, _ in TABLE[corner][0]]
    return (wq in locks and in_rectangle(bk, wq, corner) and bk[0] != wq[0] and bk[1] != wq[1]
            and not in_rectangle(wk, wq, corner))


def phase_zero(pos):
    wk, wq, bk = pos
    if opposition(wk, bk):  # Z1
        out = mating_moves(pos)
        if out:
            return [(m, 'Z1', ('done',)) for m in out]
        GAPS['Z1: kings in opposition but no mating move'] += 1
    return procedure(pos, bk, first=1)  # Z2: the corner finish, from P1


def procedure(pos, corner, first):
    """P1-P4 of the corner finish procedure, from P`first`."""
    wk, wq, bk = pos
    locks = [lock for lock, _ in TABLE[corner][0]]

    def creates():
        return [m for m in queen_moves(pos) if m[2] in locks and final_cage(apply(pos, m), corner)]

    if first <= 1:  # P1
        out = creates()
        if out:
            return [(m, 'P1', ('M1', corner)) for m in out]
        inner = (corner[0] + (2 if corner[0] == 0 else -2), corner[1] + (2 if corner[1] == 0 else -2))
        out = [m for m in queen_moves(pos) if m[2] == inner]  # P2
        if not out:
            GAPS['P2: inner diagonal square unreachable'] += 1
        return [(m, 'P2', ('P3', corner)) for m in out]
    out = creates()  # P3
    if out:
        return [(m, 'P3', ('M1', corner)) for m in out]
    out = []  # P4
    if wk[1] != wq[1]:
        out += [m for m in king_moves(pos) if m[2] == (wk[0], wk[1] + sign(wq[1] - wk[1]))]
    if wk[0] != wq[0]:
        out += [m for m in king_moves(pos) if m[2] == (wk[0] + sign(wq[0] - wk[0]), wk[1])]
    if not out:
        GAPS['P4: no king step towards the queen'] += 1
    return [(m, 'P4', ('P3', corner)) for m in out]


def mate_from_final_cage(pos, corner):
    wk, wq, bk = pos
    if not final_cage(pos, corner):
        GAPS['M1/M2 without the final cage'] += 1
        return []
    support = dict(TABLE[corner][0])[wq]
    if wk != support:  # M1
        cand = [m for m in king_moves(pos) if not in_rectangle(m[2], wq, corner)]
        best = min((cheb(m[2], support) for m in cand), default=None)
        out = [m for m in cand if cheb(m[2], support) == best]
        if not out:
            GAPS['M1: no available square outside the cage'] += 1
        return [(m, 'M1', ('M1', corner)) for m in out]
    out = [m for m in queen_moves(pos) if m[2] == TABLE[corner][1]]  # M2
    if not out:
        GAPS['M2: mating square unreachable'] += 1
    return [(m, 'M2', ('done',)) for m in out]


# ---- Phase one --------------------------------------------------------------

def phase_one(pos):
    wk, wq, bk = pos
    near = [c for c in CORNERS if cheb(bk, c) <= 1]
    rank_c, file_c = [], []
    for m in queen_moves(pos):  # B1
        d = m[2]
        if not (cheb(d, bk) > 1 or cheb(d, wk) == 1):
            continue
        if any(knight_distance(d, c) for c in near):
            continue
        after = apply(pos, m)
        if rank_cage(*after) is not None:
            rank_c.append((rank_cage(*after), m))
        if file_cage(*after) is not None:
            file_c.append((file_cage(*after), m))
    chosen = set()
    for group in (rank_c, file_c):
        if group:
            best = min(x for x, _ in group)
            chosen |= {m for x, m in group if x == best}
    if chosen:
        # 2026-10-23 text: "Then if this move produces mate, we are finished."
        return [(m, 'B1', ('done',) if is_mate(pos, m) else ('P2',)) for m in sorted(chosen)]
    lines = empty_edge_lines(wk, bk)
    if not any(on_line(wq, line) for line in lines):  # B2
        out = [m for m in queen_moves(pos) if any(on_line(m[2], l) for l in lines) and cheb(m[2], bk) > 1]
        if out:
            return [(m, 'B2', ('B2 after',)) for m in sorted(out)]
    if wq not in CORNERS:  # B3
        out = [m for m in queen_moves(pos) if m[2] in CORNERS and cheb(m[2], bk) > 1]
        if out:
            return [(m, 'B3', ('B1',)) for m in sorted(out)]
    out = [m for m in queen_moves(pos) if m[2] in CORNERS and cheb(m[2], bk) > 1]  # B4
    return [(m, 'B4', ('B1',)) for m in sorted(out)]


# ---- Phase two --------------------------------------------------------------

def rank_play(pos, first):
    wk, wq, bk = pos
    depth = rank_cage(*pos)
    if depth is None:
        GAPS['phase two: no cage on the chosen axis'] += 1
        return []
    d = sign(bk[1] - wq[1])
    far_end = 0 if bk[0] >= 4 else 7
    if first <= 1:  # FR1
        out = []
        for m in queen_moves(pos):
            if cheb(m[2], bk) <= 1:
                continue
            if bk in CORNERS and knight_distance(m[2], bk):
                continue
            new = rank_cage(*apply(pos, m))
            if new is not None and new < depth:
                out.append((new, m))
        if out:
            best = min(x for x, _ in out)
            return [(m, 1, 1) for x, m in out if x == best]
    if first <= 2 and abs(bk[1] - wq[1]) >= 2:  # FR2
        one = (wq[0], wq[1] + d)
        if cheb(one, bk) <= 1:
            if wq[0] == far_end:
                GAPS['FR2: queen already at the farther end'] += 1
            else:
                out = [m for m in queen_moves(pos) if m[2] == (far_end, wq[1])]
                if out:
                    return [(out[0], 2, 1)]
                GAPS['FR2: farther end unreachable'] += 1
    if wk[0] == bk[0] and abs(wk[1] - bk[1]) == 2:  # FR4, FR5: kings in opposition
        for c in CORNERS:
            beside = cheb(bk, c) == 1 and (bk[0] == c[0] or bk[1] == c[1])
            if beside and abs(wq[0] - c[0]) == abs(wq[1] - c[1]):
                if wq[0] == bk[0] or abs(wq[1] - bk[1]) != 1:
                    GAPS['FR4: no diagonal step onto Black\'s rank away from its file'] += 1
                    break
                dest = (wq[0] + sign(wq[0] - bk[0]), bk[1])
                out = [m for m in queen_moves(pos) if m[2] == dest]
                if out:
                    return [(out[0], 4, 6)]
                GAPS['FR4: destination unreachable'] += 1
                break
        if abs(wq[1] - bk[1]) == 1:
            out = [m for m in queen_moves(pos) if m[2] == (wq[0], bk[1])]
            if out:  # FR5
                return [(out[0], 5, 6)]
        GAPS['FR5: check square unreachable'] += 1
    if abs(bk[1] - wq[1]) == 1:  # FR6
        target = (bk[0] + 1 if bk[0] <= 3 else bk[0] - 1, wq[1] - d)
        if wk != target:
            if wk[1] == target[1] or wk[0] == target[0]:
                step = (wk[0] + sign(target[0] - wk[0]), wk[1] + sign(target[1] - wk[1]))
            else:
                step = (wk[0] + sign(target[0] - wk[0]), wk[1] + sign(target[1] - wk[1]))
            m = ('K', wk, step)
            if m not in white_moves(*pos):
                GAPS['FR6: prescribed step illegal'] += 1
                return []
            if rank_cage(*apply(pos, m)) is None:
                GAPS['FR6: step leaves our side of the queen boundary'] += 1
                return []
            return [(m, 6, 1)]
    else:
        NOTES['FR6 reached with the king approach square undefined'] += 1
    dest = far_end if wq[0] != far_end else (1 if far_end == 0 else 6)  # FR7
    out = [m for m in queen_moves(pos) if m[2] == (dest, wq[1])]
    if not out:
        GAPS['FR7: destination unreachable'] += 1
    return [(m, 7, 1) for m in out[:1]]


def phase_two(pos, axis, first=1):
    if axis == 'R':
        out, conv, p = rank_play(pos, first), (lambda m: m), 'FR'
    else:
        out, conv, p = rank_play(tpos(pos), first), tmove, 'FF'
    res = []
    for m, n, k in out:
        m = conv(m)
        after = apply(pos, m)
        mate = not black_moves(*after) and black_in_check(*after)
        res.append((m, f'{p}{n}', ('done',) if mate and n == 5 else ('ax', axis, k)))
    return res


def select_and_play(pos):
    out = []
    if rank_cage(*pos) is not None:
        out += phase_two(pos, 'R')
    if file_cage(*pos) is not None:
        out += phase_two(pos, 'F')
    return out


def proceed(pos, phase):
    if phase <= 1 and not any_cage(pos):
        return phase_one(pos)
    if any_cage(pos):
        return select_and_play(pos)
    GAPS['no phase entered'] += 1
    return []


def candidates(pos, memory):
    kind = memory[0]
    if kind == 'start':
        return phase_zero(pos) if zero_entry(pos) else proceed(pos, 1)
    if kind == 'P2':
        return proceed(pos, 2)
    if kind == 'B2 after':
        return proceed(pos, 2) if any_cage(pos) else phase_one(pos)
    if kind == 'B1':
        return phase_one(pos)
    if kind == 'ax':
        return phase_two(pos, memory[1], memory[2])
    if kind == 'P3':
        return procedure(pos, memory[1], first=3)
    if kind == 'M1':
        return mate_from_final_cage(pos, memory[1])
    raise ValueError(memory)


def axis_extra(rule, nxt, ctrl_mem):
    if rule[:2] not in ('FR', 'FF'):
        return None
    if nxt is not None:
        return nxt[1] if nxt[0] == 'ax' else None
    return 'R' if 'Some(Rank)' in ctrl_mem else 'F' if 'Some(File)' in ctrl_mem else None


def main():
    roots, graph, failures = explore(candidates)
    value, summary = summarise(roots, graph, failures, STARRED)
    comparison = compare(graph, value, roots, [str(ROOT / 'target/release/kqk_daniel'), '--half', 'graph'],
                         extra=axis_extra)
    report(summary, comparison)


if __name__ == '__main__':
    main()
