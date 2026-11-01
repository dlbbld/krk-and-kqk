"""Independent literal implementation of KRK Half-Board candidate move selector (Revised).

Separately labelled implementation revision addressing the rule 1.1 safe-square
guard evaluation defect in selector.py.
Based strictly on instructions.md and the frozen reading.md.
Uses standard python-chess solely for legal chess mechanics and terminal detection.
Does not invent fallbacks, filters, defaults, or engine solutions.
Instruction gaps raise or return labelled InstructionGapError.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import List, Optional, Tuple, Set
import sys

# Ensure local chess library can be imported if needed
if "/work" not in sys.path:
    sys.path.insert(0, "/work")

import chess


class InstructionGapError(Exception):
    """Raised when an instruction gap or undefined rule choice is encountered."""

    def __init__(self, rule: str, message: str, fen: str = ""):
        super().__init__(f"Instruction Gap in rule {rule}: {message} [FEN: {fen}]")
        self.rule = rule
        self.message = message
        self.fen = fen


@dataclass(frozen=True)
class MethodState:
    """Explicit remembered method state across turns."""
    phase: int                               # 1 or 2
    direction: Optional[str] = None          # "rank" or "file" (Phase 2)
    next_rule: Optional[str] = None          # Rule to scan from, e.g. "1.0", "1.1", "2.R1", "2.F1"
    proceed_to_phase: Optional[int] = None   # Pending phase transition after Black's move


@dataclass(frozen=True)
class Candidate:
    """A permitted candidate move tagged with its selecting rule and resulting state."""
    move: chess.Move
    rule: str
    next_state: MethodState
    is_terminal: bool = False
    comment: str = ""

    def __repr__(self) -> str:
        return f"Candidate(move={self.move.uci()}, rule={self.rule}, terminal={self.is_terminal})"


@dataclass
class CandidateResult:
    """Container for candidate selection results, preserving any instruction gap."""
    candidates: List[Candidate] = field(default_factory=list)
    selected_rule: Optional[str] = None
    gap: Optional[str] = None


# ---------------------------------------------------------------------------
# Geometric Definitions and Helpers (instructions.md lines 10-60)
# ---------------------------------------------------------------------------

def get_coords(sq: chess.Square) -> Tuple[int, int]:
    """Return 1-based (file, rank) for a square. File 1=a..8=h; Rank 1=1..8=8."""
    return chess.square_file(sq) + 1, chess.square_rank(sq) + 1


def make_square(file_1based: int, rank_1based: int) -> chess.Square:
    """Return chess.Square from 1-based (file, rank)."""
    return chess.square(file_1based - 1, rank_1based - 1)


def is_rank_cage(board: chess.Board) -> bool:
    """Check if a rank cage exists: Black king on one side of rook's rank, White on the other."""
    wk = board.king(chess.WHITE)
    bk = board.king(chess.BLACK)
    rooks = board.pieces(chess.ROOK, chess.WHITE)
    if wk is None or bk is None or not rooks:
        return False
    r_sq = next(iter(rooks))
    _, r_w = get_coords(wk)
    _, r_b = get_coords(bk)
    _, r_R = get_coords(r_sq)

    return (r_b > r_R and r_w < r_R) or (r_b < r_R and r_w > r_R)


def rank_cage_depth(board: chess.Board) -> Optional[int]:
    """Return depth of rank cage: ranks on Black's side not counting rook's rank."""
    if not is_rank_cage(board):
        return None
    bk = board.king(chess.BLACK)
    r_sq = next(iter(board.pieces(chess.ROOK, chess.WHITE)))
    _, r_b = get_coords(bk)
    _, r_R = get_coords(r_sq)
    if r_b > r_R:
        return 8 - r_R
    else:
        return r_R - 1


def is_file_cage(board: chess.Board) -> bool:
    """Check if a file cage exists: Black king on one side of rook's file, White on the other."""
    wk = board.king(chess.WHITE)
    bk = board.king(chess.BLACK)
    rooks = board.pieces(chess.ROOK, chess.WHITE)
    if wk is None or bk is None or not rooks:
        return False
    r_sq = next(iter(rooks))
    f_w, _ = get_coords(wk)
    f_b, _ = get_coords(bk)
    f_R, _ = get_coords(r_sq)

    return (f_b > f_R and f_w < f_R) or (f_b < f_R and f_w > f_R)


