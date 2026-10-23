"""KQK cage-knight: White king and queen against a lone black king.

The move is chosen only by the written rules. python-chess supplies legal
moves and checkmate; it does not rank moves or add filters the rules omit.

Run one White decision (every candidate of the first rule that has one):

  python cage_knight.py "4k3/8/8/8/8/8/8/4K2Q w - - 0 1"

Continue after Black replies. Pass the state printed as NEXT_STATE:

  python cage_knight.py "FEN" --state-file state.json

Step a chosen candidate and a Black reply, then show the next decision:

  python cage_knight.py "FEN" --choose h1h4 --black e8e7

Definition checks for this program (not a claim that the method mates):

  python cage_knight.py --selftest
"""

from __future__ import annotations

import argparse
import json
import sys
from dataclasses import dataclass

import chess


CORNERS = (chess.A1, chess.A8, chess.H1, chess.H8)

# Orthogonal edge-neighbours of each corner. The inward diagonal is not an edge square.
NEIGHBORS = {
    chess.A8: (chess.A7, chess.B8),
    chess.H8: (chess.H7, chess.G8),
    chess.A1: (chess.A2, chess.B1),
    chess.H1: (chess.H2, chess.G1),
}

PHASE_RULES = {
    1: ("C1", "C2", "C3"),
    2: ("K1", "K2", "K3"),
    3: ("F1", "F2", "F3", "F4"),
    4: ("M1", "M2"),
}

RULE_PHASE = {rule: phase for phase, rules in PHASE_RULES.items() for rule in rules}

CONTINUATION_TEXT = {
    "Z1": "The move is checkmate. The method stops.",
    "C1": "After Black's reply, proceed to phase two.",
    "C2": "After Black's reply, proceed to phase two if there is a cage; otherwise continue with C1.",
    "C3": "After Black's reply, continue with C1.",
    "K1": "After Black's reply, proceed to phase three.",
    "K2": "After Black's reply, proceed to phase four if there is a final cage; otherwise continue with K1.",
    "K3": "After Black's reply, proceed to phase four.",
    "F1": "After Black's reply, proceed to phase four.",
    "F2": "After Black's reply, continue with F1.",
    "F3": "After Black's reply, proceed to phase four if there is a final cage; otherwise continue with F1.",
    "F4": "After Black's reply, continue with F1.",
    "M1": "After Black's reply, continue with M1. The three finishing squares stay as recorded.",
    "M2": "The rule says this move is mate. The method stops.",
}


@dataclass(frozen=True)
class Cage:
    corner: int
    queen: int
    min_file: int
    max_file: int
    min_rank: int
    max_rank: int

    @property
    def size(self) -> int:
        return (self.max_file - self.min_file + 1) * (self.max_rank - self.min_rank + 1)

    def contains(self, square: int) -> bool:
        file_i = chess.square_file(square)
        rank_i = chess.square_rank(square)
        return (
            self.min_file <= file_i <= self.max_file
            and self.min_rank <= rank_i <= self.max_rank
        )

    def describe(self) -> str:
        return (
            f"corner {chess.square_name(self.corner)}, "
            f"queen {chess.square_name(self.queen)}, "
            f"size {self.size}, "
            f"files {chess.FILE_NAMES[self.min_file]}-{chess.FILE_NAMES[self.max_file]}, "
            f"ranks {self.min_rank + 1}-{self.max_rank + 1}"
        )


@dataclass(frozen=True)
class Finishing:
    corner: int
    lock: int
    support: int
    mating: int
    pair: tuple[int, int]
    min_file: int
    max_file: int
    min_rank: int
    max_rank: int

    def contains(self, square: int) -> bool:
        file_i = chess.square_file(square)
        rank_i = chess.square_rank(square)
        return (
            self.min_file <= file_i <= self.max_file
            and self.min_rank <= rank_i <= self.max_rank
        )

    def to_json(self) -> dict:
        return {
            "corner": chess.square_name(self.corner),
            "lock": chess.square_name(self.lock),
            "support": chess.square_name(self.support),
            "mating": chess.square_name(self.mating),
            "pair": [chess.square_name(self.pair[0]), chess.square_name(self.pair[1])],
            "min_file": self.min_file,
            "max_file": self.max_file,
            "min_rank": self.min_rank,
            "max_rank": self.max_rank,
        }

    @staticmethod
    def from_json(data: dict | None) -> Finishing | None:
        if data is None:
            return None
        return Finishing(
            corner=chess.parse_square(data["corner"]),
            lock=chess.parse_square(data["lock"]),
            support=chess.parse_square(data["support"]),
            mating=chess.parse_square(data["mating"]),
            pair=(chess.parse_square(data["pair"][0]), chess.parse_square(data["pair"][1])),
            min_file=int(data["min_file"]),
            max_file=int(data["max_file"]),
            min_rank=int(data["min_rank"]),
            max_rank=int(data["max_rank"]),
        )


@dataclass(frozen=True)
class Candidate:
    move: chess.Move
    note: str


@dataclass
class Decision:
    rule: str | None
    candidates: list[Candidate]
    next_state: dict | None
    trace: list[str]
    gaps: list[str]
    facts: list[str]
    status: str


def king_distance(a: int, b: int) -> int:
    """Chebyshev distance: the larger of the file difference and the rank difference."""
    return max(
        abs(chess.square_file(a) - chess.square_file(b)),
        abs(chess.square_rank(a) - chess.square_rank(b)),
    )


def is_knight_distance(a: int, b: int) -> bool:
    """Two squares along one axis and one along the other. (2, 2) is not included."""
    diff = (
        abs(chess.square_file(a) - chess.square_file(b)),
        abs(chess.square_rank(a) - chess.square_rank(b)),
    )
    return diff in ((1, 2), (2, 1))


def crosses_black_line(origin: int, dest: int, black_king: int) -> bool:
    """True when Black's rank or file lies strictly between the queen's start and end.

    The rank and the file are the whole board lines. Landing on the line, or
    starting on it and leaving, is not crossing. A move that must also keep a
    valid cage still cannot land on the line, because Black would then stand
    on the queen's rank or file.
    """
    of, orank = chess.square_file(origin), chess.square_rank(origin)
    df, drank = chess.square_file(dest), chess.square_rank(dest)
    kf, krank = chess.square_file(black_king), chess.square_rank(black_king)
    crosses_file = of < kf < df or df < kf < of
    crosses_rank = orank < krank < drank or drank < krank < orank
    return crosses_file or crosses_rank


