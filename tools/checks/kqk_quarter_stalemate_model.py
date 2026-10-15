"""Bounded quarter-board proposals with concrete, local stalemate geometry.

No production controller is changed or consulted. This module supplies reusable
candidate geometry, a two-line policy, and a proposed corner-start handover to
the existing written target-band finish. It is not a complete quarter method.
"""
import chess

from kqk_quarter_connection_check import board_at, cage, connected
from kqk_quarter_final_cage_check import dimensions, size
from kqk_quarter_two_line_check import geometry, interior
from kqk_model import band, expected, opposition


def knight(a, b):
    return sorted((abs(a % 8 - b % 8), abs(a // 8 - b // 8))) == [1, 2]


def edge(b):
    return b % 8 in (0, 7) or b // 8 in (0, 7)


def at(c, x, y):
    return chess.square(c % 8 + (x if c % 8 == 0 else -x),
                        c // 8 + (y if c // 8 == 0 else -y))


def cage_picture(k, q, b):
    """Two forbidden guarded-cage pictures; immediate mating cages are allowed."""
    if not cage(k, q, b):
        return None
    c = chess.square(0 if b % 8 < q % 8 else 7, 0 if b // 8 < q // 8 else 7)
    if not knight(q, c):
        return None
    if b == c:
        return 'corner_knight_stalemate'
    if abs(b % 8 - c % 8) + abs(b // 8 - c // 8) == 1 and abs(q % 8 - b % 8) == abs(q // 8 - b // 8) == 1:
        return 'check_forces_corner_trap'
    return None


def targets(q, b):
    return (q + (8 if b // 8 > q // 8 else -8), q + (1 if b % 8 > q % 8 else -1))


def forbidden_target(q, b, destination):
    """Proposed king prohibition, scoped to guarded two-line reduction."""
    return (min(dimensions(q, b)) == 2 and edge(b) and knight(q, b)
            and destination in targets(q, b))


def two_line_policy(state):
    """The retained queen-first proposal, replacing its global stalemate filter.

The existing minimum-three-interior-squares requirement is retained. This
does not claim that its full earlier/later phases have been defined or checked.
"""
    k, q, b, restore = state
    legal = [m for m in board_at(k, q, b).legal_moves
             if m.from_square != k or not forbidden_target(q, b, m.to_square)]
    if restore:
        return 'R2', [m for m in legal if m.from_square == q and cage(k, m.to_square, b)
                      and interior(m.to_square, b) > 2]
    queens = [m for m in legal if m.from_square == q and geometry(k, m.to_square, b)
              and (chess.square_distance(m.to_square, b) > 1 or connected(k, m.to_square))
              and (q % 8 - b % 8) * (m.to_square % 8 - b % 8) > 0
              and (q // 8 - b // 8) * (m.to_square // 8 - b // 8) > 0
              and interior(m.to_square, b) > 2]
    lines = [m for m in queens if min(dimensions(m.to_square, b)) == 1]
    final = [m for m in lines if interior(m.to_square, b) == 3]
    if final:
        return 'Final', final
    if lines:
        return 'OneLine', lines
    shrinks = [m for m in queens if connected(k, m.to_square) and size(m.to_square, b) < size(q, b)]
    if shrinks:
        minimum = min(size(m.to_square, b) for m in shrinks)
        return 'R1', [m for m in shrinks if size(m.to_square, b) == minimum]
    arrivals = [m for m in legal if m.from_square == k and m.to_square in targets(q, b)]
    if arrivals:
        return 'R3', arrivals
    return 'R5', [m for m in legal if m.from_square == k and connected(m.to_square, q)
                  and (m.to_square % 8 == k % 8 or m.to_square // 8 == k // 8)]


def corner_choices(state):
    """Corner preparation, then the written target-band/mate tail only.

State is (king, queen, black, continuation, remembered corner, rank post).
Return (rule, [(move, following continuation), ...]).
"""
    k, q, b, phase, c, rank = state
    board = board_at(k, q, b)
    legal = list(board.legal_moves)
    if phase == 'Start':
        if opposition(k, b):
            mates = []
            for move in legal:
                board.push(move)
                if board.is_checkmate():
                    mates.append((move, 'FinishEntry'))
                board.pop()
            return 'CornerMate', mates
        assert b == c and knight(q, b)
        post = at(c, 3 if rank else 1, 1 if rank else 3)
        if post == k:
            return 'BlockedShift', [(chess.Move(q, at(c, 2, 2)), 'OtherPost')]
        return 'QueenShift', [(chess.Move(q, post), 'FinishEntry')]
    if phase == 'OtherPost':
        post = at(c, 1 if rank else 3, 3 if rank else 1)
        return 'OtherPost', [(chess.Move(q, post), 'FinishEntry')]
    assert phase == 'FinishEntry'
    target = band(k, q, b)
    if target is None:
        # Only the eight direct-shift wall entries reach this branch.
        assert q == at(c, 3 if rank else 1, 1 if rank else 3)
        assert k == at(c, 3 if rank else 0, 0 if rank else 3)
        destination = at(c, 4 if rank else 0, 0 if rank else 4)
        return 'LeaveWall', [(chess.Move(k, destination), 'FinishEntry')]
    # Reuse the specified finish, never the cage-knight preparation/controller.
    rule, moves = expected(k, q, b, 'Mate' if k in target else 'ReachBand')
    assert rule in ('T1', 'T2', 'T3', 'M1')
    return rule, [(chess.Move.from_uci(uci), 'FinishEntry') for uci in moves]
