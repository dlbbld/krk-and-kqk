"""KRK quarter-board rule model retained from Claude Code's document review.

Ordinary move generation is retained from reviewer snapshot b0d05ec. Imports
and module packaging are adapted for permanent use; reduction labels were
renumbered R3-R5 to R2-R4 on 2026-10-25, including the R2.2 memory tag.
On 2026-10-30 the generic mating search was replaced by the adopted explicit
rook sequence. This edited model is not a fresh independent review.
It preserves every written continuation, explicit task step and final-target memory.
"""
# Cage predicates retain the existing valid-cage meaning after the
# 2026-10-31 terminology refinement; broad geometry does not add candidates.

from collections import Counter
from krk_instruction_chess import (
    apply, black_in_check, black_moves, cheb, fen, legal_starts, sign, tmove,
    tpos, tr, uci, white_moves, CORNERS)

GAPS = Counter()
NOTES = Counter()

def guarded(s, wk):
    return cheb(s, wk) == 1


def connected(pos):
    return cheb(pos[0], pos[1]) == 1


# ---- The words -------------------------------------------------------------

def cage(pos):
    """(corner, size, files, ranks) of the cage, or None."""
    wk, wr, bk = pos
    if bk[0] == wr[0] or bk[1] == wr[1]:
        return None
    corner = (0 if bk[0] < wr[0] else 7, 0 if bk[1] < wr[1] else 7)
    files = range(min(wr[0], corner[0]), max(wr[0], corner[0]) + 1)
    ranks = range(min(wr[1], corner[1]), max(wr[1], corner[1]) + 1)
    if wk[0] in files and wk[1] in ranks:
        return None
    if len(files) * len(ranks) == 4:  # the rook diagonally next to the corner
        return None
    return corner, len(files) * len(ranks), files, ranks


def in_block(s, c):
    return s[0] in c[2] and s[1] in c[3]


def one_line(pos):
    """'R' (one-rank cage), 'F' (one-file cage), 'both' or None."""
    c = cage(pos)
    if c is None:
        return None
    rank = abs(c[0][1] - pos[1][1]) == 1
    file = abs(c[0][0] - pos[1][0]) == 1
    if rank and file:
        return 'both'
    return 'R' if rank else 'F' if file else None


def shrink_targets(pos):
    wk, wr, bk = pos
    if bk[0] == wr[0] or bk[1] == wr[1]:
        return []
    return [(wr[0], wr[1] + sign(bk[1] - wr[1])), (wr[0] + sign(bk[0] - wr[0]), wr[1])]


def final_targets(corner):
    """For a one-rank cage at `corner`: (rook target, king target)."""
    sx = 1 if corner[0] == 0 else -1
    sy = 1 if corner[1] == 0 else -1
    return (corner[0] + 2 * sx, corner[1] + sy), (corner[0] + sx, corner[1] + 2 * sy)


def is_final_cage(pos, axis, corner):
    view, c = (pos, corner) if axis == 'R' else (tpos(pos), tr(corner))
    rook_t, king_t = final_targets(c)
    sx = 1 if c[0] == 0 else -1
    return view[1] == rook_t and view[0] == king_t and view[2] in (c, (c[0] + sx, c[1]))


# ---- Explicit mating task (no phase zero and no mate search) ---------------

def corner_mate_moves(pos, step):
    wk, wr, bk = pos
    if step not in (1, 2, 3):
        return ()
    if step == 3 and q_rule(pos) != 'corner opposition':
        return ()
    # Normalize the rank case by transposing; keep a separate derivation from
    # the Rust controller and use the independent chess mechanics for legality.
    transposed = wk[0] not in (0, 7)
    k, r, b = tpos(pos) if transposed else pos
    if step == 3 and abs(r[0] - k[0]) <= 1:
        dest = (2 if k[0] == 0 else 5, r[1])
    elif step == 2:
        dr = 1 if b[1] == 0 else -1
        nr = r[1] + dr
        dest = (r[0], nr if 0 <= nr <= 7 else r[1] - dr)
    else:
        dest = (r[0], b[1])
    dest = tr(dest) if transposed else dest
    return tuple(m for m in white_moves(*pos) if m == ('R', wr, dest))