def wall_next_to_black(queen: int, black_king: int) -> bool:
    """A queen wall is the queen's rank or file. It is next to Black when he is one square off that line."""
    return (
        abs(chess.square_file(queen) - chess.square_file(black_king)) == 1
        or abs(chess.square_rank(queen) - chess.square_rank(black_king)) == 1
    )


def king_attacks_square(king_sq: int, target: int) -> bool:
    return king_sq != target and king_distance(king_sq, target) == 1


def white_queen_square(board: chess.Board) -> int:
    squares = list(board.pieces(chess.QUEEN, chess.WHITE))
    if len(squares) != 1:
        raise ValueError("White must have one queen")
    return squares[0]


def moves_from(board: chess.Board, square: int) -> list[chess.Move]:
    return [move for move in board.legal_moves if move.from_square == square]


def find_cage(board: chess.Board) -> Cage | None:
    """The one block between the queen and the corner of Black's quadrant, if it is a cage.

    Black off the queen's rank and file lies in one quadrant. That quadrant's
    board corner is the only corner whose rectangle contains him. The block is
    a cage only when the white king is outside it.
    """
    queen = white_queen_square(board)
    black = board.king(chess.BLACK)
    white = board.king(chess.WHITE)
    if black is None or white is None:
        return None
    qf, qr = chess.square_file(queen), chess.square_rank(queen)
    bf, br = chess.square_file(black), chess.square_rank(black)
    if qf == bf or qr == br:
        return None
    corner_file = 0 if bf < qf else 7
    corner_rank = 0 if br < qr else 7
    min_file, max_file = min(qf, corner_file), max(qf, corner_file)
    min_rank, max_rank = min(qr, corner_rank), max(qr, corner_rank)
    white_file, white_rank = chess.square_file(white), chess.square_rank(white)
    if min_file <= white_file <= max_file and min_rank <= white_rank <= max_rank:
        return None
    return Cage(
        corner=chess.square(corner_file, corner_rank),
        queen=queen,
        min_file=min_file,
        max_file=max_file,
        min_rank=min_rank,
        max_rank=max_rank,
    )


def valid_cage(board: chess.Board) -> Cage | None:
    cage = find_cage(board)
    if cage is None or cage.size <= 6:
        return None
    return cage


def black_king_destinations(board: chess.Board, origin: int) -> set[int]:
    """Squares a black king on `origin` could move to, with White's pieces fixed.

    The black king is lifted first, so he does not block a queen ray. He may
    capture the queen when the white king does not defend her.
    """
    trial = board.copy(stack=False)
    black = trial.king(chess.BLACK)
    if black is not None:
        trial.remove_piece_at(black)
    white_king = trial.king(chess.WHITE)
    dests: set[int] = set()
    origin_file, origin_rank = chess.square_file(origin), chess.square_rank(origin)
    for file_delta in (-1, 0, 1):
        for rank_delta in (-1, 0, 1):
            if file_delta == 0 and rank_delta == 0:
                continue
            file_i = origin_file + file_delta
            rank_i = origin_rank + rank_delta
            if not (0 <= file_i < 8 and 0 <= rank_i < 8):
                continue
            dest = chess.square(file_i, rank_i)
            if dest == white_king:
                continue
            piece = trial.piece_at(dest)
            if piece is not None and piece.color == chess.WHITE and piece.piece_type != chess.QUEEN:
                continue
            if trial.is_attacked_by(chess.WHITE, dest):
                continue
            dests.add(dest)
    return dests


def final_cage(board: chess.Board) -> tuple[Cage, tuple[int, int]] | None:
    """A valid cage whose corner and one edge-neighbour are a closed two-square set.

    From each of the two squares, with White's pieces unmoved, the black king's
    only legal destination is the other square. Black must stand on one of them.
    """
    cage = valid_cage(board)
    if cage is None:
        return None
    black = board.king(chess.BLACK)
    if black is None:
        return None
    for neighbor in NEIGHBORS[cage.corner]:
        pair = (cage.corner, neighbor)
        if black not in pair:
            continue
        from_corner = black_king_destinations(board, cage.corner)
        from_neighbor = black_king_destinations(board, neighbor)
        if from_corner == {neighbor} and from_neighbor == {cage.corner}:
            return cage, pair
    return None


def derive_finishing(board: chess.Board) -> tuple[Finishing | None, str | None]:
    found = final_cage(board)
    if found is None:
        return None, "no final cage is present to fix the finishing squares"
    cage, pair = found
    queen = white_queen_square(board)
    corner_file = chess.square_file(cage.corner)
    corner_rank = chess.square_rank(cage.corner)
    inward_file = 1 if corner_file == 0 else -1
    inward_rank = 1 if corner_rank == 0 else -1
    knight_squares = (
        chess.square(corner_file + inward_file, corner_rank + 2 * inward_rank),
        chess.square(corner_file + 2 * inward_file, corner_rank + inward_rank),
    )
    queen_file = chess.square_file(queen)
    queen_rank = chess.square_rank(queen)
    support = [
        square
        for square in knight_squares
        if chess.square_file(square) != queen_file and chess.square_rank(square) != queen_rank
    ]
    mating = chess.square(corner_file + inward_file, corner_rank + inward_rank)
    if len(support) != 1:
        names = ", ".join(chess.square_name(square) for square in support) or "none"
        return None, (
            "the final cage does not select exactly one support mating square "
            f"(candidates: {names})"
        )
    finishing = Finishing(
        corner=cage.corner,
        lock=queen,
        support=support[0],
        mating=mating,
        pair=pair,
        min_file=cage.min_file,
        max_file=cage.max_file,
        min_rank=cage.min_rank,
        max_rank=cage.max_rank,
    )
    return finishing, None


def on_board_edge(square: int) -> bool:
    file_i = chess.square_file(square)
    rank_i = chess.square_rank(square)
    return file_i in (0, 7) or rank_i in (0, 7)


def edge_lines() -> dict[str, list[int]]:
    return {
        "a": [chess.square(0, rank) for rank in range(8)],
        "h": [chess.square(7, rank) for rank in range(8)],
        "1": [chess.square(file_i, 0) for file_i in range(8)],
        "8": [chess.square(file_i, 7) for file_i in range(8)],
    }


def empty_edge_line_squares(board: chess.Board) -> set[int]:
    """Squares that lie on a board-edge rank or file occupied by neither king."""
    white = board.king(chess.WHITE)
    black = board.king(chess.BLACK)
    squares: set[int] = set()
    for line in edge_lines().values():
        if white not in line and black not in line:
            squares.update(line)
    return squares


