"""KQK half-board: choose White's moves from the written rules.

Run:
  python kqk_half_board.py --fen "<FEN>"
  python kqk_half_board.py --fen "<FEN>" --state-file state.json

Every candidate from the first applicable rule is printed, including ties.
List order is not a preference. The state JSON is the memory to pass on the
next White turn, after Black's reply.

Interpretation notes that are not forced by a single sentence are recorded
in reading.md. This program does not add mate-seeking, stalemate avoidance,
or "do not hang the queen" beyond filters the instructions state.
"""

from __future__ import annotations

import argparse
import json
import sys
from dataclasses import asdict, dataclass

import chess


# --- geometry ---------------------------------------------------------------

RANK_PLAY = "rank"
FILE_PLAY = "file"

CORNER_NAMES = ("a8", "h8", "a1", "h1")


def file_of(sq: int) -> int:
    return chess.square_file(sq)


def rank_of(sq: int) -> int:
    return chess.square_rank(sq)


def king_distance(a: int, b: int) -> int:
    return max(abs(file_of(a) - file_of(b)), abs(rank_of(a) - rank_of(b)))


def is_knight_distance(a: int, b: int) -> bool:
    df = abs(file_of(a) - file_of(b))
    dr = abs(rank_of(a) - rank_of(b))
    return (df, dr) in ((1, 2), (2, 1))


def knight_neighbors(sq: int) -> set[int]:
    f, r = file_of(sq), rank_of(sq)
    found = set()
    for df, dr in ((1, 2), (2, 1), (-1, 2), (-2, 1), (1, -2), (2, -1), (-1, -2), (-2, -1)):
        nf, nr = f + df, r + dr
        if 0 <= nf <= 7 and 0 <= nr <= 7:
            found.add(chess.square(nf, nr))
    return found


def cage_coord(sq: int, axis: str) -> int:
    """Coordinate the cage measures: rank in rank play, file in file play."""
    return rank_of(sq) if axis == RANK_PLAY else file_of(sq)


def lateral_coord(sq: int, axis: str) -> int:
    return file_of(sq) if axis == RANK_PLAY else rank_of(sq)


def square_on(axis: str, cage: int, lateral: int) -> int:
    if axis == RANK_PLAY:
        return chess.square(lateral, cage)
    return chess.square(cage, lateral)


def separating_depth(white_c: int, black_c: int, queen_c: int) -> int | None:
    """Depth of the cage on one axis, or None if the queen's line does not separate the kings.

    Depth is the number of coordinates on Black's side of the queen, not counting
    the queen's coordinate. That is the distance from the queen out to the edge
    on Black's side (spec examples: queen rank 7 / black rank 8 -> 1; queen on
    the g-file / black on the h-file -> 1).
    """
    if (black_c - queen_c) * (white_c - queen_c) >= 0:
        return None
    if black_c > queen_c:
        return 7 - queen_c
    return queen_c


def rank_cage_depth(wk: int, bk: int, queen: int) -> int | None:
    return separating_depth(rank_of(wk), rank_of(bk), rank_of(queen))


def file_cage_depth(wk: int, bk: int, queen: int) -> int | None:
    return separating_depth(file_of(wk), file_of(bk), file_of(queen))


def opposition_on(wk: int, bk: int, axis: str) -> bool:
    """One square between the kings, aligned on the lateral axis.

    Rank play: they share a file. File play: they share a rank.
    """
    return lateral_coord(wk, axis) == lateral_coord(bk, axis) and abs(
        cage_coord(wk, axis) - cage_coord(bk, axis)
    ) == 2


def opposition_either(wk: int, bk: int) -> bool:
    return opposition_on(wk, bk, RANK_PLAY) or opposition_on(wk, bk, FILE_PLAY)


def shares_diagonal(a: int, b: int) -> bool:
    """True if a and b lie on one diagonal, including a == b."""
    return abs(file_of(a) - file_of(b)) == abs(rank_of(a) - rank_of(b))


# Squares on the board edge orthogonally adjacent to a corner, and that corner.
# "On the board edge next to a corner" — not the corner itself, not the
# diagonally inward square (that square is not on the edge).
EDGE_NEXT_TO_CORNER = {
    chess.parse_square(name): chess.parse_square(corner)
    for name, corner in (
        ("a7", "a8"),
        ("b8", "a8"),
        ("h7", "h8"),
        ("g8", "h8"),
        ("a2", "a1"),
        ("b1", "a1"),
        ("h2", "h1"),
        ("g1", "h1"),
    )
}


def farther_edge(coord: int) -> int:
    """0 or 7, whichever is farther from this file or rank index. Never tied."""
    return 0 if abs(coord - 0) > abs(coord - 7) else 7


# --- corner finish table (a8 prototype, rotated by reflection) --------------

@dataclass(frozen=True)
class LockSetup:
    origin: int  # queen square before Z2 (a knight-distance square)
    lock: int
    support: int
    z3: int  # queen square after the perpendicular Z3 step