def q_rule(pos):
    """Which phase-zero picture is on the board, or None (all three start Z1)."""
    wk, _, bk = pos
    if bk in CORNERS:
        cf, cr = bk
        sx, sy = (1 if cf == 0 else -1), (1 if cr == 0 else -1)
        if wk in ((cf, cr + 2 * sy), (cf + 2 * sx, cr)):
            return 'corner opposition'
        if wk in ((cf + 2 * sx, cr + 2 * sy), (cf + sx, cr + 2 * sy), (cf + 2 * sx, cr + sy)):
            return 'diagonal or knight post'
        return None
    for corner in CORNERS:
        cf, cr = corner
        sx, sy = (1 if cf == 0 else -1), (1 if cr == 0 else -1)
        diag = (cf + 2 * sx, cr + 2 * sy)
        if bk == (cf + sx, cr):  # beside the corner on the edge rank
            if wk in ((bk[0], bk[1] + 2 * sy), diag):
                return 'beside the corner'
        if bk == (cf, cr + sy):  # beside the corner on the edge file
            if wk in ((bk[0] + 2 * sx, bk[1]), diag):
                return 'beside the corner'
    return None


def zero_entry(pos):
    wk, _, bk = pos
    if bk in CORNERS and cheb(wk, bk) == 2:
        return True
    for corner in CORNERS:
        cf, cr = corner
        sx, sy = (1 if cf == 0 else -1), (1 if cr == 0 else -1)
        diag = (cf + 2 * sx, cr + 2 * sy)
        if bk == (cf + sx, cr) and wk in ((bk[0], bk[1] + 2 * sy), diag):
            return True
        if bk == (cf, cr + sy) and wk in ((bk[0] + 2 * sx, bk[1]), diag):
            return True
    return False


def start_task(pos, label):
    moves = corner_mate_moves(pos, 3)
    if not moves:
        GAPS['explicit mating task: no entry move'] += 1
        return []
    return [(m, label, ('task', 2)) for m in moves]


# ---- Phases one to five ----------------------------------------------------

def rook_moves(pos):
    return [m for m in white_moves(*pos) if m[0] == 'R']


def king_moves(pos):
    return [m for m in white_moves(*pos) if m[0] == 'K']


def phase_one(pos):
    wk, wr, bk = pos
    if q_rule(pos) == 'corner opposition':  # C1
        return start_task(pos, 'C1')
    out = [m for m in rook_moves(pos) if guarded(m[2], wk) and cage(apply(pos, m))]
    if out:  # C2
        return [(m, 'C2', ('proceed', 3)) for m in out]
    out = [m for m in rook_moves(pos) if guarded(m[2], wk)]
    if out:  # C3
        return [(m, 'C3', ('proceed', 2)) for m in out]
    out = [m for m in rook_moves(pos)
           if (abs(m[2][0] - wk[0]) <= 1 or abs(m[2][1] - wk[1]) <= 1) and cheb(m[2], bk) > 1]
    if out:  # C4
        return [(m, 'C4', ('C1',)) for m in out]
    return []


def phase_two(pos):
    wk, wr, bk = pos
    if q_rule(pos) == 'corner opposition':  # B1
        return start_task(pos, 'B1')
    out = [m for m in rook_moves(pos) if guarded(m[2], wk) and cage(apply(pos, m))]
    if out:  # B2
        return [(m, 'B2', ('proceed', 3)) for m in out]
    out = [m for m in king_moves(pos) if guarded(wr, m[2]) and cage(apply(pos, m))]
    if out:  # B3
        return [(m, 'B3', ('proceed', 3)) for m in out]
    # B4: on our king's rank, one square along the file; otherwise on its file, one along the rank
    if wk[1] == wr[1]:
        dests = [(wr[0], wr[1] + 1), (wr[0], wr[1] - 1)]
    elif wk[0] == wr[0]:
        dests = [(wr[0] + 1, wr[1]), (wr[0] - 1, wr[1])]
    else:
        GAPS['B4: king and rook share no rank or file'] += 1
        return []
    out = [m for m in rook_moves(pos) if m[2] in dests]
    return [(m, 'B4', ('B4 after',)) for m in out]