def queen_on_empty_edge_line(board: chess.Board, queen: int) -> bool:
    white = board.king(chess.WHITE)
    black = board.king(chess.BLACK)
    for line in edge_lines().values():
        if queen in line and white not in line and black not in line:
            return True
    return False


def toward_nearest_edge(queen: int) -> list[int]:
    """One orthogonal step toward each nearest board edge.

    A distance of zero means the queen is already on that edge. An edge she
    already occupies is nearer than every other edge, so there is no step
    toward the nearest edge. A tie returns one step toward each tied edge.
    """
    file_i = chess.square_file(queen)
    rank_i = chess.square_rank(queen)
    distances = {
        "a": file_i,
        "h": 7 - file_i,
        "1": rank_i,
        "8": 7 - rank_i,
    }
    nearest = min(distances.values())
    if nearest == 0:
        return []
    deltas = {"a": (-1, 0), "h": (1, 0), "1": (0, -1), "8": (0, 1)}
    dests = []
    for name, distance in distances.items():
        if distance != nearest:
            continue
        file_delta, rank_delta = deltas[name]
        dest = chess.square(file_i + file_delta, rank_i + rank_delta)
        dests.append(dest)
    return dests


def inward_squares(queen: int) -> set[int]:
    """Squares of the orthogonal inward rays from a board edge.

    A corner lies on two edges and contributes both rays. Moving along the
    edge is not inward.
    """
    file_i = chess.square_file(queen)
    rank_i = chess.square_rank(queen)
    rays: list[tuple[int, int]] = []
    if file_i == 0:
        rays.append((1, 0))
    elif file_i == 7:
        rays.append((-1, 0))
    if rank_i == 0:
        rays.append((0, 1))
    elif rank_i == 7:
        rays.append((0, -1))
    squares: set[int] = set()
    for file_delta, rank_delta in rays:
        file_j, rank_j = file_i + file_delta, rank_i + rank_delta
        while 0 <= file_j < 8 and 0 <= rank_j < 8:
            squares.add(chess.square(file_j, rank_j))
            file_j += file_delta
            rank_j += rank_delta
    return squares


def queen_safe_enough(queen_dest: int, black_king: int, white_king: int) -> bool:
    """C1 and K2: a guarded square, or a square the black king does not attack."""
    if not king_attacks_square(black_king, queen_dest):
        return True
    return king_attacks_square(white_king, queen_dest)


def blank_state(mode: str, phase: int | None = None, rule: str | None = None,
                finishing: Finishing | None = None, deferred: dict | None = None) -> dict:
    return {
        "mode": mode,
        "phase": phase,
        "rule": rule,
        "finishing": None if finishing is None else finishing.to_json(),
        "deferred": deferred,
    }


def state_proceed(phase: int, finishing: Finishing | None = None) -> dict:
    return blank_state("proceed", phase=phase, finishing=finishing)


def state_continue(rule: str, finishing: Finishing | None = None) -> dict:
    return blank_state("continue", rule=rule, finishing=finishing)


def state_deferred(test: str, if_true: dict, if_false: dict, finishing: Finishing | None = None) -> dict:
    return blank_state(
        "deferred",
        finishing=finishing,
        deferred={"test": test, "if_true": if_true, "if_false": if_false},
    )


def state_done() -> dict:
    return blank_state("done")


def initial_state() -> dict:
    return blank_state("start")


def attach_finishing(state: dict, finishing: Finishing | None) -> dict:
    updated = dict(state)
    if finishing is not None:
        updated["finishing"] = finishing.to_json()
    return updated


def next_state_for(rule: str, finishing: Finishing | None) -> dict:
    if rule == "Z1":
        return state_done()
    if rule == "C1":
        return state_proceed(2)
    if rule == "C2":
        return state_deferred("cage", state_proceed(2), state_continue("C1"))
    if rule == "C3":
        return state_continue("C1")
    if rule == "K1":
        return state_proceed(3)
    if rule == "K2":
        return state_deferred("final", state_proceed(4), state_continue("K1"))
    if rule == "K3":
        return state_proceed(4)
    if rule == "F1":
        return state_proceed(4)
    if rule == "F2":
        return state_continue("F1")
    if rule == "F3":
        return state_deferred("final", state_proceed(4), state_continue("F1"))
    if rule == "F4":
        return state_continue("F1", finishing)
    if rule == "M1":
        return state_continue("M1", finishing)
    if rule == "M2":
        return state_done()
    raise ValueError(f"unknown rule {rule}")


def z1_applies(board: chess.Board) -> bool:
    """Black is in a corner and the white king shares a bordering edge with one square between."""
    black = board.king(chess.BLACK)
    white = board.king(chess.WHITE)
    if black not in NEIGHBORS or white is None:
        return False
    if chess.square_rank(white) == chess.square_rank(black) and abs(
        chess.square_file(white) - chess.square_file(black)
    ) == 2:
        return True
    if chess.square_file(white) == chess.square_file(black) and abs(
        chess.square_rank(white) - chess.square_rank(black)
    ) == 2:
        return True
    return False


def rule_z1(board: chess.Board, _finishing: Finishing | None) -> tuple[list[Candidate], str]:
    if not z1_applies(board):
        return [], "Black is not in a corner with the white king on a bordering edge and one square between"
    candidates = []
    for move in board.legal_moves:
        trial = board.copy(stack=False)
        trial.push(move)
        if trial.is_checkmate():
            candidates.append(Candidate(move, "checkmate in one"))
    if not candidates:
        return [], "the corner-opposition position has no mating move"
    return candidates, ""


def rule_c1(board: chess.Board, _finishing: Finishing | None) -> tuple[list[Candidate], str]:
    black = board.king(chess.BLACK)
    white = board.king(chess.WHITE)
    queen = white_queen_square(board)
    candidates = []
    for move in moves_from(board, queen):
        if not queen_safe_enough(move.to_square, black, white):
            continue
        trial = board.copy(stack=False)
        trial.push(move)
        cage = valid_cage(trial)
        if cage is None:
            continue
        candidates.append(Candidate(move, f"builds a valid cage ({cage.describe()})"))
    if not candidates:
        return [], "no queen move to a guarded or unattacked square builds a valid cage"
    return candidates, ""