def file_cage_depth(board: chess.Board) -> Optional[int]:
    """Return depth of file cage: files on Black's side not counting rook's file."""
    if not is_file_cage(board):
        return None
    bk = board.king(chess.BLACK)
    r_sq = next(iter(board.pieces(chess.ROOK, chess.WHITE)))
    f_b, _ = get_coords(bk)
    f_R, _ = get_coords(r_sq)
    if f_b > f_R:
        return 8 - f_R
    else:
        return f_R - 1


def has_half_cage(board: chess.Board) -> bool:
    """A rank cage or a file cage."""
    return is_rank_cage(board) or is_file_cage(board)


def is_empty_edge_line(board: chess.Board, line_type: str, index_1based: int) -> bool:
    """Check if rank 1, rank 8, file 1 (a), or file 8 (h) has neither king standing on it."""
    wk = board.king(chess.WHITE)
    bk = board.king(chess.BLACK)
    if wk is None or bk is None:
        return False
    f_w, r_w = get_coords(wk)
    f_b, r_b = get_coords(bk)

    if line_type == "rank":
        return r_w != index_1based and r_b != index_1based
    elif line_type == "file":
        return f_w != index_1based and f_b != index_1based
    return False


def is_rook_on_empty_edge_line(board: chess.Board) -> bool:
    """Check if rook stands on an empty edge line (rank 1, rank 8, file a, or file h)."""
    rooks = board.pieces(chess.ROOK, chess.WHITE)
    if not rooks:
        return False
    r_sq = next(iter(rooks))
    f_R, r_R = get_coords(r_sq)

    if r_R == 1 and is_empty_edge_line(board, "rank", 1):
        return True
    if r_R == 8 and is_empty_edge_line(board, "rank", 8):
        return True
    if f_R == 1 and is_empty_edge_line(board, "file", 1):
        return True
    if f_R == 8 and is_empty_edge_line(board, "file", 8):
        return True
    return False


def get_empty_edge_squares(board: chess.Board) -> Set[chess.Square]:
    """Get all squares belonging to empty edge lines."""
    empty_squares = set()
    if is_empty_edge_line(board, "rank", 1):
        for f in range(1, 9):
            empty_squares.add(make_square(f, 1))
    if is_empty_edge_line(board, "rank", 8):
        for f in range(1, 9):
            empty_squares.add(make_square(f, 8))
    if is_empty_edge_line(board, "file", 1):
        for r in range(1, 9):
            empty_squares.add(make_square(1, r))
    if is_empty_edge_line(board, "file", 8):
        for r in range(1, 9):
            empty_squares.add(make_square(8, r))
    return empty_squares


def farthest_edge_file(f_b: int) -> int:
    """Return 1 (a) or 8 (h) farthest from Black king's file f_b."""
    dist_a = abs(f_b - 1)
    dist_h = abs(f_b - 8)
    return 1 if dist_a > dist_h else 8


def farthest_edge_rank(r_b: int) -> int:
    """Return 1 or 8 farthest from Black king's rank r_b."""
    dist_1 = abs(r_b - 1)
    dist_8 = abs(r_b - 8)
    return 1 if dist_1 > dist_8 else 8


def king_approach_square(board: chess.Board, direction: str) -> Optional[chess.Square]:
    """Calculate king approach square. Defined only when Black is on adjacent rank/file."""
    wk = board.king(chess.WHITE)
    bk = board.king(chess.BLACK)
    rooks = board.pieces(chess.ROOK, chess.WHITE)
    if wk is None or bk is None or not rooks:
        return None
    r_sq = next(iter(rooks))
    f_w, r_w = get_coords(wk)
    f_b, r_b = get_coords(bk)
    f_R, r_R = get_coords(r_sq)

    if direction == "rank":
        # Defined only when Black is on the rank immediately next to the rook's rank
        if abs(r_b - r_R) != 1:
            return None
        # It lies on the rank immediately next to the rook's rank on our king's side
        target_r = (r_R - 1) if r_w < r_R else (r_R + 1)
        # Towards file h if Black is on files a-d (1-4), or towards file a if Black is on files e-h (5-8)
        target_f = (f_b + 1) if f_b <= 4 else (f_b - 1)
        return make_square(target_f, target_r)

    elif direction == "file":
        # Defined only when Black is on the file immediately next to the rook's file
        if abs(f_b - f_R) != 1:
            return None
        # It lies on the file immediately next to the rook's file on our king's side
        target_f = (f_R - 1) if f_w < f_R else (f_R + 1)
        # Towards rank 8 if Black is on ranks 1-4, or towards rank 1 if Black is on ranks 5-8
        target_r = (r_b + 1) if r_b <= 4 else (r_b - 1)
        return make_square(target_f, target_r)

    return None