def r_continuation(after):
    return ('proceed', 4) if one_line(after) in ('R', 'F', 'both') else ('R1',)


def phase_three(pos):
    wk, wr, bk = pos
    c = cage(pos)
    if c is None:
        GAPS['phase three without a cage'] += 1
    else:  # R1
        out = []
        for m in rook_moves(pos):
            if guarded(m[2], wk):
                after = apply(pos, m)
                c2 = cage(after)
                if c2 and c2[0] == c[0] and c2[1] < c[1]:
                    out.append((c2[1], m))
        if out:
            best = min(size for size, _ in out)
            return [(m, 'R1', r_continuation(apply(pos, m))) for size, m in out if size == best]
    targets = shrink_targets(pos)
    out = [m for m in king_moves(pos) if m[2] in targets]
    if out:  # R2 step 1
        return [(m, 'R2', ('R2 rook', c[0] if c else None)) for m in out]
    for t in targets:  # R3
        if cheb(wk, t) == 1 and cheb(t, bk) == 1:
            out = [m for m in king_moves(pos) if guarded(wr, m[2]) and cheb(m[2], t) == 1]
            if out:
                return [(m, 'R3', ('R1',)) for m in out]
    out = [m for m in king_moves(pos) if (m[2][0] == wk[0] or m[2][1] == wk[1]) and guarded(wr, m[2])]
    if out:  # R4
        return [(m, 'R4', ('R1',)) for m in out]
    return []


def r2_rook(pos, corner):
    wk = pos[0]
    out, other = [], []
    for m in rook_moves(pos):
        if guarded(m[2], wk):
            c = cage(apply(pos, m))
            if c and c[0] == corner:
                out.append(m)
            elif c:
                other.append(m)
    if other:
        NOTES['R2 step 2: guarded restoring move with another corner exists'] += 1
    if not out:
        GAPS['R2 step 2: no guarded restoring move'] += 1
    return [(m, 'R2.2', r_continuation(apply(pos, m))) for m in out]


def four_rank(pos, corner):
    """FR1-FR5 on a one-rank cage at `corner` (one-file cages use the transpose)."""
    wk, wr, bk = pos
    rook_t, king_t = final_targets(corner)
    c = cage(pos)

    def keeps_cage(m):
        after = apply(pos, m)
        c2 = cage(after)
        return c2 is not None and c2[0] == corner and one_line(after) in ('R', 'both')

    if wr != rook_t and c is not None:
        along = [m for m in rook_moves(pos) if m[2][1] == wr[1] and guarded(m[2], wk)]
        # FR1: move onto the final rook target, keeping the one-line cage and corner.
        reach = [m for m in along if m[2] == rook_t and keeps_cage(m)]
        if reach:
            return [(m, 1, 'F') for m in reach]
        # FR2: towards Black, before the final rook target, nearest it.
        d = sign(bk[0] - wr[0])
        if sign(rook_t[0] - wr[0]) != d:
            NOTES['FR2: final rook target lies behind the rook'] += 1
        else:
            before = [m for m in along if sign(m[2][0] - wr[0]) == d
                      and abs(m[2][0] - wr[0]) < abs(rook_t[0] - wr[0]) and keeps_cage(m)]
            if before:
                nearest = min(abs(rook_t[0] - m[2][0]) for m in before)
                return [(m, 2, 'F') for m in before if abs(rook_t[0] - m[2][0]) == nearest]
    if wr == rook_t:  # FR3
        out = [m for m in king_moves(pos) if m[2] == king_t]
        if out:
            return [(m, 3, 'P5') for m in out]
    if wk[0] == bk[0] and abs(wk[1] - bk[1]) == 2:  # FR4
        out = [m for m in king_moves(pos) if m[2][0] == wr[0] and guarded(wr, m[2])]
        if out:
            return [(m, 4, 'F') for m in out]
    if c is None:
        GAPS['FR5: no cage to stay outside'] += 1
        return []
    out = [m for m in king_moves(pos) if guarded(wr, m[2]) and not in_block(m[2], c)]
    if out:  # FR5
        best = min(cheb(m[2], king_t) for m in out)
        return [(m, 5, 'F') for m in out if cheb(m[2], king_t) == best]
    return []