def rule_c2(board: chess.Board, _finishing: Finishing | None) -> tuple[list[Candidate], str]:
    queen = white_queen_square(board)
    if queen in NEIGHBORS:
        return [], "the queen is in a corner"
    if queen_on_empty_edge_line(board, queen):
        return [], "the queen is already on an empty edge line"
    black = board.king(chess.BLACK)
    allowed = empty_edge_line_squares(board)
    candidates = []
    for move in moves_from(board, queen):
        if move.to_square not in allowed:
            continue
        if king_attacks_square(black, move.to_square):
            continue
        candidates.append(Candidate(move, "queen to an empty edge line, not attacked by the black king"))
    if not candidates:
        return [], "no square on an empty edge line is a legal unattacked queen destination"
    return candidates, ""


def rule_c3(board: chess.Board, _finishing: Finishing | None) -> tuple[list[Candidate], str]:
    queen = white_queen_square(board)
    black = board.king(chess.BLACK)
    candidates = []
    for move in moves_from(board, queen):
        if move.to_square not in NEIGHBORS:
            continue
        if king_attacks_square(black, move.to_square):
            continue
        candidates.append(Candidate(move, "queen to a free corner not attacked by the black king"))
    if not candidates:
        return [], "no free corner is a legal unattacked queen destination"
    return candidates, ""


def knight_cage_moves(board: chess.Board, require_existing: bool) -> list[Candidate]:
    """Queen moves to knight distance that do not cross Black's lines.

    `require_existing` is the reading of "keeping": a valid cage is present
    before the move and still present after it.
    """
    if require_existing and valid_cage(board) is None:
        return []
    black = board.king(chess.BLACK)
    queen = white_queen_square(board)
    candidates = []
    for move in moves_from(board, queen):
        if crosses_black_line(move.from_square, move.to_square, black):
            continue
        if not is_knight_distance(move.to_square, black):
            continue
        trial = board.copy(stack=False)
        trial.push(move)
        cage = valid_cage(trial)
        if cage is None:
            continue
        candidates.append(
            Candidate(move, f"queen to knight distance while a valid cage remains ({cage.describe()})")
        )
    return candidates


def rule_k1(board: chess.Board, _finishing: Finishing | None) -> tuple[list[Candidate], str]:
    if valid_cage(board) is None:
        return [], "there is no valid cage to keep"
    candidates = knight_cage_moves(board, require_existing=True)
    if not candidates:
        return [], "the queen cannot reach knight distance without crossing and while keeping a valid cage"
    return candidates, ""


def rule_k2(board: chess.Board, _finishing: Finishing | None) -> tuple[list[Candidate], str]:
    queen = white_queen_square(board)
    black = board.king(chess.BLACK)
    white = board.king(chess.WHITE)
    if wall_next_to_black(queen, black):
        return [], "a queen wall is already next to Black"
    candidates = []
    for move in moves_from(board, queen):
        if crosses_black_line(move.from_square, move.to_square, black):
            continue
        if not queen_safe_enough(move.to_square, black, white):
            continue
        trial = board.copy(stack=False)
        trial.push(move)
        cage = valid_cage(trial)
        if cage is None:
            continue
        if not wall_next_to_black(move.to_square, black):
            continue
        candidates.append(Candidate(move, f"valid cage with a wall next to Black ({cage.describe()})"))
    if not candidates:
        return [], "no safe queen move reaches a valid cage with a wall next to Black without crossing"
    return candidates, ""


def rule_k3(board: chess.Board, _finishing: Finishing | None) -> tuple[list[Candidate], str]:
    queen = white_queen_square(board)
    candidates = []
    for move in moves_from(board, queen):
        trial = board.copy(stack=False)
        trial.push(move)
        found = final_cage(trial)
        if found is None:
            continue
        cage, pair = found
        pair_names = f"{chess.square_name(pair[0])}/{chess.square_name(pair[1])}"
        candidates.append(Candidate(move, f"creates the final cage ({cage.describe()}; pair {pair_names})"))
    if not candidates:
        return [], "no queen move creates the final cage"
    return candidates, ""


def rule_f1(board: chess.Board, _finishing: Finishing | None) -> tuple[list[Candidate], str]:
    black = board.king(chess.BLACK)
    if black not in NEIGHBORS:
        return [], "Black is not in a corner"
    queen = white_queen_square(board)
    legal = {move.to_square: move for move in moves_from(board, queen)}
    candidates = []
    for dest in toward_nearest_edge(queen):
        move = legal.get(dest)
        if move is None:
            continue
        candidates.append(
            Candidate(move, f"queen one square toward the nearest board edge, to {chess.square_name(dest)}")
        )
    if not candidates:
        return [], "the queen has no legal one-square step toward the nearest board edge"
    return candidates, ""


def rule_f2(board: chess.Board, _finishing: Finishing | None) -> tuple[list[Candidate], str]:
    queen = white_queen_square(board)
    black = board.king(chess.BLACK)
    if not on_board_edge(queen):
        return [], "the queen is not on a board edge"
    if not is_knight_distance(queen, black):
        return [], "the queen is not at knight distance from Black"
    inward = inward_squares(queen)
    candidates = []
    for move in moves_from(board, queen):
        if move.to_square not in inward:
            continue
        if not is_knight_distance(move.to_square, black):
            continue
        candidates.append(
            Candidate(move, f"queen orthogonally inward to knight distance on {chess.square_name(move.to_square)}")
        )
    if not candidates:
        return [], "no orthogonal inward queen move reaches knight distance"
    return candidates, ""


def rule_f3(board: chess.Board, _finishing: Finishing | None) -> tuple[list[Candidate], str]:
    if valid_cage(board) is None:
        return [], "there is no valid cage to keep"
    candidates = knight_cage_moves(board, require_existing=True)
    if not candidates:
        return [], "the queen cannot move to knight distance without crossing and while keeping a valid cage"
    return candidates, ""


def rule_f4(board: chess.Board, _finishing: Finishing | None) -> tuple[list[Candidate], str]:
    cage = find_cage(board)
    if cage is None:
        return [], "there is no cage to stay outside"
    white = board.king(chess.WHITE)
    candidates = []
    for move in moves_from(board, white):
        if cage.contains(move.to_square):
            continue
        candidates.append(Candidate(move, f"king outside the cage ({cage.describe()})"))
    if not candidates:
        return [], "the king has no legal move outside the cage"
    return candidates, ""