def step_king_towards(wk_sq: chess.Square, target_sq: chess.Square) -> chess.Square:
    """Step White king towards target square according to instructions line 56-58."""
    f_w, r_w = get_coords(wk_sq)
    f_t, r_t = get_coords(target_sq)

    if f_w == f_t and r_w == r_t:
        return wk_sq
    if r_w == r_t:
        step_f = f_w + (1 if f_t > f_w else -1)
        return make_square(step_f, r_w)
    if f_w == f_t:
        step_r = r_w + (1 if r_t > r_w else -1)
        return make_square(f_w, step_r)
    # Neither is shared: step diagonally, reducing both coordinate differences
    step_f = f_w + (1 if f_t > f_w else -1)
    step_r = r_w + (1 if r_t > r_w else -1)
    return make_square(step_f, step_r)


# ---------------------------------------------------------------------------
# State Initialization and Progression
# ---------------------------------------------------------------------------

def initialize_state(board: chess.Board) -> MethodState:
    """Determine initial phase and state when starting the method."""
    if not has_half_cage(board):
        # Phase 1 entry condition: there is no half cage
        return MethodState(phase=1, next_rule="1.0")
    else:
        # Skip Phase 1, enter Phase 2: there is a half cage
        return MethodState(phase=2, direction=None, next_rule=None)


def advance_after_move(board_before: chess.Board, candidate: Candidate, black_move: Optional[chess.Move] = None) -> MethodState:
    """Compute the new MethodState after White's candidate move and Black's reply."""
    if candidate.is_terminal:
        return candidate.next_state

    # If White just played 1.1, it proceeds to Phase 2 after Black's move
    if candidate.rule == "1.1":
        # Rule 1.1 continuation: proceed to phase two
        # Entry condition check for Phase 2 ("there is a half cage") will be checked on Black's reply
        return MethodState(phase=2, direction=None, next_rule=None)

    # For rules with continuation naming a rule, continue at that rule
    return candidate.next_state


# ---------------------------------------------------------------------------
# Phase 1 Rule Implementations (instructions.md lines 105-138)
# ---------------------------------------------------------------------------

def check_rule_1_0(board: chess.Board) -> List[Candidate]:
    """1.0 Stalemate trap (*)."""
    wk = board.king(chess.WHITE)
    bk = board.king(chess.BLACK)
    rooks = board.pieces(chess.ROOK, chess.WHITE)
    if wk is None or bk is None or not rooks:
        return []
    r_sq = next(iter(rooks))
    f_w, r_w = get_coords(wk)
    f_b, r_b = get_coords(bk)
    f_R, r_R = get_coords(r_sq)

    corners = {(1, 1), (8, 1), (1, 8), (8, 8)}
    if (f_b, r_b) not in corners:
        return []

    # Opposition along bordering edge rank or file meeting at Black's corner
    # Bordering edges for (f_b, r_b):
    # rank r_b and file f_b
    is_opp_rank = (r_w == r_b and abs(f_w - f_b) == 2)
    is_opp_file = (f_w == f_b and abs(r_w - r_b) == 2)

    target_sq: Optional[chess.Square] = None
    if is_opp_rank:
        # Neighbouring parallel rank is r_b + 1 or r_b - 1
        neigh_rank = 2 if r_b == 1 else 7
        if r_R == neigh_rank:
            # Move rook straight away from shared edge line (rank r_b) to opposite empty edge line
            opp_rank = 8 if r_b == 1 else 1
            if is_empty_edge_line(board, "rank", opp_rank):
                target_sq = make_square(f_R, opp_rank)
    elif is_opp_file:
        neigh_file = 2 if f_b == 1 else 7
        if f_R == neigh_file:
            opp_file = 8 if f_b == 1 else 1
            if is_empty_edge_line(board, "file", opp_file):
                target_sq = make_square(opp_file, r_R)

    if target_sq is not None:
        mv = chess.Move(r_sq, target_sq)
        if mv in board.legal_moves:
            next_st = MethodState(phase=1, next_rule="1.1")
            return [Candidate(move=mv, rule="1.0", next_state=next_st, is_terminal=False)]
    return []


