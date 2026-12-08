"""KRK half-board playing instructions as a model written from the document.

Written on 2026-12-05 from the instruction part of
docs/methods/krk-half-board-method.md alone: definitions, "How to follow the
instructions" and the playing instructions. Nothing here is taken from the
controller in src/krk/half.rs. The pairing check
tools/checks/krk_half_pairing_check.py walks this model beside the controller.

A position is (our king, rook, Black's king); a square is (file, rank) from 0.
`candidates(pos, memory)` returns every move the text permits as
(move, rule number, memory after Black's reply). The memory is what the text
asks a player to keep:

    ('start',)            before the first move of the game
    ('zero', kind, step)  inside 0.1 ('file') or 0.2 ('rank'), next step 2 or 3
    ('1.1',)              "continue with 1.1"
    ('phase two',)        "proceed to phase two", direction not yet chosen
    ('rank',), ('file',)  "continue with 2.R1" / "continue with 2.F1"
    ('after 2.5', axis)   after the check of 2.R5 / 2.F5, before Black's reply
                          has been looked at
    ('trap', axis)        inside the trap mate, step 2 comes next
    ('done',)             the text announces mate

File play is rank play on the transposed board, as the text states both in
the same words with rank and file exchanged.
"""
from krk_instruction_chess import (CORNERS, cheb, legal_starts, on_board, sign,
                                   tmove, tpos, white_moves)

__all__ = ['candidates', 'legal_starts', 'rank_cage', 'file_cage']


# ---- Definitions -----------------------------------------------------------

def opposition(wk, bk):
    """The kings share a rank or file with one square between them."""
    return (wk[0] == bk[0] and abs(wk[1] - bk[1]) == 2) or (wk[1] == bk[1] and abs(wk[0] - bk[0]) == 2)


def guarded(square, wk):
    return cheb(square, wk) == 1


def attacked(square, bk):
    return cheb(square, bk) == 1


def rank_cage(pos):
    """Depth of the rank cage, or None: the kings on opposite sides of the rook's rank."""
    wk, wr, bk = pos
    if (wk[1] - wr[1]) * (bk[1] - wr[1]) >= 0:
        return None
    return wr[1] + 1 if bk[1] < wr[1] else 8 - wr[1]


def file_cage(pos):
    return rank_cage(tpos(pos))


def rook_moves(pos):
    return [m for m in white_moves(*pos) if m[0] == 'R']


def king_moves(pos):
    return [m for m in white_moves(*pos) if m[0] == 'K']


def rook_to(pos, square):
    """The legal rook move to this square, as a list of none or one move."""
    return [m for m in rook_moves(pos) if m[2] == square]


def approach_square(pos):
    """King approach square for rank play, or None where it is not defined."""
    wk, wr, bk = pos
    if abs(bk[1] - wr[1]) != 1:
        return None
    rank = wr[1] - sign(bk[1] - wr[1])
    file = bk[0] + (1 if bk[0] <= 3 else -1)
    return (file, rank)


def towards(wk, square):
    """Step along the shared rank or file; if neither is shared, step diagonally."""
    return (wk[0] + sign(square[0] - wk[0]), wk[1] + sign(square[1] - wk[1]))


def far_edge_file(bk):
    """The edge file farthest from Black's king's file."""
    return 7 if bk[0] <= 3 else 0


# ---- Phase zero ------------------------------------------------------------

def zero_entry(pos):
    """'file' for 0.1, 'rank' for 0.2, None when phase zero is not entered."""
    wk, wr, bk = pos
    if bk not in CORNERS or not opposition(wk, bk):
        return None
    if wk[0] == bk[0] and abs(wr[0] - bk[0]) == 1:
        return 'file'
    if wk[1] == bk[1] and abs(wr[1] - bk[1]) == 1:
        return 'rank'
    return None


def zero_file(pos, step):
    """The three moves of 0.1; 0.2 is the same on the transposed board."""
    wk, wr, bk = pos
    if step == 1:
        target = (2 if wk[0] == 0 else 5, wr[1])
    elif step == 2:
        rank = wr[1] + sign(wr[1] - bk[1])
        if not 0 <= rank <= 7:
            rank = wr[1] - sign(wr[1] - bk[1])
        target = (wr[0], rank)
    else:
        target = (wr[0], bk[1])
    return rook_to(pos, target)


def phase_zero(pos, kind, step):
    label = ('0.1' if kind == 'file' else '0.2') + f'({step})'
    nxt = ('done',) if step == 3 else ('zero', kind, step + 1)
    if kind == 'file':
        return [(m, label, nxt) for m in zero_file(pos, step)]
    return [(tmove(m), label, nxt) for m in zero_file(tpos(pos), step)]


# ---- Phase one -------------------------------------------------------------

def phase_one(pos):
    wk, wr, bk = pos
    safe = [m for m in rook_moves(pos) if not attacked(m[2], bk) or guarded(m[2], wk)]
    # 1.1: the smallest rank cage or the smallest file cage such a move can make.
    made = []
    for cage in (rank_cage, file_cage):
        depths = {m: cage((wk, m[2], bk)) for m in safe}
        depths = {m: d for m, d in depths.items() if d is not None}
        if depths:
            least = min(depths.values())
            made += [m for m, d in depths.items() if d == least and m not in made]
    if made:
        return [(m, '1.1', ('phase two',)) for m in made]
    edge = lambda s: s[0] in (0, 7) or s[1] in (0, 7)
    unattacked = [m for m in rook_moves(pos) if not attacked(m[2], bk)]
    # 1.2: off the edge, to any edge square that Black's king does not attack.
    if not edge(wr):
        moves = [m for m in unattacked if edge(m[2])]
        if moves:
            return [(m, '1.2', ('1.1',)) for m in moves]
    corners = [m for m in unattacked if m[2] in CORNERS]
    # 1.3: not in a corner, to a corner; 1.4: to another corner.
    if wr not in CORNERS and corners:
        return [(m, '1.3', ('1.1',)) for m in corners]
    return [(m, '1.4', ('1.1',)) for m in corners]