def rule_m1(board: chess.Board, finishing: Finishing | None) -> tuple[list[Candidate], str]:
    if finishing is None:
        return [], "the finishing squares have not been recorded"
    white = board.king(chess.WHITE)
    if white == finishing.support:
        return [], "the king is already on the support mating square"
    best: list[Candidate] = []
    best_distance: int | None = None
    for move in moves_from(board, white):
        if finishing.contains(move.to_square):
            continue
        distance = king_distance(move.to_square, finishing.support)
        note = (
            f"king to {chess.square_name(move.to_square)}, "
            f"king distance {distance} from support {chess.square_name(finishing.support)}"
        )
        if best_distance is None or distance < best_distance:
            best_distance = distance
            best = [Candidate(move, note)]
        elif distance == best_distance:
            best.append(Candidate(move, note))
    if not best:
        return [], "the king has no legal move outside the recorded cage"
    return best, ""


def rule_m2(board: chess.Board, finishing: Finishing | None) -> tuple[list[Candidate], str]:
    if finishing is None:
        return [], "the finishing squares have not been recorded"
    queen = white_queen_square(board)
    candidates = []
    for move in moves_from(board, queen):
        if move.to_square != finishing.mating:
            continue
        trial = board.copy(stack=False)
        trial.push(move)
        if trial.is_checkmate():
            note = f"queen to the mating square {chess.square_name(finishing.mating)}; the position is checkmate"
        else:
            note = (
                f"queen to the mating square {chess.square_name(finishing.mating)}; "
                "the rule calls this mate, and the position is not checkmate"
            )
        candidates.append(Candidate(move, note))
    if not candidates:
        return [], f"the queen has no legal move to the mating square {chess.square_name(finishing.mating)}"
    return candidates, ""


RULES = {
    "Z1": rule_z1,
    "C1": rule_c1,
    "C2": rule_c2,
    "C3": rule_c3,
    "K1": rule_k1,
    "K2": rule_k2,
    "K3": rule_k3,
    "F1": rule_f1,
    "F2": rule_f2,
    "F3": rule_f3,
    "F4": rule_f4,
    "M1": rule_m1,
    "M2": rule_m2,
}


def position_facts(board: chess.Board) -> list[str]:
    black = board.king(chess.BLACK)
    white = board.king(chess.WHITE)
    queen = white_queen_square(board)
    facts = [
        f"White king {chess.square_name(white)}, queen {chess.square_name(queen)}, "
        f"Black king {chess.square_name(black)}."
    ]
    cage = find_cage(board)
    if cage is None:
        facts.append("Cage: none.")
    else:
        kind = "valid cage" if cage.size > 6 else "cage, not valid (size is not greater than 6)"
        facts.append(f"Cage: {kind}; {cage.describe()}.")
    if is_knight_distance(queen, black):
        facts.append("The queen is at knight distance from Black.")
    else:
        facts.append("The queen is not at knight distance from Black.")
    found = final_cage(board)
    if found is None:
        facts.append("Final cage: none.")
    else:
        final, pair = found
        finishing, error = derive_finishing(board)
        if finishing is None:
            facts.append(f"Final cage: {final.describe()}; pair {chess.square_name(pair[0])}/{chess.square_name(pair[1])}; {error}.")
        else:
            facts.append(
                "Final cage: "
                f"{final.describe()}; Black's pair {chess.square_name(pair[0])}/{chess.square_name(pair[1])}; "
                f"lock {chess.square_name(finishing.lock)}, "
                f"support {chess.square_name(finishing.support)}, "
                f"mating {chess.square_name(finishing.mating)}."
            )
    return facts


def phase_entry(board: chess.Board, phase: int) -> tuple[bool, str]:
    if phase == 1:
        if valid_cage(board) is None:
            return True, "there is no valid cage"
        return False, "a valid cage already exists"
    final = final_cage(board) is not None
    knight = is_knight_distance(white_queen_square(board), board.king(chess.BLACK))
    if phase == 2:
        if final and knight:
            return False, "a final cage is present and the queen is already at knight distance"
        if final:
            return False, "a final cage is present"
        if knight:
            return False, "the queen is already at knight distance"
        return True, "there is no final cage and the queen is not at knight distance"
    if phase == 3:
        if final:
            return False, "a final cage is present"
        return True, "there is no final cage"
    if phase == 4:
        if final:
            return True, "the final cage is present"
        return False, "there is no final cage"
    raise ValueError(f"unknown phase {phase}")


def load_finishing(state: dict) -> Finishing | None:
    return Finishing.from_json(state.get("finishing"))


def scan_rules(
    board: chess.Board,
    rules: tuple[str, ...] | list[str],
    finishing: Finishing | None,
    trace: list[str],
) -> Decision:
    for rule in rules:
        candidates, skip = RULES[rule](board, finishing)
        if candidates:
            trace.append(f"{rule} supplies {len(candidates)} candidate(s).")
            ordered = sorted(candidates, key=lambda item: item.move.uci())
            return Decision(
                rule=rule,
                candidates=ordered,
                next_state=next_state_for(rule, finishing),
                trace=trace,
                gaps=[],
                facts=position_facts(board),
                status="candidates",
            )
        trace.append(f"{rule} supplies no candidate: {skip}.")
        if rule == "Z1" and z1_applies(board):
            return Decision(
                rule=None,
                candidates=[],
                next_state=None,
                trace=trace,
                gaps=[
                    "Z1's position condition holds, and no mating move exists. "
                    "The otherwise branch applies only when the position condition fails, "
                    "so phase one was not entered."
                ],
                facts=position_facts(board),
                status="gap",
            )
    return Decision(
        rule=None,
        candidates=[],
        next_state=None,
        trace=trace,
        gaps=["This pass supplied no move. No fallback was added."],
        facts=position_facts(board),
        status="gap",
    )


def scan_phases(board: chess.Board, phase: int, finishing: Finishing | None, trace: list[str]) -> Decision:
    while phase <= 4:
        entered, reason = phase_entry(board, phase)
        if not entered:
            trace.append(f"Phase {phase} skipped: {reason}.")
            phase += 1
            continue
        trace.append(f"Phase {phase} entered: {reason}.")
        if phase == 4:
            derived, error = derive_finishing(board)
            if derived is None:
                return Decision(
                    rule=None,
                    candidates=[],
                    next_state=None,
                    trace=trace,
                    gaps=[error or "the final cage has no finishing squares"],
                    facts=position_facts(board),
                    status="gap",
                )
            finishing = derived
            trace.append(
                "Recorded finishing squares: "
                f"corner {chess.square_name(finishing.corner)}, "
                f"lock {chess.square_name(finishing.lock)}, "
                f"support {chess.square_name(finishing.support)}, "
                f"mating {chess.square_name(finishing.mating)}, "
                f"pair {chess.square_name(finishing.pair[0])}/{chess.square_name(finishing.pair[1])}."
            )
        return scan_rules(board, PHASE_RULES[phase], finishing, trace)
    return Decision(
        rule=None,
        candidates=[],
        next_state=None,
        trace=trace,
        gaps=["Every phase from here was skipped. No fallback was added."],
        facts=position_facts(board),
        status="gap",
    )