def _reflect_file(sq: int) -> int:
    return chess.square(7 - file_of(sq), rank_of(sq))


def _reflect_rank(sq: int) -> int:
    return chess.square(file_of(sq), 7 - rank_of(sq))


def _z3_destination(origin: int, lock: int) -> int:
    """One square perpendicular to the Z2 step, away from the nearer edge on that axis.

    Z2 steps from `origin` to `lock` (one orthogonal step, away from the corner).
    The nearer edge is the nearer of the two edges the perpendicular step can
    leave. For the four corner prototypes those distances are 1 vs 6.
    """
    df = file_of(lock) - file_of(origin)
    dr = rank_of(lock) - rank_of(origin)
    if abs(df) + abs(dr) != 1:
        raise ValueError("Z2 step is not one orthogonal square")
    f, r = file_of(origin), rank_of(origin)
    if df != 0:
        # Z2 is along the rank; Z3 steps along the file, away from the nearer rank-edge.
        dist_rank8 = 7 - r
        dist_rank1 = r
        if dist_rank8 == dist_rank1:
            raise ValueError("nearer rank edge is tied")
        step = -1 if dist_rank8 < dist_rank1 else 1
        return chess.square(f, r + step)
    dist_a = f
    dist_h = 7 - f
    if dist_a == dist_h:
        raise ValueError("nearer file edge is tied")
    step = 1 if dist_a < dist_h else -1
    return chess.square(f + step, r)


def _build_corners() -> dict[str, dict]:
    # a8 examples: Qc7->d7 (support b6) and Qb6->b5 (support c7); mate b7.
    proto_origin = (chess.parse_square("c7"), chess.parse_square("b6"))
    proto_lock = (chess.parse_square("d7"), chess.parse_square("b5"))
    proto_support = (chess.parse_square("b6"), chess.parse_square("c7"))
    proto_mate = chess.parse_square("b7")
    transforms = {
        "a8": lambda sq: sq,
        "h8": _reflect_file,
        "a1": _reflect_rank,
        "h1": lambda sq: _reflect_file(_reflect_rank(sq)),
    }
    corners = {}
    for name, transform in transforms.items():
        setups = []
        for origin, lock, support in zip(proto_origin, proto_lock, proto_support):
            o, lk, sp = transform(origin), transform(lock), transform(support)
            setups.append(LockSetup(origin=o, lock=lk, support=sp, z3=_z3_destination(o, lk)))
        corners[name] = {
            "square": transform(chess.parse_square("a8")),
            "setups": tuple(setups),
            "mate": transform(proto_mate),
        }
    return corners


CORNERS = _build_corners()
CORNER_SQUARES = {data["square"]: name for name, data in CORNERS.items()}


def corner_name_of_square(sq: int) -> str | None:
    return CORNER_SQUARES.get(sq)


# --- position helpers -------------------------------------------------------

class PositionError(ValueError):
    pass


def piece_square(board: chess.Board, color: chess.Color, kind: chess.PieceType) -> int:
    sq = board.king(color) if kind == chess.KING else None
    if kind == chess.KING:
        if sq is None:
            raise PositionError(f"missing {chess.COLOR_NAMES[color]} king")
        return sq
    found = list(board.pieces(kind, color))
    if len(found) != 1:
        raise PositionError(f"expected one {chess.COLOR_NAMES[color]} {chess.piece_symbol(kind)}")
    return found[0]


def require_kqk(board: chess.Board) -> tuple[int, int, int]:
    if board.turn != chess.WHITE:
        raise PositionError("White is to move")
    occupied = list(board.piece_map().items())
    if len(occupied) != 3:
        raise PositionError("position must contain only the white king, white queen, and black king")
    wk = piece_square(board, chess.WHITE, chess.KING)
    wq = piece_square(board, chess.WHITE, chess.QUEEN)
    bk = piece_square(board, chess.BLACK, chess.KING)
    # A legal position has the side not to move out of check, and the kings apart.
    # python-chess will otherwise offer a capture of the black king.
    if not board.is_valid():
        raise PositionError("position is not a legal chess position")
    return wk, wq, bk


def black_attacks(board: chess.Board, sq: int) -> bool:
    return board.is_attacked_by(chess.BLACK, sq)


def king_guards(wk: int, sq: int) -> bool:
    return king_distance(wk, sq) == 1


def legal_piece_moves(board: chess.Board, origin: int) -> list[chess.Move]:
    return [mv for mv in board.legal_moves if mv.from_square == origin]


def legal_to(board: chess.Board, origin: int, dest: int) -> chess.Move | None:
    move = chess.Move(origin, dest)
    if move in board.legal_moves:
        return move
    return None


def is_checkmate_move(board: chess.Board, move: chess.Move) -> bool:
    board.push(move)
    mate = board.is_checkmate()
    board.pop()
    return mate


def gives_check(board: chess.Board, move: chess.Move) -> bool:
    return board.gives_check(move)