def check_rule_1_1(board: chess.Board) -> List[Candidate]:
    """1.1 Half cage now."""
    rooks = board.pieces(chess.ROOK, chess.WHITE)
    if not rooks:
        return []
    r_sq = next(iter(rooks))

    rank_candidates: List[Tuple[int, chess.Move]] = []
    file_candidates: List[Tuple[int, chess.Move]] = []

    for mv in board.legal_moves:
        if mv.from_square != r_sq:
            continue
        dest = mv.to_square
        # Safe square per instructions 1.1: "that the black king does not attack or that our king guards"
        wk = board.king(chess.WHITE)
        is_attacked_by_black = board.is_attacked_by(chess.BLACK, dest)
        is_guarded_by_white_king = (wk is not None and dest in board.attacks(wk))
        if is_attacked_by_black and not is_guarded_by_white_king:
            continue

        board.push(mv)
        if is_rank_cage(board):
            d = rank_cage_depth(board)
            if d is not None:
                rank_candidates.append((d, mv))
        if is_file_cage(board):
            d = file_cage_depth(board)
            if d is not None:
                file_candidates.append((d, mv))
        board.pop()

    chosen_moves: List[chess.Move] = []
    min_rank_moves: List[chess.Move] = []
    min_file_moves: List[chess.Move] = []

    if rank_candidates:
        min_d = min(d for d, _ in rank_candidates)
        min_rank_moves = [m for d, m in rank_candidates if d == min_d]
    if file_candidates:
        min_d = min(d for d, _ in file_candidates)
        min_file_moves = [m for d, m in file_candidates if d == min_d]

    # Combine per instructions:
    # If both rank cages and file cages can be made, make either smallest rank or smallest file
    chosen_moves = list(set(min_rank_moves + min_file_moves))
    if not chosen_moves:
        return []

    # Then after any Black move, proceed to phase two
    next_st = MethodState(phase=2, direction=None, next_rule=None, proceed_to_phase=2)
    return [Candidate(move=m, rule="1.1", next_state=next_st, is_terminal=False) for m in chosen_moves]


def check_rule_1_2(board: chess.Board) -> List[Candidate]:
    """1.2 Enter an empty edge line."""
    if is_rook_on_empty_edge_line(board):
        return []
    rooks = board.pieces(chess.ROOK, chess.WHITE)
    if not rooks:
        return []
    r_sq = next(iter(rooks))

    empty_squares = get_empty_edge_squares(board)
    candidates = []
    for mv in board.legal_moves:
        if mv.from_square != r_sq:
            continue
        dest = mv.to_square
        if dest in empty_squares and not board.is_attacked_by(chess.BLACK, dest):
            next_st = MethodState(phase=1, next_rule="1.1")
            candidates.append(Candidate(move=mv, rule="1.2", next_state=next_st, is_terminal=False))
    return candidates


def check_rule_1_3(board: chess.Board) -> List[Candidate]:
    """1.3 Go to a corner."""
    rooks = board.pieces(chess.ROOK, chess.WHITE)
    if not rooks:
        return []
    r_sq = next(iter(rooks))
    corners = {chess.A1, chess.H1, chess.A8, chess.H8}
    if r_sq in corners:
        return []

    candidates = []
    for mv in board.legal_moves:
        if mv.from_square != r_sq:
            continue
        dest = mv.to_square
        if dest in corners and not board.is_attacked_by(chess.BLACK, dest):
            next_st = MethodState(phase=1, next_rule="1.1")
            candidates.append(Candidate(move=mv, rule="1.3", next_state=next_st, is_terminal=False))
    return candidates


def check_rule_1_4(board: chess.Board) -> List[Candidate]:
    """1.4 Go to another corner."""
    rooks = board.pieces(chess.ROOK, chess.WHITE)
    if not rooks:
        return []
    r_sq = next(iter(rooks))
    corners = {chess.A1, chess.H1, chess.A8, chess.H8}
    other_corners = corners - {r_sq}

    candidates = []
    for mv in board.legal_moves:
        if mv.from_square != r_sq:
            continue
        dest = mv.to_square
        if dest in other_corners and not board.is_attacked_by(chess.BLACK, dest):
            next_st = MethodState(phase=1, next_rule="1.1")
            candidates.append(Candidate(move=mv, rule="1.4", next_state=next_st, is_terminal=False))
    return candidates


# ---------------------------------------------------------------------------
# Phase 2 Rank Instructions (instructions.md lines 156-178)
# ---------------------------------------------------------------------------

def check_rule_2_R1(board: chess.Board) -> List[Candidate]:
    """2.R1 Tighten the half cage (*)."""
    curr_d = rank_cage_depth(board)
    if curr_d is None:
        return []
    rooks = board.pieces(chess.ROOK, chess.WHITE)
    if not rooks:
        return []
    r_sq = next(iter(rooks))

    tightening_moves: List[Tuple[int, chess.Move]] = []
    for mv in board.legal_moves:
        if mv.from_square != r_sq:
            continue
        dest = mv.to_square
        if board.is_attacked_by(chess.BLACK, dest):
            continue
        board.push(mv)
        if is_rank_cage(board):
            d = rank_cage_depth(board)
            if d is not None and d < curr_d:
                tightening_moves.append((d, mv))
        board.pop()

    if not tightening_moves:
        return []
    min_d = min(d for d, _ in tightening_moves)
    best_moves = [m for d, m in tightening_moves if d == min_d]
    next_st = MethodState(phase=2, direction="rank", next_rule="2.R1")
    return [Candidate(move=m, rule="2.R1", next_state=next_st, is_terminal=False) for m in best_moves]