def resolve_deferred(board: chess.Board, state: dict, trace: list[str]) -> dict:
    if state.get("mode") != "deferred":
        return state
    deferred = state["deferred"]
    test = deferred["test"]
    if test == "cage":
        holds = find_cage(board) is not None
        detail = "there is a cage" if holds else "there is no cage"
    elif test == "final":
        holds = final_cage(board) is not None
        detail = "there is a final cage" if holds else "there is no final cage"
    else:
        raise ValueError(f"unknown deferred test {test}")
    chosen = deferred["if_true"] if holds else deferred["if_false"]
    trace.append(f"After Black's reply, {detail}. Follow the branch recorded with the previous move.")
    merged = dict(chosen)
    if merged.get("finishing") is None and state.get("finishing") is not None:
        merged["finishing"] = state["finishing"]
    return merged


def normalize_state(state: dict | None) -> dict:
    if state is None:
        return initial_state()
    mode = state.get("mode", "start")
    if mode not in {"start", "proceed", "continue", "deferred", "done"}:
        raise ValueError(f"unknown state mode {mode}")
    return state


def material_problem(board: chess.Board) -> str | None:
    white = [piece.piece_type for piece in board.piece_map().values() if piece.color == chess.WHITE]
    black = [piece.piece_type for piece in board.piece_map().values() if piece.color == chess.BLACK]
    if sorted(white) != [chess.QUEEN, chess.KING] or black != [chess.KING]:
        return "The method is White's king and queen against Black's king only."
    return None


def decide(board: chess.Board, state: dict | None = None) -> Decision:
    """Return every candidate of the first applicable rule, plus the state to keep."""
    trace: list[str] = []
    if board.is_checkmate():
        return Decision(None, [], None, ["The position is already checkmate."], [], position_facts(board), "terminal")
    if board.is_stalemate():
        return Decision(None, [], None, ["The position is already stalemate."], [], position_facts(board), "terminal")
    problem = material_problem(board)
    if problem:
        return Decision(None, [], None, [], [problem], [], "error")
    probe = board.copy(stack=False)
    probe.castling_rights = 0
    probe.ep_square = None
    if not probe.is_valid():
        return Decision(
            None,
            [],
            None,
            [],
            ["The position is not a legal chess position."],
            position_facts(board) if material_problem(board) is None else [],
            "error",
        )
    if board.turn != chess.WHITE:
        return Decision(None, [], None, [], ["White is not to move."], position_facts(board), "error")

    current = normalize_state(state)
    if current.get("mode") == "done":
        return Decision(
            None,
            [],
            current,
            ["The stored state says the method has finished."],
            [],
            position_facts(board),
            "terminal",
        )

    current = resolve_deferred(board, current, trace)
    mode = current.get("mode")

    if mode == "start":
        trace.append("Start at phase zero.")
        if z1_applies(board):
            trace.append("Z1's position condition holds.")
            return scan_rules(board, ("Z1",), None, trace)
        trace.append("Z1 does not apply. Proceed to phase one.")
        return scan_phases(board, 1, None, trace)

    if mode == "proceed":
        phase = int(current["phase"])
        trace.append(f"Proceed to phase {phase} and check its entry condition.")
        return scan_phases(board, phase, load_finishing(current), trace)

    if mode == "continue":
        rule = current["rule"]
        phase = RULE_PHASE[rule]
        start = PHASE_RULES[phase].index(rule)
        rules = PHASE_RULES[phase][start:]
        finishing = load_finishing(current)
        if phase == 4 and finishing is None:
            derived, error = derive_finishing(board)
            if derived is None:
                return Decision(
                    None,
                    [],
                    None,
                    trace,
                    [f"Continuing in phase four without recorded finishing squares, and {error}."],
                    position_facts(board),
                    "gap",
                )
            finishing = derived
            trace.append(
                "Finishing memory was absent. Derived the three squares from the current final cage: "
                f"lock {chess.square_name(finishing.lock)}, "
                f"support {chess.square_name(finishing.support)}, "
                f"mating {chess.square_name(finishing.mating)}."
            )
        trace.append(
            f"Continue at {rule} without rechecking the phase {phase} entry condition. "
            "Later rules in that phase are tried only if this rule supplies no candidate."
        )
        return scan_rules(board, rules, finishing, trace)

    raise ValueError(f"unhandled mode {mode}")


def format_decision(board: chess.Board, decision: Decision) -> str:
    lines = ["KQK cage-knight", ""]
    lines.extend(decision.facts)
    lines.append("")
    lines.extend(decision.trace)
    if decision.gaps:
        lines.append("")
        for gap in decision.gaps:
            lines.append(f"Gap: {gap}")
    if decision.rule:
        lines.append("")
        lines.append(f"Rule {decision.rule}")
        lines.append(CONTINUATION_TEXT[decision.rule])
        lines.append("Any listed move may be played. The list is sorted by UCI only so the printout is stable.")
        lines.append("")
        for index, candidate in enumerate(decision.candidates, start=1):
            lines.append(
                f"{index}. {candidate.move.uci()}  {board.san(candidate.move)}  {candidate.note}"
            )
        lines.append("")
        lines.append("NEXT_STATE " + json.dumps(decision.next_state, sort_keys=True))
    return "\n".join(lines)


def parse_state_argument(text: str | None, path: str | None) -> dict | None:
    if text and path:
        raise ValueError("Pass only one of --state and --state-file")
    if path:
        with open(path, encoding="utf-8") as handle:
            return json.load(handle)
    if text:
        return json.loads(text)
    return None


def command_decide(fen: str, state: dict | None) -> int:
    board = chess.Board(fen)
    decision = decide(board, state)
    print(format_decision(board, decision))
    if decision.status == "candidates":
        return 0
    if decision.status == "terminal":
        return 0
    return 1