# ---- Phase two, rank play --------------------------------------------------

def edge_or_inward(pos):
    """To the edge file farthest from Black's king's file, or one square inward."""
    wk, wr, bk = pos
    file = far_edge_file(bk)
    if wr[0] == file:
        file += 1 if file == 0 else -1
    return rook_to(pos, (file, wr[1]))


def rank_play(pos):
    wk, wr, bk = pos
    go_on = ('rank',)
    # 2.R1: tighten as much as possible on a square Black's king does not attack.
    depth = rank_cage(pos)
    if depth is not None:
        tighter = {}
        for m in rook_moves(pos):
            after = rank_cage((wk, m[2], bk))
            if m[2][0] == wr[0] and after is not None and after < depth and not attacked(m[2], bk):
                tighter[m] = after
        if tighter:
            return [(m, '2.R1', go_on) for m, d in tighter.items() if d == min(tighter.values())]
    far = rook_to(pos, (far_edge_file(bk), wr[1]))
    # 2.R2: Black's king a knight's move from the rook with one rank between them.
    if abs(bk[0] - wr[0]) == 1 and abs(bk[1] - wr[1]) == 2 and far:
        return [(m, '2.R2', go_on) for m in far]
    # 2.R3: Black's king attacks the rook.
    if attacked(wr, bk) and far:
        return [(m, '2.R3', go_on) for m in far]
    check = rook_to(pos, (wr[0], bk[1]))
    # 2.R4: the kings in opposition; a check on rank 1 or rank 8 is mate.
    if opposition(wk, bk) and check:
        return [(m, '2.R4', ('done',) if bk[1] in (0, 7) else go_on) for m in check]
    # 2.R5: three consecutive ranks with the rook on the middle one.
    consecutive = abs(wk[1] - wr[1]) == 1 and abs(bk[1] - wr[1]) == 1 and wk[1] != bk[1]
    wing = (wk[0] == 2 and bk[0] in (0, 1)) or (wk[0] == 5 and bk[0] in (6, 7))
    if consecutive and bk[1] not in (0, 7) and wing and check:
        return [(m, '2.R5', ('after 2.5', 'rank')) for m in check]
    # 2.R6: our king towards the king approach square, if it is elsewhere.
    square = approach_square(pos)
    if square is not None and on_board(*square) and wk != square:
        step = [m for m in king_moves(pos) if m[2] == towards(wk, square)]
        if step:
            return [(m, '2.R6', go_on) for m in step]
    # 2.R7: rook waiting move.
    return [(m, '2.R7', go_on) for m in edge_or_inward(pos)]


def trap_rank(pos, step):
    wk, wr, bk = pos
    if step == 1:
        return [(m, '2.R5(1)', ('trap', 'rank')) for m in edge_or_inward(pos)]
    return [(m, '2.R5(2)', ('done',)) for m in rook_to(pos, (bk[0], wr[1]))]


FILE_LABEL = {'2.R1': '2.F1', '2.R2': '2.F2', '2.R3': '2.F3', '2.R4': '2.F4', '2.R5': '2.F5',
              '2.R6': '2.F6', '2.R7': '2.F7', '2.R5(1)': '2.F5(1)', '2.R5(2)': '2.F5(2)'}
FILE_MEMORY = {('rank',): ('file',), ('after 2.5', 'rank'): ('after 2.5', 'file'),
               ('trap', 'rank'): ('trap', 'file'), ('done',): ('done',)}


def transposed(choices):
    return [(tmove(m), FILE_LABEL[label], FILE_MEMORY[nxt]) for m, label, nxt in choices]


def play(pos, axis):
    return rank_play(pos) if axis == 'rank' else transposed(rank_play(tpos(pos)))


def trap(pos, axis, step):
    return trap_rank(pos, step) if axis == 'rank' else transposed(trap_rank(tpos(pos), step))


def phase_two(pos):
    """Select rank or file before the first move of the phase."""
    rank, file = rank_cage(pos) is not None, file_cage(pos) is not None
    if rank and not file:
        return play(pos, 'rank')
    if file and not rank:
        return play(pos, 'file')
    if rank and file:
        return play(pos, 'rank') + play(pos, 'file')
    return []


# ---- The order of the phases -----------------------------------------------

def proceed_to_phase_one(pos):
    """Enter phase one only if there is no half cage; otherwise the next phase."""
    if rank_cage(pos) is None and file_cage(pos) is None:
        return phase_one(pos)
    return phase_two(pos)


def candidates(pos, memory):
    kind = memory[0]
    if kind == 'start':
        zero = zero_entry(pos)
        return phase_zero(pos, zero, 1) if zero else proceed_to_phase_one(pos)
    if kind == 'zero':
        return phase_zero(pos, memory[1], memory[2])
    if kind == '1.1':
        return phase_one(pos)
    if kind == 'phase two':
        return phase_two(pos)
    if kind in ('rank', 'file'):
        return play(pos, kind)
    if kind == 'after 2.5':
        axis = memory[1]
        still = rank_cage(pos) if axis == 'rank' else file_cage(pos)
        return play(pos, axis) if still is not None else trap(pos, axis, 1)
    if kind == 'trap':
        return trap(pos, memory[1], 2)
    raise ValueError(memory)
