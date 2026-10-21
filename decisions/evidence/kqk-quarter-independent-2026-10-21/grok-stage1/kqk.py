"""KQK quarter-board, from the supplied definitions only.

Run:
  py -3 kqk.py candidates "FEN"
  py -3 kqk.py candidates "FEN" --state-file state.json
  py -3 kqk.py play "FEN" --black flee
  py -3 kqk.py selfcheck

A fresh call starts at phase zero. Pass the printed state back after Black's
reply. The state is the original corner, if phase zero was entered, and the
continuation the last rule named. When a rule returns several moves, this
program lists every one. The play command's choice among them is the
lexicographically first UCI move, an arbitrary permitted candidate, not an
extra rule.
"""

from __future__ import annotations

import argparse
import json
import random
import sys
from collections import deque

FILES = "abcdefgh"
CORNERS = ((0, 7), (7, 7), (0, 0), (7, 0))  # a8 h8 a1 h1
CORNER_NAME = {(0, 7): "a8", (7, 7): "h8", (0, 0): "a1", (7, 0): "h1"}
INF = 99
DIRS = [(1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1)]
ORTH = [(1, 0), (-1, 0), (0, 1), (0, -1)]

PHASE_RULES = {
    0: ("Z1", "Z2", "Z3", "Z4"),
    1: ("B1", "B2", "B3"),
    2: ("A1",),
    3: ("R1", "R2", "R3", "R4"),
    4: ("L1", "L2", "L3"),
    5: ("M1", "M2"),
}
PHASE_WORD = ("zero", "one", "two", "three", "four", "five")


def sign(n: int) -> int:
    return (n > 0) - (n < 0)


def on_board(f: int, r: int) -> bool:
    return 0 <= f < 8 and 0 <= r < 8


def name(sq: tuple[int, int]) -> str:
    return FILES[sq[0]] + str(sq[1] + 1)


def parse_sq(text: str) -> tuple[int, int]:
    return (FILES.index(text[0]), int(text[1]) - 1)


def chebyshev(a: tuple[int, int], b: tuple[int, int]) -> int:
    return max(abs(a[0] - b[0]), abs(a[1] - b[1]))


def neighbours(sq: tuple[int, int]):
    f, r = sq
    for df, dr in DIRS:
        if on_board(f + df, r + dr):
            yield (f + df, r + dr)


def empty_state() -> dict:
    return {"original_corner": None, "next": None}


def with_updates(state: dict, **kwargs) -> dict:
    new = dict(state)
    new.update(kwargs)
    return new


class Position:
    def __init__(self, white, queen, black):
        self.white = white
        self.queen = queen
        self.black = black

    def fen(self) -> str:
        board = [["."] * 8 for _ in range(8)]
        board[self.black[1]][self.black[0]] = "k"
        board[self.queen[1]][self.queen[0]] = "Q"
        board[self.white[1]][self.white[0]] = "K"
        rows = []
        for r in range(7, -1, -1):
            empty = 0
            line = ""
            for f in range(8):
                ch = board[r][f]
                if ch == ".":
                    empty += 1
                else:
                    if empty:
                        line += str(empty)
                        empty = 0
                    line += ch
            if empty:
                line += str(empty)
            rows.append(line)
        return "/".join(rows) + " w - - 0 1"


class Move:
    def __init__(self, piece: str, frm: tuple[int, int], to: tuple[int, int]):
        self.piece = piece
        self.frm = frm
        self.to = to

    @property
    def uci(self) -> str:
        return name(self.frm) + name(self.to)


class Cage:
    def __init__(self, corner, queen, squares):
        self.corner = corner
        self.queen = queen
        self.squares = squares
        self.width = abs(queen[0] - corner[0]) + 1
        self.height = abs(queen[1] - corner[1]) + 1

    @property
    def size(self) -> int:
        return self.width * self.height

    @property
    def interior_files(self) -> int:
        return self.width - 1

    @property
    def interior_ranks(self) -> int:
        return self.height - 1

    @property
    def interior_size(self) -> int:
        return self.interior_files * self.interior_ranks

    @property
    def one_line(self) -> bool:
        return self.interior_files == 1 or self.interior_ranks == 1

    def interior_squares(self):
        qf, qr = self.queen
        return {s for s in self.squares if s[0] != qf and s[1] != qr}


class Final:
    def __init__(self, cage: Cage, support, mate):
        self.cage = cage
        self.support = support
        self.mate = mate
        self.lock = cage.queen


class Candidate:
    def __init__(self, move: Move, rule: str, state: dict, detail: str):
        self.move = move
        self.rule = rule
        self.state = state
        self.detail = detail

    @property
    def uci(self) -> str:
        return self.move.uci


class Decision:
    def __init__(self, candidates, trace):
        self.candidates = candidates
        self.trace = trace


def parse_fen(fen: str) -> tuple[Position, str]:
    parts = fen.split()
    if not parts:
        raise ValueError("empty FEN")
    ranks = parts[0].split("/")
    if len(ranks) != 8:
        raise ValueError("FEN board must have 8 ranks")
    side = parts[1] if len(parts) > 1 else "w"
    white = queen = black = None
    extras = []
    for r_i, rank in enumerate(ranks):
        rank_index = 7 - r_i
        f = 0
        for ch in rank:
            if ch.isdigit():
                f += int(ch)
                continue
            if not on_board(f, rank_index):
                raise ValueError("FEN rank overflows")
            sq = (f, rank_index)
            if ch == "K":
                white = sq
            elif ch == "Q":
                queen = sq
            elif ch == "k":
                black = sq
            else:
                extras.append(ch)
            f += 1
        if f != 8:
            raise ValueError("FEN rank does not fill 8 files")
    if extras or white is None or queen is None or black is None:
        raise ValueError("position must contain one white king, one white queen, and one black king")
    if len({white, queen, black}) < 3:
        raise ValueError("pieces overlap")
    return Position(white, queen, black), side


def apply_move(pos: Position, move: Move) -> Position:
    if move.piece == "K":
        return Position(move.to, pos.queen, pos.black)
    return Position(pos.white, move.to, pos.black)


def queen_attacks(queen, target, blockers) -> bool:
    if queen == target:
        return False
    df = target[0] - queen[0]
    dr = target[1] - queen[1]
    if df != 0 and dr != 0 and abs(df) != abs(dr):
        return False
    steps = max(abs(df), abs(dr))
    sf, sr = sign(df), sign(dr)
    f, r = queen
    for _ in range(1, steps):
        f += sf
        r += sr
        if (f, r) in blockers:
            return False
    return True


def ray_destinations(origin, blockers):
    found = []
    for sf, sr in DIRS:
        f, r = origin
        while True:
            f += sf
            r += sr
            if not on_board(f, r):
                break
            sq = (f, r)
            if sq in blockers:
                break
            found.append(sq)
    return found


def white_king_moves(pos: Position):
    moves = []
    for dest in neighbours(pos.white):
        if dest == pos.queen:
            continue
        if chebyshev(dest, pos.black) <= 1:
            continue
        moves.append(Move("K", pos.white, dest))
    return moves