def command_step(fen: str, state: dict | None, choose: str, black: str | None) -> int:
    board = chess.Board(fen)
    decision = decide(board, state)
    print(format_decision(board, decision))
    if decision.status != "candidates" or decision.rule is None:
        return 1
    chosen = chess.Move.from_uci(choose)
    match = [candidate for candidate in decision.candidates if candidate.move == chosen]
    if not match:
        print("")
        print(f"{choose} is not a candidate of rule {decision.rule}.")
        return 1
    board.push(chosen)
    print("")
    print(f"Played {decision.rule}: {choose}.")
    if board.is_checkmate():
        print("Checkmate.")
        print(board.fen())
        return 0
    if board.is_stalemate():
        print("Stalemate.")
        print(board.fen())
        return 1
    if black is None:
        print("Black is to move. The stored state is the NEXT_STATE above.")
        print(board.fen())
        return 0
    reply = chess.Move.from_uci(black)
    if reply not in board.legal_moves:
        print(f"Black reply {black} is not legal.")
        print(board.fen())
        return 1
    board.push(reply)
    print(f"Black played {black}.")
    print(board.fen())
    print("")
    nxt = decide(board, decision.next_state)
    print(format_decision(board, nxt))
    return 0 if nxt.status in {"candidates", "terminal"} else 1