def check_rule_2_R2(board: chess.Board) -> List[Candidate]:
    """2.R2 Tightening square attacked (*)."""
    curr_d = rank_cage_depth(board)
    if curr_d is None:
        return []
    bk = board.king(chess.BLACK)
    rooks = board.pieces(chess.ROOK, chess.WHITE)
    if bk is None or not rooks:
        return []
    r_sq = next(iter(rooks))
    f_b, r_b = get_coords(bk)
    f_R, r_R = get_coords(r_sq)

    step_r = r_R + (1 if r_b > r_R else -1)
    if not (1 <= step_r <= 8):
        return []
    sq_step = make_square(f_R, step_r)

    # Would moving rook one square along its file towards Black tighten the half cage?
    # Temporarily place rook at sq_step and test if rank cage forms with depth < curr_d
    # Note: we check if square is empty or if king stands there
    piece_at_dest = board.piece_at(sq_step)
    if piece_at_dest is not None and piece_at_dest.piece_type == chess.KING:
        # Cannot move rook onto a king's square to tighten cage
        would_tighten = False
    else:
        board.remove_piece_at(r_sq)
        board.set_piece_at(sq_step, chess.Piece(chess.ROOK, chess.WHITE))
        would_tighten = is_rank_cage(board) and (rank_cage_depth(board) or 99) < curr_d
        board.remove_piece_at(sq_step)
        board.set_piece_at(r_sq, chess.Piece(chess.ROOK, chess.WHITE))

    if would_tighten and board.is_attacked_by(chess.BLACK, sq_step):
        farthest_f = farthest_edge_file(f_b)
        dest_sq = make_square(farthest_f, r_R)
        mv = chess.Move(r_sq, dest_sq)
        if mv in board.legal_moves:
            next_st = MethodState(phase=2, direction="rank", next_rule="2.R1")
            return [Candidate(move=mv, rule="2.R2", next_state=next_st, is_terminal=False)]
    return []


def check_rule_2_R3(board: chess.Board) -> List[Candidate]:
    """2.R3 Evade rook (*)."""
    bk = board.king(chess.BLACK)
    rooks = board.pieces(chess.ROOK, chess.WHITE)
    if bk is None or not rooks:
        return []
    r_sq = next(iter(rooks))
    if not board.is_attacked_by(chess.BLACK, r_sq):
        return []

    f_b, _ = get_coords(bk)
    f_R, r_R = get_coords(r_sq)
    farthest_f = farthest_edge_file(f_b)
    dest_sq = make_square(farthest_f, r_R)
    mv = chess.Move(r_sq, dest_sq)
    if mv in board.legal_moves:
        next_st = MethodState(phase=2, direction="rank", next_rule="2.R1")
        return [Candidate(move=mv, rule="2.R3", next_state=next_st, is_terminal=False)]
    return []


def check_rule_2_R4(board: chess.Board) -> List[Candidate]:
    """2.R4 Check (*)."""
    wk = board.king(chess.WHITE)
    bk = board.king(chess.BLACK)
    rooks = board.pieces(chess.ROOK, chess.WHITE)
    if wk is None or bk is None or not rooks:
        return []
    r_sq = next(iter(rooks))
    f_w, r_w = get_coords(wk)
    f_b, r_b = get_coords(bk)
    f_R, r_R = get_coords(r_sq)

    # In rank play the kings share a file with one square between them
    is_opp = (f_w == f_b and abs(r_w - r_b) == 2)
    if not is_opp:
        return []

    # Move rook along its file onto Black king's rank
    dest_sq = make_square(f_R, r_b)
    mv = chess.Move(r_sq, dest_sq)
    if mv in board.legal_moves:
        # A check on rank 1 or rank 8 is mate
        is_term = (r_b in (1, 8))
        next_st = MethodState(phase=2, direction="rank", next_rule="2.R1")
        return [Candidate(move=mv, rule="2.R4", next_state=next_st, is_terminal=is_term)]
    return []