def five_rank(pos, corner, only_m1=False):
    wk, wr, bk = pos
    sx = 1 if corner[0] == 0 else -1
    sy = 1 if corner[1] == 0 else -1
    out = []
    if bk == corner:  # MR1
        out = [(m, 1, 'done') for m in rook_moves(pos) if m[2] == (wr[0], bk[1])]
    elif not only_m1 and bk == (corner[0] + sx, corner[1]):  # MR2
        out = [(m, 2, 'MR1') for m in rook_moves(pos) if m[2] == (wr[0], wr[1] + sy)]
    if not out:
        GAPS['phase five: no move' + (' (MR1 after MR2)' if only_m1 else '')] += 1
    return out


def phase_four(pos, axis, corner):
    view, c = (pos, corner) if axis == 'R' else (tpos(pos), tr(corner))
    out = four_rank(view, c)
    conv = (lambda m: m) if axis == 'R' else tmove
    prefix = 'FR' if axis == 'R' else 'FF'
    res = []
    for m, n, nxt in out:
        memory = ('F', axis, corner) if nxt == 'F' else ('proceed', 5, axis, corner)
        res.append((conv(m), f'{prefix}{n}', memory))
    return res


def phase_five(pos, axis, corner, only_m1=False):
    view, c = (pos, corner) if axis == 'R' else (tpos(pos), tr(corner))
    out = five_rank(view, c, only_m1)
    conv = (lambda m: m) if axis == 'R' else tmove
    prefix = 'MR' if axis == 'R' else 'MF'
    return [(conv(m), f'{prefix}{n}', ('done',) if nxt == 'done' else ('M1', axis, corner))
            for m, n, nxt in out]


def determine_targets(pos):
    kind = one_line(pos)
    if not connected(pos) or kind is None:
        GAPS['phase four entered without connected pieces and a one-line cage'] += 1
        return None
    if kind == 'both':
        GAPS['phase four: cage is both a one-rank and a one-file cage'] += 1
        return None
    return kind, cage(pos)[0]


def proceed(pos, phase, axis=None, corner=None):
    """Enter `phase` if its entry condition holds, otherwise the next one."""
    if phase <= 1 and not connected(pos):
        return phase_one(pos)
    if phase <= 2 and cage(pos) is None:
        return phase_two(pos)
    if phase <= 3 and one_line(pos) is None:
        return phase_three(pos)
    if phase <= 4:
        targets = determine_targets(pos)
        if targets is None:
            return []
        axis, corner = targets
        if not is_final_cage(pos, axis, corner):
            return phase_four(pos, axis, corner)
    if is_final_cage(pos, axis, corner):
        return phase_five(pos, axis, corner)
    GAPS[f'no phase entered (from phase {phase})'] += 1
    return []


def candidates(pos, memory):
    kind = memory[0]
    if kind == 'start':  # no phase zero since 2026-10-27
        return proceed(pos, 1)
    if kind == 'task':
        moves = corner_mate_moves(pos, memory[1])
        if not moves:
            GAPS['explicit mating task: no prescribed move'] += 1
            return []
        return [(m, 'Quick', ('task', memory[1] - 1)) for m in moves]
    if kind == 'proceed':
        return proceed(pos, *memory[1:])
    if kind == 'C1':
        return phase_one(pos)
    if kind == 'B4 after':
        return proceed(pos, 3) if cage(pos) else phase_two(pos)
    if kind == 'R1':
        return phase_three(pos)
    if kind == 'R2 rook':
        return r2_rook(pos, memory[1])
    if kind == 'F':
        return phase_four(pos, memory[1], memory[2])
    if kind == 'M1':
        return phase_five(pos, memory[1], memory[2], only_m1=True)
    raise ValueError(memory)
