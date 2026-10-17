"""Document model of the half-board corner finish and local queen rules.

Uses python-chess legality and the retained ordinary geometric candidates.
No general stalemate exclusion or production-controller call is used.
This is implementation alignment, not an isolated publication review.
"""
import re

import chess

from kqk_half_build_check import corner, empty_edge
from kqk_half_no_quick_check import corner_opposition
from kqk_half_no_stalemate_check import ordinary_candidates
from kqk_half_startup_check import board_at, cages


def knight(a, b):
    return sorted((abs(a % 8 - b % 8), abs(a // 8 - b // 8))) == [1, 2]


def corner_knight(q, b):
    return corner(b) and knight(q, b)


def initial(k, q, b):
    axes = dict(cages(k, q, b))
    return (next(iter(axes)) if len(axes) == 1 else None,
            'Start' if corner_opposition(k, b) or corner_knight(q, b) else 'Ordinary')


def memory(text):
    match = re.fullmatch(r'QueenHalf\(Play \{ axis: (None|Some\((Rank|File)\)), phase: (.*) \}\)', text)
    assert match, text
    axis, phase = match[2].lower() if match[2] else None, match[3]
    if phase not in ('Start', 'Ordinary', 'AfterBuild'):
        detail = re.fullmatch(r'(CompleteCorner|Finish) \{ corner: (\d+), rank: (true|false) \}', phase)
        assert detail, phase
        phase = detail[1], int(detail[2]), detail[3] == 'true'
    return axis, phase


def at(c, x, y):
    return chess.square(c % 8 + (x if c % 8 == 0 else -x),
                        c // 8 + (y if c // 8 == 0 else -y))


def finish_geometry(c, rank):
    return at(c, 3 if rank else 1, 1 if rank else 3), at(c, 1 if rank else 2, 2 if rank else 1), at(c, 1, 1)


def outside(k, q, c):
    files = range(q % 8 + 1) if c % 8 == 0 else range(q % 8, 8)
    ranks = range(q // 8 + 1) if c // 8 == 0 else range(q // 8, 8)
    return k % 8 not in files or k // 8 not in ranks


def choices(k, q, b, held):
    """Set of (UCI, rule, next remembered state), preserving every tie."""
    axis, phase = held
    board = board_at(k, q, b, chess.WHITE)
    legal = list(board.legal_moves)

    def actions(moves, rule, next_axis=None, next_phase='Ordinary'):
        return {(m.uci(), rule, (next_axis, next_phase)) for m in moves}

    if phase == 'Start':
        if corner_opposition(k, b):
            mates = []
            for m in legal:
                board.push(m)
                if board.is_checkmate():
                    mates.append(m)
                board.pop()
            return actions(mates, 'Z1')
        assert corner_knight(q, b)
        rank = abs(q // 8 - b // 8) == 1
        post, _, _ = finish_geometry(b, rank)
        if post != k:
            move = chess.Move(q, post)
            assert move in legal
            return actions([move], 'Z2', next_phase=('Finish', b, rank))
        move = chess.Move(q, at(b, 2, 2))
        assert move in legal
        return actions([move], 'Z3', next_phase=('CompleteCorner', b, not rank))
    if isinstance(phase, tuple):
        name, c, rank = phase
        post, target, mate = finish_geometry(c, rank)
        if name == 'CompleteCorner':
            move = chess.Move(q, post)
            assert move in legal
            return actions([move], 'Z4', next_phase=('Finish', c, rank))
        assert name == 'Finish' and q == post
        if k == target:
            move = chess.Move(q, mate)
            assert move in legal
            return actions([move], 'Z6', next_phase=phase)
        candidates = [m for m in legal if m.from_square == k and outside(m.to_square, q, c)]
        minimum = min(chess.square_distance(m.to_square, target) for m in candidates)
        return actions([m for m in candidates if chess.square_distance(m.to_square, target) == minimum],
                       'Z5', next_phase=phase)

    axes = dict(cages(k, q, b))
    if not axes:
        assert axis is None
        queens = [m for m in legal if m.from_square == q]
        safe = [m for m in queens if not corner_knight(m.to_square, b)
                and not any(chess.square_distance(b, c) == 1 and knight(m.to_square, c)
                            for c in (0, 7, 56, 63))
                and (chess.square_distance(m.to_square, b) > 1 or chess.square_distance(m.to_square, k) == 1)]
        selected = set()
        for direction in ('rank', 'file'):
            depths = {m: dict(cages(k, m.to_square, b)).get(direction) for m in safe}
            minimum = min((d for d in depths.values() if d is not None), default=None)
            selected.update(m for m, d in depths.items() if d is not None and d == minimum)
        if selected:
            return actions(selected, 'B1', next_phase='AfterBuild')
        to_corner = corner(q) or empty_edge(q, k, b)
        return actions([m for m in queens if chess.square_distance(m.to_square, b) > 1
                        and (corner(m.to_square) if to_corner else empty_edge(m.to_square, k, b))],
                       ('B4' if corner(q) else 'B3') if to_corner else 'B2')

    result = set()
    for direction in ([axis] if axis else axes):
        for rule, candidates in ordinary_candidates(k, q, b, direction):
            if rule in ('FR3', 'FF3'):
                continue
            if rule in ('FR1', 'FF1'):
                candidates = [m for m in candidates if not corner_knight(m.to_square, b)]
                if candidates:
                    minimum = min(dict(cages(k, m.to_square, b))[direction] for m in candidates)
                    candidates = [m for m in candidates if dict(cages(k, m.to_square, b))[direction] == minimum]
            if rule in ('FR4', 'FF4'):
                prefix = rule[:2]
                special = any(
                    abs(b % 8 - c % 8) + abs(b // 8 - c // 8) == 1
                    and abs(q % 8 - c % 8) == abs(q // 8 - c // 8)
                    for c in (0, 7, 56, 63))
                rule = prefix + ('4' if special else '5')
                if special:
                    changed = []
                    for m in candidates:
                        d = m.to_square
                        if direction == 'rank':
                            d += 1 if d % 8 > b % 8 else -1
                        else:
                            d += 8 if d // 8 > b // 8 else -8
                        changed.append(chess.Move(q, d))
                    candidates = changed
            elif rule in ('FR5', 'FF5', 'FR6', 'FF6'):
                rule = rule[:2] + str(int(rule[2:]) + 1)
            if candidates:
                assert all(m in legal for m in candidates)
                result |= actions(candidates, rule, direction)
                break
    return result