def check_rule_2_R5(board: chess.Board) -> List[Candidate]:
    """2.R5 King approach (*)."""
    wk = board.king(chess.WHITE)
    bk = board.king(chess.BLACK)
    rooks = board.pieces(chess.ROOK, chess.WHITE)
    if wk is None or bk is None or not rooks:
        return []
    r_sq = next(iter(rooks))
    _, r_b = get_coords(bk)
    _, r_R = get_coords(r_sq)

    # Defined only when Black is on the rank immediately next to the rook's rank
    if abs(r_b - r_R) != 1:
        raise InstructionGapError("2.R5", "King approach square undefined when Black is not on adjacent rank", board.fen())

    target_sq = king_approach_square(board, "rank")
    if target_sq is None:
        raise InstructionGapError("2.R5", "Failed to compute king approach square", board.fen())

    if wk == target_sq:
        # Our king is already on it; rule supplies no candidate
        return []

    dest_sq = step_king_towards(wk, target_sq)
    mv = chess.Move(wk, dest_sq)
    if mv in board.legal_moves:
        next_st = MethodState(phase=2, direction="rank", next_rule="2.R1")
        return [Candidate(move=mv, rule="2.R5", next_state=next_st, is_terminal=False)]
    return []


def check_rule_2_R6(board: chess.Board) -> List[Candidate]:
    """2.R6 Wait (*)."""
    bk = board.king(chess.BLACK)
    rooks = board.pieces(chess.ROOK, chess.WHITE)
    if bk is None or not rooks:
        return []
    r_sq = next(iter(rooks))
    f_b, _ = get_coords(bk)
    f_R, r_R = get_coords(r_sq)

    farthest_f = farthest_edge_file(f_b)
    if f_R != farthest_f:
        dest_sq = make_square(farthest_f, r_R)
    else:
        # One square inward instead: away from board edge towards interior
        inward_f = 2 if farthest_f == 1 else 7
        dest_sq = make_square(inward_f, r_R)

    mv = chess.Move(r_sq, dest_sq)
    if mv in board.legal_moves:
        next_st = MethodState(phase=2, direction="rank", next_rule="2.R1")
        return [Candidate(move=mv, rule="2.R6", next_state=next_st, is_terminal=False)]
    return []


# ---------------------------------------------------------------------------
# Phase 2 File Instructions (instructions.md lines 180-200)
# ---------------------------------------------------------------------------

def check_rule_2_F1(board: chess.Board) -> List[Candidate]:
    """2.F1 Tighten the half cage (*)."""
    curr_d = file_cage_depth(board)
    if curr_d is None:
        return []
    rooks = board.pieces(chess.ROOK, chess.WHITE)
    if not rooks:
        return []
    r_sq = next(iter(rooks))

    tightening_moves: List[Tuple[int, chess.Move]] = []
    for mv in board.legal_moves:
        if mv.from_square != r_sq:
            continue
        dest = mv.to_square
        if board.is_attacked_by(chess.BLACK, dest):
            continue
        board.push(mv)
        if is_file_cage(board):
            d = file_cage_depth(board)
            if d is not None and d < curr_d:
                tightening_moves.append((d, mv))
        board.pop()

    if not tightening_moves:
        return []
    min_d = min(d for d, _ in tightening_moves)
    best_moves = [m for d, m in tightening_moves if d == min_d]
    next_st = MethodState(phase=2, direction="file", next_rule="2.F1")
    return [Candidate(move=m, rule="2.F1", next_state=next_st, is_terminal=False) for m in best_moves]


def check_rule_2_F2(board: chess.Board) -> List[Candidate]:
    """2.F2 Tightening square attacked (*)."""
    curr_d = file_cage_depth(board)
    if curr_d is None:
        return []
    bk = board.king(chess.BLACK)
    rooks = board.pieces(chess.ROOK, chess.WHITE)
    if bk is None or not rooks:
        return []
    r_sq = next(iter(rooks))
    f_b, r_b = get_coords(bk)
    f_R, r_R = get_coords(r_sq)

    step_f = f_R + (1 if f_b > f_R else -1)
    if not (1 <= step_f <= 8):
        return []
    sq_step = make_square(step_f, r_R)

    piece_at_dest = board.piece_at(sq_step)
    if piece_at_dest is not None and piece_at_dest.piece_type == chess.KING:
        would_tighten = False
    else:
        board.remove_piece_at(r_sq)
        board.set_piece_at(sq_step, chess.Piece(chess.ROOK, chess.WHITE))
        would_tighten = is_file_cage(board) and (file_cage_depth(board) or 99) < curr_d
        board.remove_piece_at(sq_step)
        board.set_piece_at(r_sq, chess.Piece(chess.ROOK, chess.WHITE))

    if would_tighten and board.is_attacked_by(chess.BLACK, sq_step):
        farthest_r = farthest_edge_rank(r_b)
        dest_sq = make_square(f_R, farthest_r)
        mv = chess.Move(r_sq, dest_sq)
        if mv in board.legal_moves:
            next_st = MethodState(phase=2, direction="file", next_rule="2.F1")
            return [Candidate(move=mv, rule="2.F2", next_state=next_st, is_terminal=False)]
    return []