def kings_on_coord_line(board: chess.Board, axis_is_rank: bool, index: int) -> bool:
    wk = board.king(chess.WHITE)
    bk = board.king(chess.BLACK)
    assert wk is not None and bk is not None
    if axis_is_rank:
        return rank_of(wk) == index or rank_of(bk) == index
    return file_of(wk) == index or file_of(bk) == index


def empty_edge_squares(board: chess.Board) -> set[int]:
    """Squares on rank 1, rank 8, the a-file, or the h-file, when that line holds neither king."""
    squares: set[int] = set()
    for index in (0, 7):
        if not kings_on_coord_line(board, True, index):
            for f in range(8):
                squares.add(chess.square(f, index))
        if not kings_on_coord_line(board, False, index):
            for r in range(8):
                squares.add(chess.square(index, r))
    return squares


def queen_on_empty_edge(board: chess.Board, queen: int) -> bool:
    return queen in empty_edge_squares(board)


def outside_corner_rectangle(sq: int, queen: int, corner: int) -> bool:
    """Beyond either queen line, on the side away from the corner.

    The rectangle runs from the queen's rank and file through the corner,
    including the queen's lines. "Either" is the ordinary or: crossing one
    line is enough. The support squares sit one step beyond exactly one line.
    """
    qf, qr = file_of(queen), rank_of(queen)
    cf, cr = file_of(corner), rank_of(corner)
    sf, sr = file_of(sq), rank_of(sq)
    beyond_file = (sf > qf) if cf < qf else (sf < qf) if cf > qf else False
    beyond_rank = (sr > qr) if cr < qr else (sr < qr) if cr > qr else False
    return beyond_file or beyond_rank


# --- memory and candidates --------------------------------------------------

@dataclass(frozen=True)
class Memory:
    """Facts the instructions tell a player to remember between Black's moves.

    next_rule is a rule id, PHASE2 (enter phase two if a cage exists), or
    AFTER_B2 (phase two if a cage exists after Black's reply, otherwise B1).
    None means the method is not in a named continuation: start at phase zero.
    """

    next_rule: str | None = None
    direction: str | None = None
    corner: str | None = None

def remember(
    memory: Memory,
    next_rule: str | None,
    direction: str | None = None,
    corner: str | None = None,
    *,
    set_direction: bool = False,
    set_corner: bool = False,
) -> Memory:
    return Memory(
        next_rule=next_rule,
        direction=direction if set_direction else memory.direction,
        corner=corner if set_corner else memory.corner,
    )


@dataclass(frozen=True)
class Candidate:
    rule: str
    uci: str
    san: str
    state: Memory
    checkmate: bool
    detail: str = ""
    claim: str = ""


def _candidate(
    board: chess.Board,
    move: chess.Move,
    rule: str,
    state: Memory,
    detail: str = "",
    claim: str = "",
) -> Candidate:
    return Candidate(
        rule=rule,
        uci=move.uci(),
        san=board.san(move),
        state=state,
        checkmate=is_checkmate_move(board, move),
        detail=detail,
        claim=claim,
    )


# --- phase zero -------------------------------------------------------------

def rule_z1(board: chess.Board, memory: Memory) -> list[Candidate]:
    wk, wq, bk = require_kqk(board)
    del wq
    if not opposition_either(wk, bk):
        return []
    found = []
    for move in board.legal_moves:
        if is_checkmate_move(board, move):
            found.append(
                _candidate(
                    board,
                    move,
                    "Z1",
                    remember(memory, None),
                    detail="opposition mate",
                )
            )
    found.sort(key=lambda c: c.uci)
    return found


def rule_z2(board: chess.Board, memory: Memory) -> list[Candidate]:
    if memory.corner is None:
        return []
    _, queen, _ = require_kqk(board)
    found = []
    for setup in CORNERS[memory.corner]["setups"]:
        if queen != setup.origin:
            continue
        if board.piece_at(setup.lock) is not None:
            continue
        move = legal_to(board, queen, setup.lock)
        if move is None:
            continue
        found.append(
            _candidate(
                board,
                move,
                "Z2",
                remember(memory, "Z5"),
                detail=f"to cage lock {chess.square_name(setup.lock)}",
            )
        )
    found.sort(key=lambda c: c.uci)
    return found


def rule_z3(board: chess.Board, memory: Memory) -> list[Candidate]:
    if memory.corner is None:
        return []
    wk, queen, _ = require_kqk(board)
    found = []
    for setup in CORNERS[memory.corner]["setups"]:
        if queen != setup.origin or wk != setup.lock:
            continue
        move = legal_to(board, queen, setup.z3)
        if move is None:
            continue
        found.append(
            _candidate(
                board,
                move,
                "Z3",
                remember(memory, "Z4"),
                detail=f"perpendicular to {chess.square_name(setup.z3)}; Z2 blocked on {chess.square_name(setup.lock)}",
            )
        )
    found.sort(key=lambda c: c.uci)
    return found