def white_queen_moves(pos: Position):
    blockers = {pos.white, pos.black}
    return [Move("Q", pos.queen, dest) for dest in ray_destinations(pos.queen, blockers)]


def legal_white_moves(pos: Position):
    return white_king_moves(pos) + white_queen_moves(pos)


def black_destinations(pos: Position):
    dests = []
    for dest in neighbours(pos.black):
        if chebyshev(dest, pos.white) <= 1:
            continue
        if dest == pos.queen:
            dests.append(dest)
            continue
        if queen_attacks(pos.queen, dest, {pos.white}):
            continue
        dests.append(dest)
    return dests


def black_in_check(pos: Position) -> bool:
    return queen_attacks(pos.queen, pos.black, {pos.white})


def black_has_move(pos: Position) -> bool:
    return bool(black_destinations(pos))


def is_checkmate(pos: Position) -> bool:
    return black_in_check(pos) and not black_has_move(pos)


def is_stalemate(pos: Position) -> bool:
    return (not black_in_check(pos)) and not black_has_move(pos)


def apply_black(pos: Position, dest) -> Position:
    if dest == pos.queen:
        return None  # queen captured; the method no longer has a queen
    return Position(pos.white, pos.queen, dest)


def rectangle(a, b):
    files = range(min(a[0], b[0]), max(a[0], b[0]) + 1)
    ranks = range(min(a[1], b[1]), max(a[1], b[1]) + 1)
    return {(f, r) for f in files for r in ranks}


def find_cages(pos: Position):
    found = []
    for corner in CORNERS:
        squares = rectangle(pos.queen, corner)
        if pos.black not in squares:
            continue
        if pos.black[0] == pos.queen[0] or pos.black[1] == pos.queen[1]:
            continue
        if pos.white in squares:
            continue
        found.append(Cage(corner, pos.queen, squares))
    return found


def find_cage(pos: Position):
    cages = find_cages(pos)
    if len(cages) > 1:
        # The quadrant argument says this does not happen. Keep every cage
        # visible instead of dropping one quietly.
        raise RuntimeError("more than one cage: " + ", ".join(CORNER_NAME[c.corner] for c in cages))
    return cages[0] if cages else None


def queen_safe(pos: Position) -> bool:
    attacked = chebyshev(pos.black, pos.queen) == 1
    guarded = chebyshev(pos.white, pos.queen) == 1
    return (not attacked) or guarded


def finishing_squares(corner, queen):
    """Support square and mating square for a corner and a queen/lock square.

    Support is the inward knight-distance square from the corner that is not
    on the queen's rank or file. Mate is one diagonal step inward.
    """
    cf, cr = corner
    qf, qr = queen
    df = sign(qf - cf)
    dr = sign(qr - cr)
    if df == 0 or dr == 0:
        return None
    mate = (cf + df, cr + dr)
    knights = ((cf + 2 * df, cr + dr), (cf + df, cr + 2 * dr))
    support = [k for k in knights if on_board(*k) and k[0] != qf and k[1] != qr]
    if len(support) != 1 or not on_board(*mate):
        return None
    return support[0], mate


def final_info(pos: Position):
    cage = find_cage(pos)
    if cage is None or cage.interior_size <= 2 or not queen_safe(pos):
        return None
    unattacked = []
    for sq in cage.interior_squares():
        blockers = {pos.white}
        if pos.black != sq:
            blockers.add(pos.black)
        if not queen_attacks(pos.queen, sq, blockers):
            unattacked.append(sq)
    if len(unattacked) != 2:
        return None
    a, b = unattacked
    if abs(a[0] - b[0]) + abs(a[1] - b[1]) != 1:
        return None
    corners = [sq for sq in (a, b) if sq in CORNER_NAME]
    if len(corners) != 1 or corners[0] != cage.corner:
        return None
    ends = finishing_squares(cage.corner, pos.queen)
    if ends is None:
        return None
    support, mate = ends
    return Final(cage, support, mate)


def crosses(start, end, black) -> bool:
    """True when Black's rank or file lies strictly between the endpoints."""
    file_cross = min(start[0], end[0]) < black[0] < max(start[0], end[0])
    rank_cross = min(start[1], end[1]) < black[1] < max(start[1], end[1])
    return file_cross or rank_cross


def reaches_line(dest, black) -> bool:
    return dest[0] == black[0] or dest[1] == black[1]


def dest_safe(pos: Position, dest) -> bool:
    """Guarded by our king, or not attacked by Black."""
    attacked = chebyshev(pos.black, dest) == 1
    guarded = chebyshev(pos.white, dest) == 1
    return (not attacked) or guarded


def dest_unattacked(pos: Position, dest) -> bool:
    return chebyshev(pos.black, dest) > 1


def queen_move_to(pos: Position, dest):
    for mv in white_queen_moves(pos):
        if mv.to == dest:
            return mv
    return None


def square_empty(pos: Position, sq) -> bool:
    return sq != pos.white and sq != pos.queen and sq != pos.black


def corner_geometry(corner):
    """Phase-zero pictures and the two cage-lock squares of a corner.

    Inward directions point from the corner into the board. The queen's two
    knight-distance squares are the pictures in Z2/Z3. Each moves one step
    further inward, orthogonally, onto a lock square from the finishing table.
    """
    cf, cr = corner
    # a8 inward is +file, -rank. The corner's inward signs are away from its edges.
    df = 1 if cf == 0 else -1
    dr = 1 if cr == 0 else -1
    return {
        "corner": corner,
        "df": df,
        "dr": dr,
        "rank_queen": (cf + 2 * df, cr + dr),
        "file_queen": (cf + df, cr + 2 * dr),
        "rank_lock": (cf + 3 * df, cr + dr),
        "rank_edge": (cf + 3 * df, cr),
        "file_lock": (cf + df, cr + 3 * dr),
        "file_edge": (cf, cr + 3 * dr),
        "pivot": (cf + 2 * df, cr + 2 * dr),
    }


def in_opposition(a, b) -> bool:
    return (a[0] == b[0] and abs(a[1] - b[1]) == 2) or (a[1] == b[1] and abs(a[0] - b[0]) == 2)


def at_knight_distance(a, b) -> bool:
    df = abs(a[0] - b[0])
    dr = abs(a[1] - b[1])
    return (df, dr) in ((1, 2), (2, 1))


def route_distances(target, cage_squares):
    """Steps of a king route that stays outside the cage until it ends on target.

    Geometric, not filtered by check. Distance one is guarding the target
    from a neighbouring square outside the cage.
    """
    dist = {target: 0}
    queue = deque([target])
    while queue:
        sq = queue.popleft()
        for nxt in neighbours(sq):
            if nxt in dist:
                continue
            if nxt in cage_squares:
                continue
            dist[nxt] = dist[sq] + 1
            queue.append(nxt)
    return dist