def selftest() -> None:
    def expect(condition: bool, message: str) -> None:
        if not condition:
            raise AssertionError(message)

    expect(king_distance(chess.A1, chess.C2) == 2, "king distance")
    expect(is_knight_distance(chess.D7, chess.B8), "d7-b8 knight distance")
    expect(not is_knight_distance(chess.D7, chess.A8), "d7-a8 is not knight distance")
    expect(not is_knight_distance(chess.C6, chess.A8), "(2, 2) is not knight distance")
    expect(crosses_black_line(chess.D4, chess.F4, chess.E8), "path crosses Black's file")
    expect(not crosses_black_line(chess.D4, chess.C5, chess.E8), "move stays on one side")
    expect(not crosses_black_line(chess.D4, chess.E4, chess.E8), "landing on the file is not crossing")
    expect(wall_next_to_black(chess.D4, chess.C4), "file wall next to Black")
    expect(not wall_next_to_black(chess.D4, chess.B4), "two files away is not next to")
    expect(not wall_next_to_black(chess.D4, chess.D6), "Black standing on the queen file is not next to a wall")

    table = (
        ("a8", "d7", "b6", "b7", "b8"),
        ("a8", "b5", "c7", "b7", "a7"),
        ("h8", "e7", "g6", "g7", "g8"),
        ("h8", "g5", "f7", "g7", "h7"),
        ("a1", "d2", "b3", "b2", "b1"),
        ("a1", "b4", "c2", "b2", "a2"),
        ("h1", "e2", "g3", "g2", "g1"),
        ("h1", "g4", "f2", "g2", "h2"),
    )
    for corner_name, lock_name, support_name, mating_name, neighbor_name in table:
        for black_name in (corner_name, neighbor_name):
            board = chess.Board(None)
            board.set_piece_at(chess.parse_square(lock_name), chess.Piece.from_symbol("Q"))
            board.set_piece_at(chess.E4, chess.Piece.from_symbol("K"))
            board.set_piece_at(chess.parse_square(black_name), chess.Piece.from_symbol("k"))
            board.turn = chess.WHITE
            found = final_cage(board)
            expect(found is not None, f"final cage {lock_name} with black on {black_name}")
            finishing, error = derive_finishing(board)
            expect(error is None and finishing is not None, error or "missing finishing")
            assert finishing is not None
            expect(chess.square_name(finishing.support) == support_name, f"support for {lock_name}")
            expect(chess.square_name(finishing.mating) == mating_name, f"mating for {lock_name}")
            expect(chess.square_name(finishing.corner) == corner_name, f"corner for {lock_name}")
            expect(not finishing.contains(finishing.support), f"support is outside the cage for {lock_name}")

    board = chess.Board(None)
    board.set_piece_at(chess.C7, chess.Piece.from_symbol("Q"))
    board.set_piece_at(chess.E4, chess.Piece.from_symbol("K"))
    board.set_piece_at(chess.A8, chess.Piece.from_symbol("k"))
    expect(find_cage(board) is not None and find_cage(board).size == 6, "c7/a8 cage size 6")
    expect(valid_cage(board) is None and final_cage(board) is None, "size 6 is not a valid or final cage")

    board = chess.Board(None)
    board.set_piece_at(chess.D7, chess.Piece.from_symbol("Q"))
    board.set_piece_at(chess.A7, chess.Piece.from_symbol("K"))
    board.set_piece_at(chess.B8, chess.Piece.from_symbol("k"))
    expect(find_cage(board) is None, "a white king inside the block is not a cage")

    expect(z1_applies(chess.Board("k1K5/8/8/8/8/8/8/8 w - - 0 1")), "a8/c8 opposition")
    expect(z1_applies(chess.Board("k7/8/K7/8/8/8/8/8 w - - 0 1")), "a8/a6 opposition")
    expect(not z1_applies(chess.Board("k7/8/1K6/8/8/8/8/8 w - - 0 1")), "b6 is not the edge opposition")
    expect(not z1_applies(chess.Board("k7/8/8/K7/8/8/8/8 w - - 0 1")), "two squares between is not one")

    z1_board = chess.Board("k1K5/8/8/8/8/8/8/1Q6 w - - 0 1")
    z1 = decide(z1_board)
    expect(z1.rule == "Z1" and len(z1.candidates) >= 1, "Z1 supplies the mate")
    for candidate in z1.candidates:
        trial = z1_board.copy(stack=False)
        trial.push(candidate.move)
        expect(trial.is_checkmate(), f"{candidate.move.uci()} should mate")

    # C1 must refuse a hanging queen even when the square would build a valid cage.
    hang = chess.Board("4k3/8/8/8/8/8/8/3QK3 w - - 0 1")
    hang_move = chess.Move.from_uci("d1d7")
    expect(hang_move in hang.legal_moves, "Qd7 is legal and hangs")
    c1_moves = {candidate.move for candidate in rule_c1(hang, None)[0]}
    expect(hang_move not in c1_moves, "C1 excludes the unguarded square next to Black")
    for move in c1_moves:
        trial = hang.copy(stack=False)
        trial.push(move)
        expect(valid_cage(trial) is not None, "every C1 candidate builds a valid cage")
        attacked = king_attacks_square(hang.king(chess.BLACK), move.to_square)
        guarded = king_attacks_square(hang.king(chess.WHITE), move.to_square)
        expect((not attacked) or guarded, "C1 destination is unattacked or guarded")

    # The white king sits in the would-be block, so no queen move builds a valid cage.
    blocked = chess.Board("8/8/8/8/Q7/K7/8/1k6 w - - 0 1")
    blocked_decision = decide(blocked)
    expect(blocked_decision.rule == "C2", f"expected C2, got {blocked_decision.rule} {blocked_decision.trace}")
    expect({candidate.move.uci() for candidate in blocked_decision.candidates} == {"a4a8", "a4e8", "a4h4"}, "C2 destinations")
    for candidate in blocked_decision.candidates:
        expect(candidate.move.to_square in empty_edge_line_squares(blocked), "C2 stays on an empty edge")
        expect(not king_attacks_square(blocked.king(chess.BLACK), candidate.move.to_square), "C2 square not attacked")

    on_edge = chess.Board("2Q5/8/8/8/8/1K6/8/k7 w - - 0 1")
    edge_decision = decide(on_edge)
    expect(edge_decision.rule == "C3", f"expected C3, got {edge_decision.rule} {edge_decision.trace}")
    expect({candidate.move.uci() for candidate in edge_decision.candidates} == {"c8a8", "c8h8"}, "C3 corners")

    corner_finish = chess.Board("k7/8/3Q4/8/4K3/8/8/8 w - - 0 1")
    finish_decision = decide(corner_finish, state_continue("F1"))
    expect([candidate.move.uci() for candidate in finish_decision.candidates] == ["d6d7"], "F1 steps toward rank 8")
    # d4 is equidistant from the a-file and rank 1, and it does not check a8.
    tied = chess.Board("k7/8/8/8/3Q4/8/8/7K w - - 0 1")
    tied_decision = decide(tied, state_continue("F1"))
    expect({candidate.move.uci() for candidate in tied_decision.candidates} == {"d4c4", "d4d3"}, "F1 returns both tied edges")

    # Already in the final cage: skip to phase four and step toward support.
    approach = chess.Board("1k6/3Q4/8/8/2K5/8/8/8 w - - 0 1")
    approach_decision = decide(approach)
    expect(approach_decision.rule == "M1", approach_decision.trace)
    expect(
        {candidate.move.uci() for candidate in approach_decision.candidates} == {"c4b5", "c4c5"},
        "Kb5 and Kc5 are the outside squares at king distance 1 from b6",
    )
    expect(approach_decision.next_state["mode"] == "continue", "M1 continues at M1")
    expect(approach_decision.next_state["finishing"]["support"] == "b6", "remembered support")

    stepped = approach.copy(stack=False)
    stepped.push(chess.Move.from_uci("c4c5"))
    expect(list(stepped.legal_moves) == [chess.Move.from_uci("b8a8")], "Black's only reply is a8")
    stepped.push(chess.Move.from_uci("b8a8"))
    second = decide(stepped, approach_decision.next_state)
    expect([candidate.move.uci() for candidate in second.candidates] == ["c5b6"], "king steps onto support")
    stepped.push(chess.Move.from_uci("c5b6"))
    expect(list(stepped.legal_moves) == [chess.Move.from_uci("a8b8")], "Black returns to b8")
    stepped.push(chess.Move.from_uci("a8b8"))
    mate = decide(stepped, second.next_state)
    expect(mate.rule == "M2" and mate.candidates[0].move.uci() == "d7b7", "M2 is the queen move to b7")
    stepped.push(mate.candidates[0].move)
    expect(stepped.is_checkmate(), "table mate from d7/b6")

    other = chess.Board("k7/2K5/8/1Q6/8/8/8/8 w - - 0 1")
    other_decision = decide(other)
    expect(other_decision.rule == "M2", "king already on c7 plays M2")
    expect(other_decision.candidates[0].move.uci() == "b5b7", "mate from b5 is Qb7")
    other.push(other_decision.candidates[0].move)
    expect(other.is_checkmate(), "table mate from b5/c7 with Black in the corner")

    # K1 does not rebuild a cage that is not already valid.
    loose = chess.Board("k7/8/8/8/8/8/8/K6Q w - - 0 1")
    expect(valid_cage(loose) is None, "starting corner queen has no valid cage")
    expect(rule_k1(loose, None)[0] == [], "K1 does not fire without a valid cage to keep")

    start = decide(chess.Board("4k3/8/8/8/8/8/8/4K2Q w - - 0 1"))
    expect(start.rule == "C1" and len(start.candidates) >= 1, "open position builds a cage")
    for candidate in start.candidates:
        trial = chess.Board("4k3/8/8/8/8/8/8/4K2Q w - - 0 1")
        trial.push(candidate.move)
        expect(valid_cage(trial) is not None, "open C1 candidate")

    # Deferred final-cage test is applied to the position after Black's reply.
    deferred = state_deferred("final", state_proceed(4), state_continue("K1"))
    created = chess.Board("1k6/3Q4/8/8/8/8/8/4K3 w - - 0 1")
    created_decision = decide(created, deferred)
    expect(created_decision.rule == "M1", "Black's reply reaching the final cage proceeds to phase four")
    untouched = chess.Board("4k3/8/8/8/8/8/8/4K2Q w - - 0 1")
    untouched_decision = decide(untouched, deferred)
    expect(untouched_decision.rule in {"K1", "K2", "K3"}, "without a final cage the K1 continuation is scanned")

    round_trip = Finishing.from_json(Finishing.from_json(approach_decision.next_state["finishing"]).to_json())
    expect(round_trip.support == chess.B6, "finishing json round trip")

    print("selftest ok")
    print(f"open position {start.rule}: {len(start.candidates)} candidates")


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description="Play one KQK cage-knight decision.")
    parser.add_argument("fen", nargs="?", help="Position with White to move")
    parser.add_argument("--state", help="JSON state from a previous NEXT_STATE line")
    parser.add_argument("--state-file", help="File containing that JSON state")
    parser.add_argument("--choose", help="UCI of one listed candidate to play")
    parser.add_argument("--black", help="UCI of Black's reply after --choose")
    parser.add_argument("--selftest", action="store_true", help="Run definition checks")
    args = parser.parse_args(argv)
    if args.selftest:
        selftest()
        return 0
    if not args.fen:
        parser.error("a FEN is required unless --selftest is set")
    state = parse_state_argument(args.state, args.state_file)
    if args.choose:
        return command_step(args.fen, state, args.choose, args.black)
    return command_decide(args.fen, state)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