def rule_z4(board: chess.Board, memory: Memory) -> list[Candidate]:
    """Diagonal to the other cage lock after Z3.

    Which lock was blocked is read from the white king's square: Z3 left the
    king on Z2's destination, and Black's reply does not move that king.
    """
    if memory.corner is None:
        return []
    wk, queen, _ = require_kqk(board)
    setups = CORNERS[memory.corner]["setups"]
    found = []
    for index, setup in enumerate(setups):
        if wk != setup.lock or queen != setup.z3:
            continue
        other = setups[1 - index].lock
        df = abs(file_of(queen) - file_of(other))
        dr = abs(rank_of(queen) - rank_of(other))
        if df != dr or df == 0:
            continue
        move = legal_to(board, queen, other)
        if move is None:
            continue
        found.append(
            _candidate(
                board,
                move,
                "Z4",
                remember(memory, "Z5"),
                detail=f"to the other cage lock {chess.square_name(other)}",
            )
        )
    found.sort(key=lambda c: c.uci)
    return found


def rule_z6(board: chess.Board, memory: Memory, *, from_continuation: bool) -> list[Candidate]:
    """Move the queen from a cage lock to the mating square.

    Called on an explicit Z6 continuation even if the queen has left the lock
    (the named rule is followed). Called as a later rule in the phase only
    when the queen still stands on a cage lock. The king-on-support case is
    normally redirected here by Z5 before this rule is scanned.
    """
    if memory.corner is None:
        return []
    _, queen, _ = require_kqk(board)
    data = CORNERS[memory.corner]
    locks = {setup.lock for setup in data["setups"]}
    if queen not in locks and not from_continuation:
        return []
    move = legal_to(board, queen, data["mate"])
    if move is None:
        return []
    return [
        _candidate(
            board,
            move,
            "Z6",
            remember(memory, None),
            detail=f"queen to mating square {chess.square_name(data['mate'])}",
        )
    ]


def rule_z5(board: chess.Board, memory: Memory) -> list[Candidate]:
    if memory.corner is None:
        return []
    wk, queen, _ = require_kqk(board)
    data = CORNERS[memory.corner]
    setup = next((s for s in data["setups"] if s.lock == queen), None)
    if setup is None:
        return []
    if wk == setup.support:
        moved = rule_z6(board, memory, from_continuation=False)
        return [
            Candidate(
                rule="Z5->Z6",
                uci=c.uci,
                san=c.san,
                state=c.state,
                checkmate=c.checkmate,
                detail="king already on the support mating square; " + c.detail,
                claim=c.claim,
            )
            for c in moved
        ]

    corner = data["square"]
    pool: list[tuple[int, chess.Move]] = []
    for move in legal_piece_moves(board, wk):
        if not outside_corner_rectangle(move.to_square, queen, corner):
            continue
        pool.append((king_distance(move.to_square, setup.support), move))
    if not pool:
        return []
    best = min(dist for dist, _ in pool)
    found = []
    for dist, move in pool:
        if dist != best:
            continue
        arrived = move.to_square == setup.support
        found.append(
            _candidate(
                board,
                move,
                "Z5",
                remember(memory, "Z6" if arrived else "Z5"),
                detail=(
                    f"outside the corner rectangle, king distance {dist} "
                    f"to support {chess.square_name(setup.support)}"
                ),
            )
        )
    found.sort(key=lambda c: c.uci)
    return found


PHASE0_RULES = ("Z1", "Z2", "Z3", "Z4", "Z5", "Z6")


def scan_phase0(board: chess.Board, memory: Memory, start: str) -> list[Candidate]:
    order = {
        "Z1": lambda: rule_z1(board, memory),
        "Z2": lambda: rule_z2(board, memory),
        "Z3": lambda: rule_z3(board, memory),
        "Z4": lambda: rule_z4(board, memory),
        "Z5": lambda: rule_z5(board, memory),
        "Z6": lambda: rule_z6(board, memory, from_continuation=(start == "Z6")),
    }
    begun = False
    for name in PHASE0_RULES:
        if name == start:
            begun = True
        if not begun:
            continue
        found = order[name]()
        if found:
            return found
    return []


def phase0_entry(wk: int, queen: int, bk: int) -> bool:
    if corner_name_of_square(bk) is None:
        return False
    return opposition_either(wk, bk) or is_knight_distance(queen, bk)


# --- phase one --------------------------------------------------------------

def _nearest_corners(bk: int) -> list[int]:
    return [sq for sq in CORNER_SQUARES if king_distance(bk, sq) == 1]


def b1_excluded(bk: int) -> set[int]:
    if corner_name_of_square(bk) is not None:
        return knight_neighbors(bk)
    excluded: set[int] = set()
    for corner in _nearest_corners(bk):
        excluded |= knight_neighbors(corner)
    return excluded