def shrink_targets(cage: Cage):
    cf, cr = cage.corner
    qf, qr = cage.queen
    df = sign(cf - qf)
    dr = sign(cr - qr)
    targets = []
    if cage.interior_files > 1 and df != 0:
        targets.append((qf + df, qr))
    if cage.interior_ranks > 1 and dr != 0:
        targets.append((qf, qr + dr))
    return targets


def lock_squares(cage: Cage):
    """Lock squares of a one-line cage.

    A cage with one interior rank uses the rank-type lock. A cage with one
    interior file uses the file-type lock. A 2x2 cage has both, and both are
    returned. That is a chosen reading of an otherwise singular 'the cage
    lock square'.
    """
    cf, cr = cage.corner
    df = sign(cage.queen[0] - cf)
    dr = sign(cage.queen[1] - cr)
    locks = []
    if cage.height == 2:
        locks.append((cf + 3 * df, cr + dr))
    if cage.width == 2:
        locks.append((cf + df, cr + 3 * dr))
    return [lk for lk in locks if on_board(*lk)]


def outside_king_moves(pos: Position, cage: Cage):
    return [mv for mv in white_king_moves(pos) if mv.to not in cage.squares]


def pack(moves, rule, state, detail_of):
    state = with_updates(state)
    out = []
    seen = set()
    for mv in moves:
        if mv.uci in seen:
            continue
        seen.add(mv.uci)
        out.append(Candidate(mv, rule, state, detail_of(mv)))
    out.sort(key=lambda c: c.uci)
    return out


def rule_Z1(pos: Position, state: dict):
    if not in_opposition(pos.white, pos.black):
        return []
    mates = []
    for mv in legal_white_moves(pos):
        after = apply_move(pos, mv)
        if is_checkmate(after):
            mates.append(mv)
    st = with_updates(state, next=None)

    def detail(mv: Move):
        return f"kings in opposition; {mv.uci} is checkmate"

    return pack(mates, "Z1", st, detail)


def rule_Z2(pos: Position, state: dict):
    corner = parse_sq(state["original_corner"])
    g = corner_geometry(corner)
    dest = None
    if pos.queen == g["rank_queen"] and square_empty(pos, g["rank_lock"]) and square_empty(pos, g["rank_edge"]):
        dest = g["rank_lock"]
        guard = g["rank_edge"]
    elif pos.queen == g["file_queen"] and square_empty(pos, g["file_lock"]) and square_empty(pos, g["file_edge"]):
        dest = g["file_lock"]
        guard = g["file_edge"]
    if dest is None:
        return []
    mv = queen_move_to(pos, dest)
    if mv is None:
        return []
    st = with_updates(state, next={"op": "scan", "phase": 5})
    detail = f"queen {name(pos.queen)}-{name(dest)}; {name(dest)} and {name(guard)} unoccupied"
    return pack([mv], "Z2", st, lambda m: detail)


def rule_Z3(pos: Position, state: dict):
    corner = parse_sq(state["original_corner"])
    g = corner_geometry(corner)
    fits = (
        pos.queen == g["rank_queen"] and pos.white in (g["rank_lock"], g["rank_edge"])
    ) or (
        pos.queen == g["file_queen"] and pos.white in (g["file_lock"], g["file_edge"])
    )
    if not fits:
        return []
    mv = queen_move_to(pos, g["pivot"])
    if mv is None:
        return []
    st = with_updates(state, next={"op": "rule", "rule": "Z4"})
    detail = (
        f"king on {name(pos.white)} blocks the lock picture; "
        f"queen {name(pos.queen)}-{name(g['pivot'])}"
    )
    return pack([mv], "Z3", st, lambda m: detail)


def rule_Z4(pos: Position, state: dict):
    if not state.get("original_corner"):
        return []
    corner = parse_sq(state["original_corner"])
    g = corner_geometry(corner)
    if pos.white in (g["rank_lock"], g["rank_edge"]):
        dest = g["file_lock"]
    elif pos.white in (g["file_lock"], g["file_edge"]):
        dest = g["rank_lock"]
    else:
        return []
    mv = queen_move_to(pos, dest)
    if mv is None:
        return []
    st = with_updates(state, next={"op": "scan", "phase": 5})
    detail = f"diagonal to the other cage lock {name(dest)}; remembered corner {state['original_corner']}"
    return pack([mv], "Z4", st, lambda m: detail)


def rule_B1(pos: Position, state: dict):
    moves = []
    sizes = {}
    for mv in white_queen_moves(pos):
        if not dest_safe(pos, mv.to):
            continue
        cage = find_cage(apply_move(pos, mv))
        if cage is None or cage.size == 6:
            continue
        moves.append(mv)
        sizes[mv.uci] = cage.size
    st = with_updates(state, next={"op": "scan", "phase": 2})
    return pack(moves, "B1", st, lambda m: f"builds a cage of {sizes[m.uci]} squares")


def on_empty_edge(pos: Position) -> bool:
    if pos.queen[1] in (0, 7):
        if pos.white[1] != pos.queen[1] and pos.black[1] != pos.queen[1]:
            return True
    if pos.queen[0] in (0, 7):
        if pos.white[0] != pos.queen[0] and pos.black[0] != pos.queen[0]:
            return True
    return False


def queen_in_corner(pos: Position) -> bool:
    return pos.queen in CORNER_NAME


def empty_edge_squares(pos: Position):
    squares = set()
    for rank in (0, 7):
        if pos.white[1] != rank and pos.black[1] != rank:
            squares.update((f, rank) for f in range(8))
    for file in (0, 7):
        if pos.white[0] != file and pos.black[0] != file:
            squares.update((file, r) for r in range(8))
    return squares


def rule_B2(pos: Position, state: dict):
    if on_empty_edge(pos) or queen_in_corner(pos):
        return []
    targets = empty_edge_squares(pos)
    moves = [mv for mv in white_queen_moves(pos) if mv.to in targets and dest_unattacked(pos, mv.to)]
    st = with_updates(state, next={"op": "after_B2"})
    return pack(moves, "B2", st, lambda m: f"to empty edge square {name(m.to)}")


def rule_B3(pos: Position, state: dict):
    moves = []
    for corner in CORNERS:
        mv = queen_move_to(pos, corner)
        if mv is not None and dest_unattacked(pos, corner):
            moves.append(mv)
    st = with_updates(state, next={"op": "rule", "rule": "B1"})
    return pack(moves, "B3", st, lambda m: f"to unattacked corner {name(m.to)}")


def shrink_options(pos: Position):
    cage = find_cage(pos)
    if cage is None:
        return []
    options = []
    for mv in white_queen_moves(pos):
        if crosses(pos.queen, mv.to, pos.black):
            continue
        if not dest_safe(pos, mv.to):
            continue
        new_cage = find_cage(apply_move(pos, mv))
        if new_cage is None or new_cage.size >= cage.size or new_cage.size == 6:
            continue
        options.append((mv, new_cage.size))
    return options