def check_rule_2_F3(board: chess.Board) -> List[Candidate]:
    """2.F3 Evade rook (*)."""
    bk = board.king(chess.BLACK)
    rooks = board.pieces(chess.ROOK, chess.WHITE)
    if bk is None or not rooks:
        return []
    r_sq = next(iter(rooks))
    if not board.is_attacked_by(chess.BLACK, r_sq):
        return []

    _, r_b = get_coords(bk)
    f_R, _ = get_coords(r_sq)
    farthest_r = farthest_edge_rank(r_b)
    dest_sq = make_square(f_R, farthest_r)
    mv = chess.Move(r_sq, dest_sq)
    if mv in board.legal_moves:
        next_st = MethodState(phase=2, direction="file", next_rule="2.F1")
        return [Candidate(move=mv, rule="2.F3", next_state=next_st, is_terminal=False)]
    return []


def check_rule_2_F4(board: chess.Board) -> List[Candidate]:
    """2.F4 Check (*)."""
    wk = board.king(chess.WHITE)
    bk = board.king(chess.BLACK)
    rooks = board.pieces(chess.ROOK, chess.WHITE)
    if wk is None or bk is None or not rooks:
        return []
    r_sq = next(iter(rooks))
    f_w, r_w = get_coords(wk)
    f_b, r_b = get_coords(bk)
    f_R, r_R = get_coords(r_sq)

    # In file play the kings share a rank with one square between them
    is_opp = (r_w == r_b and abs(f_w - f_b) == 2)
    if not is_opp:
        return []

    # Move rook along its rank onto Black king's file
    dest_sq = make_square(f_b, r_R)
    mv = chess.Move(r_sq, dest_sq)
    if mv in board.legal_moves:
        # A check on the a-file or h-file is mate
        is_term = (f_b in (1, 8))
        next_st = MethodState(phase=2, direction="file", next_rule="2.F1")
        return [Candidate(move=mv, rule="2.F4", next_state=next_st, is_terminal=is_term)]
    return []


def check_rule_2_F5(board: chess.Board) -> List[Candidate]:
    """2.F5 King approach (*)."""
    wk = board.king(chess.WHITE)
    bk = board.king(chess.BLACK)
    rooks = board.pieces(chess.ROOK, chess.WHITE)
    if wk is None or bk is None or not rooks:
        return []
    r_sq = next(iter(rooks))
    f_b, _ = get_coords(bk)
    f_R, _ = get_coords(r_sq)

    if abs(f_b - f_R) != 1:
        raise InstructionGapError("2.F5", "King approach square undefined when Black is not on adjacent file", board.fen())

    target_sq = king_approach_square(board, "file")
    if target_sq is None:
        raise InstructionGapError("2.F5", "Failed to compute king approach square", board.fen())

    if wk == target_sq:
        return []

    dest_sq = step_king_towards(wk, target_sq)
    mv = chess.Move(wk, dest_sq)
    if mv in board.legal_moves:
        next_st = MethodState(phase=2, direction="file", next_rule="2.F1")
        return [Candidate(move=mv, rule="2.F5", next_state=next_st, is_terminal=False)]
    return []


def check_rule_2_F6(board: chess.Board) -> List[Candidate]:
    """2.F6 Wait (*)."""
    bk = board.king(chess.BLACK)
    rooks = board.pieces(chess.ROOK, chess.WHITE)
    if bk is None or not rooks:
        return []
    r_sq = next(iter(rooks))
    _, r_b = get_coords(bk)
    f_R, r_R = get_coords(r_sq)

    farthest_r = farthest_edge_rank(r_b)
    if r_R != farthest_r:
        dest_sq = make_square(f_R, farthest_r)
    else:
        inward_r = 2 if farthest_r == 1 else 7
        dest_sq = make_square(f_R, inward_r)

    mv = chess.Move(r_sq, dest_sq)
    if mv in board.legal_moves:
        next_st = MethodState(phase=2, direction="file", next_rule="2.F1")
        return [Candidate(move=mv, rule="2.F6", next_state=next_st, is_terminal=False)]
    return []