def rule_b1(board: chess.Board, memory: Memory) -> list[Candidate]:
    wk, queen, bk = require_kqk(board)
    excluded = b1_excluded(bk)
    options: list[tuple[chess.Move, int | None, int | None]] = []
    for move in legal_piece_moves(board, queen):
        dest = move.to_square
        if dest in excluded:
            continue
        if black_attacks(board, dest) and not king_guards(wk, dest):
            continue
        rd = rank_cage_depth(wk, bk, dest)
        fd = file_cage_depth(wk, bk, dest)
        if rd is None and fd is None:
            continue
        options.append((move, rd, fd))
    if not options:
        return []

    rank_moves = [item for item in options if item[1] is not None]
    file_moves = [item for item in options if item[2] is not None]
    chosen: list[tuple[chess.Move, str]] = []
    if rank_moves and not file_moves:
        best = min(item[1] for item in rank_moves if item[1] is not None)
        chosen = [(mv, f"smallest rank cage, depth {rd}") for mv, rd, _ in rank_moves if rd == best]
    elif file_moves and not rank_moves:
        best = min(item[2] for item in file_moves if item[2] is not None)
        chosen = [(mv, f"smallest file cage, depth {fd}") for mv, _, fd in file_moves if fd == best]
    elif rank_moves and file_moves:
        rmin = min(item[1] for item in rank_moves if item[1] is not None)
        fmin = min(item[2] for item in file_moves if item[2] is not None)
        seen = set()
        for mv, rd, fd in options:
            reasons = []
            if rd is not None and rd == rmin:
                reasons.append(f"smallest rank cage, depth {rd}")
            if fd is not None and fd == fmin:
                reasons.append(f"smallest file cage, depth {fd}")
            if reasons and mv.uci() not in seen:
                seen.add(mv.uci())
                chosen.append((mv, "; ".join(reasons)))
    found = [
        _candidate(board, mv, "B1", remember(memory, "PHASE2"), detail=detail)
        for mv, detail in chosen
    ]
    found.sort(key=lambda c: c.uci)
    return found


def rule_b2(board: chess.Board, memory: Memory) -> list[Candidate]:
    _, queen, _ = require_kqk(board)
    if queen_on_empty_edge(board, queen) or corner_name_of_square(queen) is not None:
        return []
    edges = empty_edge_squares(board)
    found = []
    seen = set()
    for move in legal_piece_moves(board, queen):
        if move.to_square not in edges:
            continue
        if black_attacks(board, move.to_square):
            continue
        if move.uci() in seen:
            continue
        seen.add(move.uci())
        found.append(
            _candidate(
                board,
                move,
                "B2",
                remember(memory, "AFTER_B2"),
                detail=f"to empty edge {chess.square_name(move.to_square)}",
            )
        )
    found.sort(key=lambda c: c.uci)
    return found


def _corner_moves(board: chess.Board, queen: int, *, allow_current: bool) -> list[chess.Move]:
    found = []
    for sq in CORNER_SQUARES:
        if not allow_current and sq == queen:
            continue
        if sq == queen:
            continue
        if black_attacks(board, sq):
            continue
        move = legal_to(board, queen, sq)
        if move is not None:
            found.append(move)
    return found


def rule_b3(board: chess.Board, memory: Memory) -> list[Candidate]:
    _, queen, _ = require_kqk(board)
    if corner_name_of_square(queen) is not None:
        return []
    found = [
        _candidate(
            board,
            move,
            "B3",
            remember(memory, "B1"),
            detail=f"to corner {chess.square_name(move.to_square)}",
        )
        for move in _corner_moves(board, queen, allow_current=False)
    ]
    found.sort(key=lambda c: c.uci)
    return found


def rule_b4(board: chess.Board, memory: Memory) -> list[Candidate]:
    _, queen, _ = require_kqk(board)
    found = [
        _candidate(
            board,
            move,
            "B4",
            remember(memory, "B1"),
            detail=f"to corner {chess.square_name(move.to_square)}",
        )
        for move in _corner_moves(board, queen, allow_current=False)
    ]
    found.sort(key=lambda c: c.uci)
    return found


PHASE1_RULES = ("B1", "B2", "B3", "B4")


def scan_phase1(board: chess.Board, memory: Memory, start: str) -> list[Candidate]:
    order = {
        "B1": lambda: rule_b1(board, memory),
        "B2": lambda: rule_b2(board, memory),
        "B3": lambda: rule_b3(board, memory),
        "B4": lambda: rule_b4(board, memory),
    }
    begun = False
    for name in PHASE1_RULES:
        if name == start:
            begun = True
        if not begun:
            continue
        found = order[name]()
        if found:
            return found
    return []


# --- phase three (rank play and file play share one body) -------------------

def _prefix(via: str | None, rule: str) -> str:
    return f"{via}->{rule}" if via else rule