def rule_A1(pos: Position, state: dict):
    options = shrink_options(pos)
    if not options:
        return []
    best = min(size for _, size in options)
    moves = [mv for mv, size in options if size == best]
    st = with_updates(state, next={"op": "scan", "phase": 3})
    return pack(moves, "A1", st, lambda m: f"smallest cage, size {best}")


def one_square_queen_moves(pos: Position):
    return [mv for mv in white_queen_moves(pos) if chebyshev(pos.queen, mv.to) == 1]


def rule_R1(pos: Position, state: dict):
    options = []
    for mv in one_square_queen_moves(pos):
        if not dest_safe(pos, mv.to):
            continue
        cage = find_cage(apply_move(pos, mv))
        if cage is None or not cage.one_line or cage.size == 6:
            continue
        options.append((mv, cage.size))
    if not options:
        return []
    best = min(size for _, size in options)
    moves = [mv for mv, size in options if size == best]
    st = with_updates(state, next={"op": "after_R1"})
    return pack(moves, "R1", st, lambda m: f"one-line cage, size {best}")


def rule_R2(pos: Position, state: dict):
    q = pos.queen
    b = pos.black
    steps = []
    if b[0] != q[0]:
        steps.append((sign(b[0] - q[0]), 0))
    if b[1] != q[1]:
        steps.append((0, sign(b[1] - q[1])))
    moves = []
    for df, dr in steps:
        dest = (q[0] + df, q[1] + dr)
        if not on_board(*dest):
            continue
        mv = queen_move_to(pos, dest)
        if mv is None or not dest_safe(pos, dest):
            continue
        if crosses(q, dest, b) or reaches_line(dest, b):
            continue
        cage = find_cage(apply_move(pos, mv))
        if cage is not None and cage.size == 6:
            continue
        moves.append(mv)
    if not moves:
        return []
    st = with_updates(state, next={"op": "rule", "rule": "R1"})
    return pack(moves, "R2", st, lambda m: f"one square toward Black, {name(m.to)}")


def target_distance_maps(cage: Cage):
    targets = shrink_targets(cage)
    return targets, {t: route_distances(t, cage.squares) for t in targets}


def nearest_targets(pos: Position, cage: Cage):
    targets, maps = target_distance_maps(cage)
    if not targets:
        return None, [], maps
    scored = []
    for t in targets:
        scored.append((maps[t].get(pos.white, INF), t))
    best = min(d for d, _ in scored)
    chosen = [t for d, t in scored if d == best]
    return best, chosen, maps


def rule_R3(pos: Position, state: dict):
    cage = find_cage(pos)
    if cage is None:
        return []
    best, targets, maps = nearest_targets(pos, cage)
    if best is None or best <= 1:
        return []
    moves = []
    details = {}
    for mv in outside_king_moves(pos, cage):
        for t in targets:
            old = maps[t].get(pos.white, INF)
            new = maps[t].get(mv.to, INF)
            if new < old:
                moves.append(mv)
                details[mv.uci] = f"distance to {name(t)} falls from {old} to {new}"
                break
    if not moves:
        return []
    st = with_updates(state, next={"op": "rule", "rule": "R1"})
    return pack(moves, "R3", st, lambda m: details[m.uci])


def rule_R4(pos: Position, state: dict):
    cage = find_cage(pos)
    if cage is None:
        return []
    best, targets, maps = nearest_targets(pos, cage)
    if best != 1:
        return []
    moves = []
    details = {}
    for mv in outside_king_moves(pos, cage):
        kept = [t for t in targets if maps[t].get(mv.to) == 1]
        if kept:
            moves.append(mv)
            details[mv.uci] = "still guards " + ", ".join(name(t) for t in kept)
    if not moves:
        return []
    st = with_updates(state, next={"op": "rule", "rule": "R1"})
    return pack(moves, "R4", st, lambda m: details[m.uci])


def rule_L1(pos: Position, state: dict):
    cage = find_cage(pos)
    if cage is None:
        return []
    moves = []
    details = {}
    for lock in lock_squares(cage):
        if crosses(pos.queen, lock, pos.black):
            continue
        if not dest_safe(pos, lock):
            continue
        mv = queen_move_to(pos, lock)
        if mv is None:
            continue
        moves.append(mv)
        details[mv.uci] = f"to cage lock {name(lock)}"
    if not moves:
        return []
    st = with_updates(state, next={"op": "scan", "phase": 5})
    return pack(moves, "L1", st, lambda m: details[m.uci])


def rule_L2(pos: Position, state: dict):
    cage = find_cage(pos)
    if cage is None:
        return []
    per_lock = []
    for lock in lock_squares(cage):
        qualifying = []
        old = chebyshev(pos.queen, lock)
        for mv in white_queen_moves(pos):
            if mv.to[0] != pos.queen[0] and mv.to[1] != pos.queen[1]:
                continue  # rank or file only
            if crosses(pos.queen, mv.to, pos.black) or not dest_safe(pos, mv.to):
                continue
            new_d = chebyshev(mv.to, lock)
            if new_d >= old:
                continue
            new_cage = find_cage(apply_move(pos, mv))
            if new_cage is None or not new_cage.one_line or new_cage.size == 6:
                continue
            qualifying.append((new_d, mv))
        if not qualifying:
            continue
        best = min(d for d, _ in qualifying)
        for d, mv in qualifying:
            if d == best:
                per_lock.append((mv, lock, d))
    if not per_lock:
        return []
    moves = []
    details = {}
    for mv, lock, dist in per_lock:
        moves.append(mv)
        text = f"king distance to lock {name(lock)} becomes {dist}"
        details[mv.uci] = text if mv.uci not in details else details[mv.uci] + "; " + text
    st = with_updates(state, next={"op": "rule", "rule": "L1"})
    return pack(moves, "L2", st, lambda m: details[m.uci])


def approach_squares(pos: Position, cage: Cage, target, already_special: bool):
    dests = outside_king_moves(pos, cage)
    if not dests:
        return []
    if already_special and pos.white == target:
        return dests
    best = min(chebyshev(mv.to, target) for mv in dests)
    return [mv for mv in dests if chebyshev(mv.to, target) == best]


def rule_L3(pos: Position, state: dict):
    cage = find_cage(pos)
    if cage is None:
        return []
    moves = []
    details = {}
    for lock in lock_squares(cage):
        ends = finishing_squares(cage.corner, lock)
        if ends is None:
            continue
        support, _mate = ends
        chosen = approach_squares(pos, cage, support, already_special=True)
        for mv in chosen:
            moves.append(mv)
            if pos.white == support:
                text = f"already on support {name(support)}; step to {name(mv.to)}"
            else:
                text = f"king distance {chebyshev(mv.to, support)} to support {name(support)}"
            details[mv.uci] = text if mv.uci not in details else details[mv.uci] + "; " + text
    if not moves:
        return []
    st = with_updates(state, next={"op": "rule", "rule": "L1"})
    return pack(moves, "L3", st, lambda m: details[m.uci])