# ---------------------------------------------------------------------------
# Master Candidate Selection Engine
# ---------------------------------------------------------------------------

PHASE_1_RULES = [
    ("1.0", check_rule_1_0),
    ("1.1", check_rule_1_1),
    ("1.2", check_rule_1_2),
    ("1.3", check_rule_1_3),
    ("1.4", check_rule_1_4),
]

PHASE_2_RANK_RULES = [
    ("2.R1", check_rule_2_R1),
    ("2.R2", check_rule_2_R2),
    ("2.R3", check_rule_2_R3),
    ("2.R4", check_rule_2_R4),
    ("2.R5", check_rule_2_R5),
    ("2.R6", check_rule_2_R6),
]

PHASE_2_FILE_RULES = [
    ("2.F1", check_rule_2_F1),
    ("2.F2", check_rule_2_F2),
    ("2.F3", check_rule_2_F3),
    ("2.F4", check_rule_2_F4),
    ("2.F5", check_rule_2_F5),
    ("2.F6", check_rule_2_F6),
]


def select_candidates(board: chess.Board, state: Optional[MethodState] = None) -> List[Candidate]:
    """Return every permitted candidate move allowed by instructions at this point.

    Raises InstructionGapError if an undefined condition or rule gap is reached.
    """
    if board.is_checkmate() or board.is_stalemate():
        return []

    # Handle memory initialization if starting from raw board
    if state is None:
        state = initialize_state(board)

    # If pending phase transition to Phase 2 (e.g. after 1.1)
    if state.proceed_to_phase == 2:
        if not has_half_cage(board):
            raise InstructionGapError("1.1", "Proceeded to Phase 2 but no half cage exists after Black's move", board.fen())
        state = MethodState(phase=2, direction=None, next_rule=None)

    # ---------------------------------------------------------
    # Phase 1 Execution
    # ---------------------------------------------------------
    if state.phase == 1:
        start_rule = state.next_rule or "1.0"
        rule_started = False
        for rule_name, rule_fn in PHASE_1_RULES:
            if not rule_started:
                if rule_name == start_rule:
                    rule_started = True
                else:
                    continue
            candidates = rule_fn(board)
            if candidates:
                return candidates

        raise InstructionGapError("Phase 1", "No Phase 1 rule supplied a candidate move", board.fen())

    # ---------------------------------------------------------
    # Phase 2 Execution
    # ---------------------------------------------------------
    elif state.phase == 2:
        # Check entry condition if newly entering Phase 2
        if not has_half_cage(board):
            raise InstructionGapError("Phase 2 Entry", "Phase 2 entered or active but no half cage exists", board.fen())

        # Direction selection before first move in Phase 2
        chosen_directions: List[str] = []
        if state.direction is not None:
            chosen_directions = [state.direction]
        else:
            has_rank = is_rank_cage(board)
            has_file = is_file_cage(board)
            if has_rank and not has_file:
                chosen_directions = ["rank"]
            elif has_file and not has_rank:
                chosen_directions = ["file"]
            elif has_rank and has_file:
                # If both half cages exist, choose either direction -> return candidates for both
                chosen_directions = ["rank", "file"]
            else:
                raise InstructionGapError("Phase 2 Direction", "Neither rank cage nor file cage exists on direction selection", board.fen())

        all_candidates: List[Candidate] = []

        for d in chosen_directions:
            rule_list = PHASE_2_RANK_RULES if d == "rank" else PHASE_2_FILE_RULES
            start_rule = state.next_rule or ("2.R1" if d == "rank" else "2.F1")
            rule_started = False
            for rule_name, rule_fn in rule_list:
                if not rule_started:
                    if rule_name == start_rule:
                        rule_started = True
                    else:
                        continue
                candidates = rule_fn(board)
                if candidates:
                    all_candidates.extend(candidates)
                    break  # Use the first rule that supplies a candidate for this direction

        if all_candidates:
            return all_candidates

        raise InstructionGapError("Phase 2", f"No Phase 2 rule supplied a candidate move (directions={chosen_directions})", board.fen())

    raise InstructionGapError("Unknown Phase", f"Invalid phase {state.phase}", board.fen())


def get_candidates(board: chess.Board, state: Optional[MethodState] = None) -> CandidateResult:
    """Safe wrapper returning CandidateResult without raising InstructionGapError."""
    try:
        cands = select_candidates(board, state)
        rule_name = cands[0].rule if cands else None
        return CandidateResult(candidates=cands, selected_rule=rule_name)
    except InstructionGapError as e:
        return CandidateResult(candidates=[], gap=str(e), selected_rule=e.rule)