def rule_tighten(board: chess.Board, memory: Memory, axis: str) -> list[Candidate]:
    """FR1 / FF1. Smallest strictly tighter cage on unattacked squares."""
    wk, queen, bk = require_kqk(board)
    depth_fn = rank_cage_depth if axis == RANK_PLAY else file_cage_depth
    current = depth_fn(wk, bk, queen)
    if current is None:
        return []
    excluded = knight_neighbors(bk) if corner_name_of_square(bk) is not None else set()
    options: list[tuple[chess.Move, int]] = []
    for move in legal_piece_moves(board, queen):
        dest = move.to_square
        if dest in excluded:
            continue
        if black_attacks(board, dest):
            continue
        new_depth = depth_fn(wk, bk, dest)
        if new_depth is None or new_depth >= current:
            continue
        options.append((move, new_depth))
    if not options:
        return []
    best = min(depth for _, depth in options)
    rule = "FR1" if axis == RANK_PLAY else "FF1"
    nxt = rule
    found = [
        _candidate(
            board,
            move,
            rule,
            remember(memory, nxt, direction=axis, set_direction=True),
            detail=f"{axis} cage depth {depth}",
        )
        for move, depth in options
        if depth == best
    ]
    found.sort(key=lambda c: c.uci)
    return found


def rule_attacked_step(board: chess.Board, memory: Memory, axis: str) -> list[Candidate]:
    """FR2 / FF2. The one-step tightening square is attacked; slide to the far edge."""
    wk, queen, bk = require_kqk(board)
    depth_fn = rank_cage_depth if axis == RANK_PLAY else file_cage_depth
    current = depth_fn(wk, bk, queen)
    if current is None:
        return []
    queen_c = cage_coord(queen, axis)
    black_c = cage_coord(bk, axis)
    if black_c == queen_c:
        return []
    step = 1 if black_c > queen_c else -1
    probe_c = queen_c + step
    if not 0 <= probe_c <= 7:
        return []
    probe = square_on(axis, probe_c, lateral_coord(queen, axis))
    new_depth = depth_fn(wk, bk, probe)
    if new_depth is None or new_depth >= current:
        return []
    if not black_attacks(board, probe):
        return []
    end = farther_edge(lateral_coord(bk, axis))
    dest = square_on(axis, queen_c, end)
    move = legal_to(board, queen, dest)
    if move is None:
        return []
    rule = "FR2" if axis == RANK_PLAY else "FF2"
    nxt = "FR1" if axis == RANK_PLAY else "FF1"
    return [
        _candidate(
            board,
            move,
            rule,
            remember(memory, nxt, direction=axis, set_direction=True),
            detail=(
                f"{chess.square_name(probe)} would tighten to depth {new_depth} but is attacked; "
                f"slide to {chess.square_name(dest)}"
            ),
        )
    ]


def rule_special_check(board: chess.Board, memory: Memory, axis: str) -> list[Candidate]:
    wk, queen, bk = require_kqk(board)
    if not opposition_on(wk, bk, axis):
        return []
    corner = EDGE_NEXT_TO_CORNER.get(bk)
    if corner is None:
        return []
    if not shares_diagonal(queen, corner):
        return []
    black_c = cage_coord(bk, axis)
    black_l = lateral_coord(bk, axis)
    qf, qr = file_of(queen), rank_of(queen)
    found = []
    for df, dr in ((1, 1), (1, -1), (-1, 1), (-1, -1)):
        nf, nr = qf + df, qr + dr
        if not (0 <= nf <= 7 and 0 <= nr <= 7):
            continue
        dest = chess.square(nf, nr)
        if cage_coord(dest, axis) != black_c:
            continue
        old_dist = abs(lateral_coord(queen, axis) - black_l)
        new_dist = abs(lateral_coord(dest, axis) - black_l)
        if new_dist <= old_dist:
            continue
        move = legal_to(board, queen, dest)
        if move is None:
            continue
        rule = "FR4" if axis == RANK_PLAY else "FF4"
        nxt = "FR6" if axis == RANK_PLAY else "FF6"
        found.append(
            _candidate(
                board,
                move,
                rule,
                remember(memory, nxt, direction=axis, set_direction=True),
                detail=f"diagonal onto Black's {'rank' if axis == RANK_PLAY else 'file'} at {chess.square_name(dest)}",
            )
        )
    found.sort(key=lambda c: c.uci)
    return found


def rule_standard_check(board: chess.Board, memory: Memory, axis: str) -> list[Candidate]:
    wk, queen, bk = require_kqk(board)
    if not opposition_on(wk, bk, axis):
        return []
    if abs(cage_coord(queen, axis) - cage_coord(bk, axis)) != 1:
        return []
    dest = square_on(axis, cage_coord(bk, axis), lateral_coord(queen, axis))
    move = legal_to(board, queen, dest)
    if move is None or not gives_check(board, move):
        return []
    on_edge = cage_coord(dest, axis) in (0, 7)
    if axis == RANK_PLAY:
        rule, nxt = "FR5", None if on_edge else "FR6"
        claim = "rule states a check on rank 1 or rank 8 is mate" if on_edge else ""
    else:
        rule, nxt = "FF5", None if on_edge else "FF6"
        claim = "rule states a check on the a-file or h-file is mate" if on_edge else ""
    return [
        _candidate(
            board,
            move,
            rule,
            remember(memory, nxt, direction=axis, set_direction=True),
            detail=f"check on {chess.square_name(dest)}",
            claim=claim,
        )
    ]