def rule_M1(pos: Position, state: dict):
    fin = final_info(pos)
    if fin is None or pos.white == fin.support:
        return []
    chosen = approach_squares(pos, fin.cage, fin.support, already_special=False)
    if not chosen:
        return []
    st = with_updates(state, next={"op": "rule", "rule": "M1"})

    def detail(mv: Move):
        return f"king distance {chebyshev(mv.to, fin.support)} to support {name(fin.support)}"

    return pack(chosen, "M1", st, detail)


def rule_M2(pos: Position, state: dict):
    fin = final_info(pos)
    if fin is None:
        return []
    mv = queen_move_to(pos, fin.mate)
    if mv is None:
        return []
    st = with_updates(state, next=None)
    detail = f"queen to mating square {name(fin.mate)}; the rule declares this mate"
    return pack([mv], "M2", st, lambda m: detail)


RULES = {
    "Z1": rule_Z1,
    "Z2": rule_Z2,
    "Z3": rule_Z3,
    "Z4": rule_Z4,
    "B1": rule_B1,
    "B2": rule_B2,
    "B3": rule_B3,
    "A1": rule_A1,
    "R1": rule_R1,
    "R2": rule_R2,
    "R3": rule_R3,
    "R4": rule_R4,
    "L1": rule_L1,
    "L2": rule_L2,
    "L3": rule_L3,
    "M1": rule_M1,
    "M2": rule_M2,
}


def entry(phase: int, pos: Position) -> tuple[bool, str]:
    if phase == 0:
        if pos.black not in CORNER_NAME:
            return False, "Black is not in a corner"
        opposed = in_opposition(pos.white, pos.black)
        knight = at_knight_distance(pos.queen, pos.black)
        if not (opposed or knight):
            return False, "Black is in a corner, but the kings are not in opposition and the queen is not at knight distance"
        return True, "corner picture"
    if phase == 1:
        if find_cage(pos) is None:
            return True, "no cage"
        return False, "a cage is present"
    if phase == 2:
        if find_cage(pos) is None:
            return False, "no cage"
        if shrink_options(pos):
            return True, "a smaller cage is available"
        return False, "no smaller cage within the rule"
    if phase == 3:
        cage = find_cage(pos)
        if cage is not None and cage.one_line:
            return False, "a one-line cage is present"
        return True, "there is no one-line cage"
    if phase == 4:
        cage = find_cage(pos)
        if cage is None or not cage.one_line:
            return False, "there is no one-line cage"
        if final_info(pos) is not None:
            return False, "the one-line cage is already final"
        return True, "one-line cage, not final"
    if phase == 5:
        if final_info(pos) is not None:
            return True, "final cage"
        return False, "no final cage"
    raise ValueError(phase)


def run_rules(pos: Position, state: dict, names, trace: list[str]) -> Decision | None:
    for rule in names:
        cands = RULES[rule](pos, state)
        if cands:
            trace.append(f"rule {rule}: {len(cands)} candidate(s)")
            return Decision(cands, trace)
        trace.append(f"rule {rule}: no candidate")
    return None


def scan_from(pos: Position, state: dict, start: int, trace: list[str]) -> Decision:
    for phase in range(start, 6):
        holds, reason = entry(phase, pos)
        if not holds:
            trace.append(f"skip phase {PHASE_WORD[phase]}: {reason}")
            continue
        trace.append(f"enter phase {PHASE_WORD[phase]}: {reason}")
        st = state
        if phase == 0:
            st = with_updates(state, original_corner=name(pos.black))
            trace.append(f"remember original corner {name(pos.black)}")
        found = run_rules(pos, st, PHASE_RULES[phase], trace)
        if found is not None:
            return found
        trace.append(
            f"phase {PHASE_WORD[phase]} entered but no rule supplied a move; "
            "the text does not say to leave the phase"
        )
        return Decision([], trace)
    trace.append("no later phase has an entry that holds")
    return Decision([], trace)


def resolve_continuation(pos: Position, state: dict, trace: list[str]) -> Decision:
    nxt = state.get("next")
    if not nxt:
        trace.append("start with phase zero")
        return scan_from(pos, state, 0, trace)
    op = nxt.get("op")
    if op == "scan":
        phase = nxt["phase"]
        trace.append(f"proceed to phase {PHASE_WORD[phase]}")
        return scan_from(pos, state, phase, trace)
    if op == "rule":
        rule = nxt["rule"]
        phase = next(p for p, rules in PHASE_RULES.items() if rule in rules)
        names = PHASE_RULES[phase]
        names = names[names.index(rule) :]
        trace.append(f"continue at {rule} without rechecking the phase entry")
        found = run_rules(pos, state, names, trace)
        if found is not None:
            return found
        trace.append(f"no candidate from {rule} onward")
        return Decision([], trace)
    if op == "after_B2":
        if find_cage(pos) is not None:
            trace.append("after B2, Black's reply left a cage: proceed to phase two")
            return scan_from(pos, state, 2, trace)
        trace.append("after B2, Black's reply left no cage: continue with B1")
        found = run_rules(pos, state, PHASE_RULES[1], trace)
        if found is not None:
            return found
        trace.append("no candidate from B1 onward")
        return Decision([], trace)
    if op == "after_R1":
        if final_info(pos) is not None:
            trace.append("after R1, Black's reply left a final cage: proceed to phase five")
            return scan_from(pos, state, 5, trace)
        trace.append("after R1, Black's reply left no final cage: proceed to phase four")
        return scan_from(pos, state, 4, trace)
    raise ValueError(f"unknown continuation {nxt}")


def select(pos: Position, state: dict | None = None) -> Decision:
    if state is None:
        state = empty_state()
    return resolve_continuation(pos, state, [])


def position_note(pos: Position) -> str:
    bits = [f"K{name(pos.white)} Q{name(pos.queen)} k{name(pos.black)}"]
    if black_in_check(pos):
        bits.append("Black is in check")
    cage = find_cage(pos)
    if cage is None:
        bits.append("no cage")
    else:
        kind = []
        if cage.size == 6:
            kind.append("forbidden size")
        if cage.one_line:
            kind.append("one-line")
        fin = final_info(pos)
        if fin is not None:
            kind.append(
                f"final lock {name(fin.lock)} support {name(fin.support)} mate {name(fin.mate)}"
            )
        label = ", ".join(kind) if kind else "open"
        bits.append(
            f"cage corner {CORNER_NAME[cage.corner]} size {cage.size} "
            f"interior {cage.interior_size} ({label})"
        )
    return "; ".join(bits)


def format_decision(pos: Position, decision: Decision) -> str:
    lines = [position_note(pos), "Trace:"]
    lines.extend("  " + line for line in decision.trace)
    if not decision.candidates:
        lines.append("Candidates: none")
        return "\n".join(lines)
    rule = decision.candidates[0].rule
    lines.append(f"Candidates under {rule}:")
    for cand in decision.candidates:
        lines.append(f"  {cand.uci}  {cand.detail}")
    lines.append("Next state: " + json.dumps(decision.candidates[0].state, sort_keys=True))
    return "\n".join(lines)


def parse_state(text: str) -> dict:
    data = json.loads(text)
    if not isinstance(data, dict):
        raise ValueError("state must be a JSON object")
    data.setdefault("original_corner", None)
    data.setdefault("next", None)
    return data


def choose_candidate(decision: Decision) -> Candidate | None:
    if not decision.candidates:
        return None
    return min(decision.candidates, key=lambda c: c.uci)


def black_move(pos: Position, policy: str, rng: random.Random):
    dests = black_destinations(pos)
    if not dests:
        return None

    def flee_key(dest):
        return (chebyshev(dest, pos.white), chebyshev(dest, pos.queen), name(dest))

    def run_key(dest):
        return (chebyshev(dest, pos.queen), chebyshev(dest, pos.white), name(dest))

    def corner_key(dest):
        near = min(chebyshev(dest, c) for c in CORNERS)
        return (near, -chebyshev(dest, pos.white), name(dest))

    if policy == "capture" and pos.queen in dests:
        return pos.queen
    if policy in ("flee", "capture"):
        return max(dests, key=flee_key)
    if policy == "run":
        return max(dests, key=run_key)
    if policy == "corner":
        return min(dests, key=corner_key)
    if policy == "random":
        return rng.choice(dests)
    raise ValueError(policy)


def play_game(pos: Position, policy: str, seed: int, max_white: int = 50):
    rng = random.Random(seed)
    state = empty_state()
    plies = []
    seen = {}
    for white_move_no in range(1, max_white + 1):
        key = (pos.white, pos.queen, pos.black, "w")
        seen[key] = seen.get(key, 0) + 1
        if seen[key] >= 3:
            return {"result": "repetition", "plies": plies, "white_moves": white_move_no - 1}
        if black_in_check(pos):
            return {"result": "illegal-black-in-check", "plies": plies, "white_moves": white_move_no - 1}
        decision = select(pos, state)
        chosen = choose_candidate(decision)
        if chosen is None:
            return {
                "result": "no-candidate",
                "plies": plies,
                "white_moves": white_move_no - 1,
                "trace": decision.trace,
                "fen": pos.fen(),
            }
        after = apply_move(pos, chosen.move)
        record = {
            "n": white_move_no,
            "fen": pos.fen(),
            "rule": chosen.rule,
            "uci": chosen.uci,
            "all": [c.uci for c in decision.candidates],
            "detail": chosen.detail,
        }
        plies.append(record)
        if is_checkmate(after):
            record["mate"] = True
            return {"result": "checkmate", "plies": plies, "white_moves": white_move_no}
        if is_stalemate(after):
            return {"result": "stalemate", "plies": plies, "white_moves": white_move_no, "fen": after.fen()}
        dest = black_move(after, policy, rng)
        if dest is None:
            if black_in_check(after):
                return {"result": "checkmate", "plies": plies, "white_moves": white_move_no}
            return {"result": "stalemate", "plies": plies, "white_moves": white_move_no}
        nxt = apply_black(after, dest)
        if nxt is None:
            record["queen_lost"] = name(dest)
            return {"result": "queen-captured", "plies": plies, "white_moves": white_move_no}
        state = chosen.state
        pos = nxt
    return {"result": "unfinished", "plies": plies, "white_moves": max_white, "fen": pos.fen()}


def expect(condition: bool, message: str, failures: list[str]):
    if not condition:
        failures.append(message)