def approach_square(wk: int, queen: int, bk: int, axis: str) -> int | None:
    """The king approach square, or None when no knight-move square matches.

    The square has to lie on the line next to the queen on White's side and be
    a knight's move from Black, in the stated direction. When Black is farther
    from that line than a knight can reach, the square does not exist.
    """
    queen_c = cage_coord(queen, axis)
    white_c = cage_coord(wk, axis)
    black_c = cage_coord(bk, axis)
    black_l = lateral_coord(bk, axis)
    if white_c < queen_c:
        approach_c = queen_c - 1
    elif white_c > queen_c:
        approach_c = queen_c + 1
    else:
        return None
    if not 0 <= approach_c <= 7:
        return None
    # Low half (a--d, or ranks 1--4): towards the high edge. High half: towards the low edge.
    direction = 1 if black_l <= 3 else -1
    gap = abs(approach_c - black_c)
    if gap == 2:
        target_l = black_l + direction
    elif gap == 1:
        target_l = black_l + 2 * direction
    else:
        return None
    if not 0 <= target_l <= 7:
        return None
    dest = square_on(axis, approach_c, target_l)
    if not is_knight_distance(dest, bk):
        return None
    return dest


def step_towards(origin: int, target: int, queen: int, axis: str) -> int | None:
    """One king step toward target, staying on White's side of the queen's cage line."""
    df = file_of(target) - file_of(origin)
    dr = rank_of(target) - rank_of(origin)
    if df == 0 and dr == 0:
        return None
    dest = chess.square(file_of(origin) + (0 if df == 0 else (1 if df > 0 else -1)),
                        rank_of(origin) + (0 if dr == 0 else (1 if dr > 0 else -1)))
    origin_c = cage_coord(origin, axis)
    dest_c = cage_coord(dest, axis)
    queen_c = cage_coord(queen, axis)
    if origin_c == queen_c:
        return None
    if (origin_c - queen_c) * (dest_c - queen_c) <= 0:
        return None
    return dest


def rule_king_approach(board: chess.Board, memory: Memory, axis: str) -> list[Candidate]:
    wk, queen, bk = require_kqk(board)
    target = approach_square(wk, queen, bk, axis)
    if target is None or wk == target:
        return []
    dest = step_towards(wk, target, queen, axis)
    if dest is None:
        return []
    move = legal_to(board, wk, dest)
    if move is None:
        return []
    rule = "FR6" if axis == RANK_PLAY else "FF6"
    nxt = "FR1" if axis == RANK_PLAY else "FF1"
    return [
        _candidate(
            board,
            move,
            rule,
            remember(memory, nxt, direction=axis, set_direction=True),
            detail=f"towards {chess.square_name(target)}",
        )
    ]


def rule_wait(board: chess.Board, memory: Memory, axis: str) -> list[Candidate]:
    _, queen, bk = require_kqk(board)
    queen_c = cage_coord(queen, axis)
    queen_l = lateral_coord(queen, axis)
    end = farther_edge(lateral_coord(bk, axis))
    if queen_l == end:
        inward = 1 if end == 0 else -1
        new_l = queen_l + inward
        how = "already on the far edge; one square inward"
    else:
        new_l = end
        how = "to the far edge"
    if not 0 <= new_l <= 7:
        return []
    dest = square_on(axis, queen_c, new_l)
    move = legal_to(board, queen, dest)
    if move is None:
        return []
    rule = "FR7" if axis == RANK_PLAY else "FF7"
    nxt = "FR1" if axis == RANK_PLAY else "FF1"
    return [
        _candidate(
            board,
            move,
            rule,
            remember(memory, nxt, direction=axis, set_direction=True),
            detail=f"{how} {chess.square_name(dest)}",
        )
    ]


PHASE3_ORDER = (
    ("1", rule_tighten),
    ("2", rule_attacked_step),
    ("4", rule_special_check),
    ("5", rule_standard_check),
    ("6", rule_king_approach),
    ("7", rule_wait),
)


def scan_phase3(
    board: chess.Board,
    memory: Memory,
    axis: str,
    start: str,
    via: str | None = None,
) -> list[Candidate]:
    prefix = "FR" if axis == RANK_PLAY else "FF"
    begun = False
    working = remember(memory, memory.next_rule, direction=axis, set_direction=True)
    for suffix, fn in PHASE3_ORDER:
        name = prefix + suffix
        if name == start:
            begun = True
        if not begun:
            continue
        found = fn(board, working, axis)
        if found:
            if via:
                found = [
                    Candidate(
                        rule=_prefix(via, c.rule),
                        uci=c.uci,
                        san=c.san,
                        state=c.state,
                        checkmate=c.checkmate,
                        detail=c.detail,
                        claim=c.claim,
                    )
                    for c in found
                ]
            return found
    return []


# --- phase two --------------------------------------------------------------

def has_rank_cage(board: chess.Board) -> bool:
    wk, queen, bk = require_kqk(board)
    return rank_cage_depth(wk, bk, queen) is not None


def has_file_cage(board: chess.Board) -> bool:
    wk, queen, bk = require_kqk(board)
    return file_cage_depth(wk, bk, queen) is not None