def selfcheck() -> int:
    failures = []
    notes = []

    # Geometry matches the finishing table.
    table = {
        ("a8", "d7"): ("b6", "b7"),
        ("a8", "b5"): ("c7", "b7"),
        ("h8", "e7"): ("g6", "g7"),
        ("h8", "g5"): ("f7", "g7"),
        ("a1", "d2"): ("b3", "b2"),
        ("a1", "b4"): ("c2", "b2"),
        ("h1", "e2"): ("g3", "g2"),
        ("h1", "g4"): ("f2", "g2"),
    }
    for corner_name, group in (
        ("a8", ("d7", "b5")),
        ("h8", ("e7", "g5")),
        ("a1", ("d2", "b4")),
        ("h1", ("e2", "g4")),
    ):
        g = corner_geometry(parse_sq(corner_name))
        got = {name(g["rank_lock"]), name(g["file_lock"])}
        expect(got == set(group), f"locks for {corner_name}: {got}", failures)
    for (corner_name, lock_name), (support, mate) in table.items():
        ends = finishing_squares(parse_sq(corner_name), parse_sq(lock_name))
        expect(ends is not None, f"no finishing squares for {corner_name} {lock_name}", failures)
        if ends:
            expect(
                (name(ends[0]), name(ends[1])) == (support, mate),
                f"{corner_name} {lock_name} -> {ends}, expected {(support, mate)}",
                failures,
            )

    # Forbidden example: Ka8, Qc7, king outside, size 6.
    pos = Position(parse_sq("h1"), parse_sq("c7"), parse_sq("a8"))
    cage = find_cage(pos)
    expect(cage is not None and cage.size == 6, f"forbidden example size {None if cage is None else cage.size}", failures)

    # Route distance: cage a8-d4, target d5, king a1. Direct Chebyshev is 4;
    # the outside route enters from the e-file and takes 5.
    cage_squares = rectangle(parse_sq("d4"), parse_sq("a8"))
    dist = route_distances(parse_sq("d5"), cage_squares)
    expect(dist.get(parse_sq("a1")) == 5, f"route distance {dist.get(parse_sq('a1'))}", failures)
    expect(dist.get(parse_sq("e4")) == 1, "e4 should guard d5 from outside", failures)
    expect(chebyshev(parse_sq("a1"), parse_sq("d5")) == 4, "chebyshev control", failures)

    # Z2 examples.
    pos = Position(parse_sq("h1"), parse_sq("c7"), parse_sq("a8"))
    decision = select(pos)
    expect(
        [c.uci for c in decision.candidates] == ["c7d7"] and decision.candidates[0].rule == "Z2",
        f"Z2 Qc7: {[(c.rule, c.uci) for c in decision.candidates]}",
        failures,
    )
    pos = Position(parse_sq("h1"), parse_sq("b6"), parse_sq("a8"))
    decision = select(pos)
    expect(
        [c.uci for c in decision.candidates] == ["b6b5"] and decision.candidates[0].rule == "Z2",
        f"Z2 Qb6: {[(c.rule, c.uci) for c in decision.candidates]}",
        failures,
    )
    # King occupies the lock, so Z3, not Z2.
    pos = Position(parse_sq("d7"), parse_sq("c7"), parse_sq("a8"))
    decision = select(pos)
    expect(
        [c.uci for c in decision.candidates] == ["c7c6"] and decision.candidates[0].rule == "Z3",
        f"Z3 king d7: {[(c.rule, c.uci) for c in decision.candidates]}",
        failures,
    )
    pos = Position(parse_sq("a5"), parse_sq("b6"), parse_sq("a8"))
    decision = select(pos)
    expect(
        [c.uci for c in decision.candidates] == ["b6c6"] and decision.candidates[0].rule == "Z3",
        f"Z3 king a5: {[(c.rule, c.uci) for c in decision.candidates]}",
        failures,
    )
    # Symmetry: Kh1 picture, queen f2 goes to e2.
    pos = Position(parse_sq("a8"), parse_sq("f2"), parse_sq("h1"))
    decision = select(pos)
    expect(
        [c.uci for c in decision.candidates] == ["f2e2"] and decision.candidates[0].rule == "Z2",
        f"Z2 h1: {[(c.rule, c.uci) for c in decision.candidates]}",
        failures,
    )

    # Z4 is a continuation, using the remembered corner after Black leaves a8.
    pos = Position(parse_sq("d7"), parse_sq("c6"), parse_sq("a7"))
    state = {"original_corner": "a8", "next": {"op": "rule", "rule": "Z4"}}
    decision = select(pos, state)
    expect(
        [c.uci for c in decision.candidates] == ["c6b5"] and decision.candidates[0].rule == "Z4",
        f"Z4: {[(c.rule, c.uci) for c in decision.candidates]}",
        failures,
    )
    fresh = select(pos)
    expect(
        not fresh.candidates or fresh.candidates[0].rule != "Z4",
        "a fresh scan of the Z4 picture should not invent the continuation",
        failures,
    )
    pos = Position(parse_sq("a5"), parse_sq("c6"), parse_sq("b8"))
    state = {"original_corner": "a8", "next": {"op": "rule", "rule": "Z4"}}
    decision = select(pos, state)
    expect(
        [c.uci for c in decision.candidates] == ["c6d7"] and decision.candidates[0].rule == "Z4",
        f"Z4 other lock: {[(c.rule, c.uci) for c in decision.candidates]}",
        failures,
    )

    # Z1 returns every mate in one, and nothing else.
    pos = Position(parse_sq("c8"), parse_sq("b2"), parse_sq("a8"))
    decision = select(pos)
    mate_ucis = []
    for mv in legal_white_moves(pos):
        if is_checkmate(apply_move(pos, mv)):
            mate_ucis.append(mv.uci)
    mate_ucis.sort()
    expect(decision.candidates and decision.candidates[0].rule == "Z1", "Z1 rule", failures)
    expect([c.uci for c in decision.candidates] == mate_ucis, f"Z1 set { [c.uci for c in decision.candidates] } vs {mate_ucis}", failures)
    expect(len(mate_ucis) >= 2, "expected more than one mate in the Z1 picture", failures)

    # B1 excludes the six-square cages and still builds some other cage.
    pos = Position(parse_sq("h1"), parse_sq("a5"), parse_sq("a8"))
    decision = select(pos)
    ucis = [c.uci for c in decision.candidates]
    expect(decision.candidates and decision.candidates[0].rule == "B1", f"B1 rule {ucis[:5]}", failures)
    expect("a5b6" not in ucis and "a5c7" not in ucis, f"forbidden cages were offered: {ucis}", failures)
    expect("a5c5" in ucis, f"expected a5c5 among B1 moves, got {ucis}", failures)

    # Final cages are exactly the eight table rows, for some legal king placement.
    found_pairs = set()
    odd_finals = []
    for qf in range(8):
        for qr in range(8):
            queen = (qf, qr)
            for black in CORNERS:
                if black == queen:
                    continue
                for kf in range(8):
                    for kr in range(8):
                        white = (kf, kr)
                        if white in (queen, black) or chebyshev(white, black) <= 1:
                            continue
                        pos = Position(white, queen, black)
                        if black_in_check(pos):
                            continue
                        fin = final_info(pos)
                        if fin is None:
                            continue
                        pair = (CORNER_NAME[black], name(queen))
                        found_pairs.add(pair)
                        if not fin.cage.one_line:
                            odd_finals.append(pair)
    expect(found_pairs == set(table), f"final pairs {sorted(found_pairs)}", failures)
    expect(not odd_finals, f"final cage that is not one-line: {odd_finals}", failures)

    # King already on the support square.
    # Fresh scan: the mating move is also the smallest cage, so phase two's A1
    # is the first rule. Continuation into phase five uses M2 for the same move.
    mate_cases = []
    for (corner_name, lock_name), (support, mate) in table.items():
        black = parse_sq(corner_name)
        queen = parse_sq(lock_name)
        white = parse_sq(support)
        pos = Position(white, queen, black)
        mate_cases.append((pos, mate, corner_name))
        # Neighbour of the corner along the confined edge: the other of the two squares.
        # Rank-type lock is one rank in; neighbour is one file in. File-type is the reverse.
        cf, cr = black
        qf, qr = queen
        if abs(qr - cr) == 1:
            neighbour = (cf + sign(qf - cf), cr)
        else:
            neighbour = (cf, cr + sign(qr - cr))
        mate_cases.append((Position(white, queen, neighbour), mate, corner_name + " neighbour"))

    for pos, mate, label in mate_cases:
        decision = select(pos)
        expect(len(decision.candidates) == 1, f"{label} fresh count {[c.uci for c in decision.candidates]}", failures)
        if decision.candidates:
            cand = decision.candidates[0]
            after = apply_move(pos, cand.move)
            # Black on the corner: Q to the mating square also builds the 2x2 cage,
            # so phase two's A1 is first. Black on the neighbour: that move puts
            # Black on the queen's line and builds no cage, so phase five's M2 is first.
            expected_rule = "M2" if "neighbour" in label else "A1"
            expect(cand.rule == expected_rule, f"{label} fresh rule {cand.rule}", failures)
            expect(cand.move.to == parse_sq(mate) and is_checkmate(after), f"{label} fresh does not mate {cand.uci}", failures)
        guided = select(pos, {"original_corner": None, "next": {"op": "scan", "phase": 5}})
        expect(len(guided.candidates) == 1 and guided.candidates[0].rule == "M2", f"{label} guided {[(c.rule, c.uci) for c in guided.candidates]}", failures)
        if guided.candidates:
            after = apply_move(pos, guided.candidates[0].move)
            expect(is_checkmate(after), f"{label} M2 is not mate", failures)

    # Tied M1 approaches.
    pos = Position(parse_sq("c1"), parse_sq("d7"), parse_sq("a8"))
    decision = select(pos)
    expect(decision.candidates and decision.candidates[0].rule == "M1", f"M1 tie rule { [c.rule for c in decision.candidates] }", failures)
    expect([c.uci for c in decision.candidates] == ["c1b2", "c1c2", "c1d2"], f"M1 ties {[c.uci for c in decision.candidates]}", failures)

    # King already on the support square of a non-final one-line cage steps off.
    pos = Position(parse_sq("g3"), parse_sq("a2"), parse_sq("c1"))
    decision = select(pos)
    expect(
        [c.uci for c in decision.candidates] == ["g3f3", "g3f4", "g3g4", "g3h3", "g3h4"],
        f"L3 step-off {[c.uci for c in decision.candidates]}",
        failures,
    )
    expect(
        decision.candidates and all(c.rule == "L3" and c.detail.startswith("already on support g3") for c in decision.candidates),
        "L3 already-on detail",
        failures,
    )

    snapshots = {
        "8/8/7K/5k2/1Q6/8/8/8 w - - 0 1": ("B2", ["b4a3", "b4a4", "b4a5", "b4b1", "b4b8", "b4e1", "b4f8"]),
        "7K/8/6k1/8/8/8/8/5Q2 w - - 0 1": ("B3", ["f1a1", "f1h1"]),
        "1K6/4k3/2Q5/8/8/8/8/8 w - - 0 1": ("R4", ["b8b7"]),
    }
    for fen, (rule, ucis) in snapshots.items():
        pos, _side = parse_fen(fen)
        decision = select(pos)
        expect(
            [c.rule for c in decision.candidates] == [rule] * len(ucis) and [c.uci for c in decision.candidates] == ucis,
            f"snapshot {fen}: {[(c.rule, c.uci) for c in decision.candidates]}",
            failures,
        )

    # Every legal corner-and-opposition picture has a mate in one, so phase zero supplies Z1.
    opp_total = 0
    opp_stall = 0
    for corner in CORNERS:
        cf, cr = corner
        df = 1 if cf == 0 else -1
        dr = 1 if cr == 0 else -1
        for king in ((cf, cr + 2 * dr), (cf + 2 * df, cr)):
            for qf in range(8):
                for qr in range(8):
                    queen = (qf, qr)
                    if queen in (king, corner) or black_in_check(Position(king, queen, corner)):
                        continue
                    if at_knight_distance(queen, corner):
                        continue
                    opp_total += 1
                    decision = select(Position(king, queen, corner))
                    if not decision.candidates or decision.candidates[0].rule != "Z1":
                        opp_stall += 1
    expect(opp_stall == 0 and opp_total > 0, f"opposition pictures {opp_total} without Z1: {opp_stall}", failures)
    notes.append(f"legal corner-opposition pictures checked: {opp_total}, all supplied Z1")

    games = []
    starts = [
        Position(parse_sq("h1"), parse_sq("d7"), parse_sq("a8")),
        Position(parse_sq("e1"), parse_sq("d1"), parse_sq("a8")),
        Position(parse_sq("b1"), parse_sq("d4"), parse_sq("f7")),
        Position(parse_sq("g2"), parse_sq("g8"), parse_sq("a1")),
        Position(parse_sq("g3"), parse_sq("a2"), parse_sq("c1")),
        Position(parse_sq("a1"), parse_sq("b1"), parse_sq("e8")),
        Position(parse_sq("a1"), parse_sq("b1"), parse_sq("a8")),
        Position(parse_sq("b6"), parse_sq("f1"), parse_sq("a4")),
    ]
    rng = random.Random(11)
    squares = [(f, r) for f in range(8) for r in range(8)]
    while len(starts) < 16:
        white, queen, black = rng.sample(squares, 3)
        if chebyshev(white, black) <= 1:
            continue
        pos = Position(white, queen, black)
        if black_in_check(pos):
            continue
        starts.append(pos)
    policies = ("flee", "run", "corner", "capture", "random")
    for pos in starts:
        for policy in policies:
            seeds = (0, 1, 2) if policy == "random" else (0,)
            for seed in seeds:
                outcome = play_game(pos, policy, seed)
                games.append((pos.fen(), policy, seed, outcome))
                if outcome["result"] != "checkmate" or outcome["white_moves"] > 50:
                    failures.append(
                        f"game {pos.fen()} {policy} seed {seed}: {outcome['result']} "
                        f"in {outcome['white_moves']} white moves"
                    )

    print(f"definition checks failures: {len(failures)}")
    for item in failures:
        print("FAIL " + item)
    print("notes:")
    for item in notes:
        print("NOTE " + item)
    mates = [g for g in games if g[3]["result"] == "checkmate"]
    print(f"games {len(mates)}/{len(games)} checkmated within 50 white moves")
    if mates:
        worst = max(mates, key=lambda g: g[3]["white_moves"])
        print(f"longest mate: {worst[3]['white_moves']} white moves from {worst[0]} policy {worst[1]}")
    if failures:
        # Show one failing game's ply list, if any game failed.
        for fen, policy, seed, outcome in games:
            if outcome["result"] == "checkmate" and outcome["white_moves"] <= 50:
                continue
            print(f"sample failure {fen} {policy} {outcome['result']}")
            for ply in outcome["plies"][-12:]:
                print(f"  {ply['n']} {ply['rule']} {ply['uci']} of {ply['all']}")
            if outcome.get("trace"):
                print("  trace: " + " | ".join(outcome["trace"]))
            break
        return 1
    return 0