def phase_two(board: chess.Board, memory: Memory) -> list[Candidate]:
    """Choose rank play, file play, or either, then play phase three immediately."""
    rank = has_rank_cage(board)
    file = has_file_cage(board)
    if rank and not file:
        return scan_phase3(board, memory, RANK_PLAY, "FR1", via="S1")
    if file and not rank:
        return scan_phase3(board, memory, FILE_PLAY, "FF1", via="S2")
    if rank and file:
        # S3: either direction may be chosen. Both branches' moves are candidates.
        return scan_phase3(board, memory, RANK_PLAY, "FR1", via="S3") + scan_phase3(
            board, memory, FILE_PLAY, "FF1", via="S3"
        )
    return []


# --- entry ------------------------------------------------------------------

def select_moves(board: chess.Board, memory: Memory | None = None) -> list[Candidate]:
    """Return every candidate of the first applicable rule, with memory after that move."""
    memory = memory or Memory()
    wk, queen, bk = require_kqk(board)
    nxt = memory.next_rule

    if nxt is None:
        if phase0_entry(wk, queen, bk):
            corner = corner_name_of_square(bk)
            assert corner is not None
            entered = remember(memory, None, corner=corner, set_corner=True)
            return scan_phase0(board, entered, "Z1")
        if not has_rank_cage(board) and not has_file_cage(board):
            return scan_phase1(board, memory, "B1")
        return phase_two(board, memory)

    if nxt in PHASE0_RULES:
        return scan_phase0(board, memory, nxt)
    if nxt in PHASE1_RULES:
        return scan_phase1(board, memory, nxt)
    if nxt == "PHASE2":
        # Entry is rechecked when told to proceed to a phase.
        if has_rank_cage(board) or has_file_cage(board):
            return phase_two(board, memory)
        return []
    if nxt == "AFTER_B2":
        if has_rank_cage(board) or has_file_cage(board):
            return phase_two(board, memory)
        return scan_phase1(board, memory, "B1")
    if nxt.startswith("FR"):
        return scan_phase3(board, memory, RANK_PLAY, nxt)
    if nxt.startswith("FF"):
        return scan_phase3(board, memory, FILE_PLAY, nxt)
    raise PositionError(f"unknown continuation {nxt!r}")


def memory_from_json(text: str) -> Memory:
    data = json.loads(text)
    if not isinstance(data, dict):
        raise PositionError("state JSON must be an object")
    allowed = {"next_rule", "direction", "corner"}
    extra = set(data) - allowed
    if extra:
        raise PositionError(f"unknown state fields: {', '.join(sorted(extra))}")
    direction = data.get("direction")
    corner = data.get("corner")
    nxt = data.get("next_rule")
    if direction not in (None, RANK_PLAY, FILE_PLAY):
        raise PositionError("direction must be \"rank\", \"file\", or null")
    if corner not in (None, *CORNER_NAMES):
        raise PositionError("corner must be a8, h8, a1, h1, or null")
    if nxt is not None and not isinstance(nxt, str):
        raise PositionError("next_rule must be a string or null")
    return Memory(next_rule=nxt, direction=direction, corner=corner)


def format_candidates(board: chess.Board, memory: Memory, found: list[Candidate]) -> str:
    lines = [
        f"fen: {board.fen()}",
        "state: " + json.dumps(asdict(memory), separators=(",", ":")),
        "Any one candidate may be played. List order is not a preference.",
        f"candidates: {len(found)}",
    ]
    if not found:
        lines.append(
            "No rule supplied a move. No fallback was added where the instructions do not name one."
        )
        return "\n".join(lines)
    for index, cand in enumerate(found, start=1):
        lines.append(f"{index}. {cand.rule}  {cand.san}  {cand.uci}")
        if cand.detail:
            lines.append(f"   detail: {cand.detail}")
        if cand.claim:
            lines.append(f"   claim: {cand.claim}")
        lines.append(f"   checkmate: {'yes' if cand.checkmate else 'no'}")
        lines.append(
            "   state: " + json.dumps(asdict(cand.state), separators=(",", ":"))
        )
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="List KQK half-board candidate moves.")
    parser.add_argument("--fen", required=True, help="White-to-move KQK position")
    parser.add_argument("--state", help="Memory JSON from the previous White move")
    parser.add_argument("--state-file", help="File containing that JSON")
    args = parser.parse_args(argv)
    try:
        board = chess.Board(args.fen)
        if args.state and args.state_file:
            raise PositionError("pass only one of --state and --state-file")
        if args.state_file:
            with open(args.state_file, encoding="utf-8") as handle:
                memory = memory_from_json(handle.read())
        elif args.state:
            memory = memory_from_json(args.state)
        else:
            memory = Memory()
        found = select_moves(board, memory)
    except (PositionError, chess.InvalidFenError, json.JSONDecodeError, OSError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    print(format_candidates(board, memory, found))
    return 0


if __name__ == "__main__":
    sys.exit(main())