def cmd_candidates(args) -> int:
    pos, side = parse_fen(args.fen)
    if side != "w":
        print("The method plays White's moves. This FEN has Black to move.")
        return 2
    if chebyshev(pos.white, pos.black) <= 1:
        print("Illegal position: the kings are adjacent.")
        return 2
    if black_in_check(pos):
        print("Illegal position: Black is in check and it is White to move.")
        return 2
    state = empty_state()
    if args.state_file:
        with open(args.state_file, encoding="utf-8") as handle:
            state = parse_state(handle.read())
    elif args.state:
        state = parse_state(args.state)
    decision = select(pos, state)
    print(format_decision(pos, decision))
    return 0 if decision.candidates else 1


def cmd_play(args) -> int:
    pos, side = parse_fen(args.fen)
    if side != "w":
        print("The method plays White's moves. This FEN has Black to move.")
        return 2
    outcome = play_game(pos, args.black, args.seed, args.max_white)
    for ply in outcome["plies"]:
        others = ", ".join(ply["all"])
        print(f"{ply['n']}. {ply['rule']} {ply['uci']}  [{others}]  {ply['detail']}")
    print(f"result: {outcome['result']} after {outcome['white_moves']} white move(s)")
    if outcome["result"] != "checkmate":
        if outcome.get("fen"):
            print("stopped at " + outcome["fen"])
        if outcome.get("trace"):
            print("trace: " + " | ".join(outcome["trace"]))
        return 1
    return 0


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="KQK quarter-board candidate selector")
    sub = parser.add_subparsers(dest="cmd", required=True)

    show = sub.add_parser("candidates", help="list every candidate of the first applicable rule")
    show.add_argument("fen")
    show.add_argument("--state", help="JSON continuation state")
    show.add_argument("--state-file", help="file containing the JSON continuation state")
    show.set_defaults(func=cmd_candidates)

    play = sub.add_parser("play", help="play White by an arbitrary permitted candidate")
    play.add_argument("fen")
    play.add_argument("--black", default="flee", choices=("flee", "run", "corner", "capture", "random"))
    play.add_argument("--seed", type=int, default=0)
    play.add_argument("--max-white", type=int, default=50)
    play.set_defaults(func=cmd_play)

    check = sub.add_parser("selfcheck", help="check the written examples and play sample games")
    check.set_defaults(func=lambda args: selfcheck())

    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
