"""
KRK Half-Board Method Independent Implementation
=================================================
Implements the rules of KRK half-board literally from instructions.md.
Uses python-chess strictly for chess legality and board representation.
"""

from dataclasses import dataclass
from typing import List, Optional, Tuple, Dict, Any
import chess


@dataclass
class KRKState:
    phase: Optional[int] = None           # 0, 1, or 2
    direction: Optional[str] = None       # 'rank' or 'file' (Phase 2 persistent memory)
    continuation_rule: Optional[str] = None  # Referred rule to resume checking at
    manoeuvre_rule: Optional[str] = None  # Rule owning active manoeuvre (e.g. '0.1', '0.2', '2.R5', '2.F5')
    manoeuvre_step: Optional[int] = None  # 1-based step in active manoeuvre


# ---------------------------------------------------------------------------
# Definitions & Helpers
# ---------------------------------------------------------------------------

def kings_opposition(board: chess.Board) -> bool:
    """
    Opposition: The kings share a rank or file with one square between them.
    """
    wk = board.king(chess.WHITE)
    bk = board.king(chess.BLACK)
    if wk is None or bk is None:
        return False
    wf, wr = chess.square_file(wk), chess.square_rank(wk)
    bf, br = chess.square_file(bk), chess.square_rank(bk)
    return (wf == bf and abs(wr - br) == 2) or (wr == br and abs(wf - bf) == 2)


def get_white_rook(board: chess.Board) -> Optional[int]:
    rooks = board.pieces(chess.ROOK, chess.WHITE)
    if not rooks:
        return None
    return list(rooks)[0]


def rank_cage(board: chess.Board) -> Optional[int]:
    """
    Rank cage: When Black's king and our king are on opposite sides of the rook's rank,
    we call the ranks on Black's king's side, including the rook's rank, the rank cage.
    Depth: The number of ranks in a rank cage.
    Returns depth if rank cage exists, else None.
    """
    wk = board.king(chess.WHITE)
    bk = board.king(chess.BLACK)
    wr = get_white_rook(board)
    if wk is None or bk is None or wr is None:
        return None
    wr_rank = chess.square_rank(wr)
    wk_rank = chess.square_rank(wk)
    bk_rank = chess.square_rank(bk)

    if wk_rank < wr_rank < bk_rank:
        # Black king's side is wr_rank .. 7
        return 8 - wr_rank
    elif bk_rank < wr_rank < wk_rank:
        # Black king's side is 0 .. wr_rank
        return wr_rank + 1
    return None


def file_cage(board: chess.Board) -> Optional[int]:
    """
    File cage: When Black's king and our king are on opposite sides of the rook's file,
    we call the files on Black's king's side, including the rook's file, the file cage.
    Depth: The number of files in a file cage.
    Returns depth if file cage exists, else None.
    """
    wk = board.king(chess.WHITE)
    bk = board.king(chess.BLACK)
    wr = get_white_rook(board)
    if wk is None or bk is None or wr is None:
        return None
    wr_file = chess.square_file(wr)
    wk_file = chess.square_file(wk)
    bk_file = chess.square_file(bk)

    if wk_file < wr_file < bk_file:
        # Black king's side is wr_file .. 7
        return 8 - wr_file
    elif bk_file < wr_file < wk_file:
        # Black king's side is 0 .. wr_file
        return wr_file + 1
    return None


def has_half_cage(board: chess.Board) -> bool:
    """Half cage: A rank cage or a file cage."""
    return (rank_cage(board) is not None) or (file_cage(board) is not None)


def king_free_edge_line(board: chess.Board, line_type: str, line_index: int) -> bool:
    """
    King-free edge line: One of the four outer lines - rank 1, rank 8, the a-file or the h-file -
    with neither king standing on it. Each line includes its two corner squares.
    """
    wk = board.king(chess.WHITE)
    bk = board.king(chess.BLACK)
    if wk is None or bk is None:
        return False
    if line_type == 'rank':
        return chess.square_rank(wk) != line_index and chess.square_rank(bk) != line_index
    elif line_type == 'file':
        return chess.square_file(wk) != line_index and chess.square_file(bk) != line_index
    return False


def is_square_on_king_free_edge_line(board: chess.Board, sq: int) -> bool:
    f, r = chess.square_file(sq), chess.square_rank(sq)
    if r == 0 and king_free_edge_line(board, 'rank', 0):
        return True
    if r == 7 and king_free_edge_line(board, 'rank', 7):
        return True
    if f == 0 and king_free_edge_line(board, 'file', 0):
        return True
    if f == 7 and king_free_edge_line(board, 'file', 7):
        return True
    return False


def king_approach_square(board: chess.Board, direction: str) -> Optional[int]:
    """
    King approach square:
    For rank play: defined only when Black's king is on a rank immediately next to the rook's rank.
    1. Find square on Black's king's file, on rank immediately next to rook's rank on opposite side from Black king.
    2. Neighbouring square on that rank towards file h if Black king on files a-d, or towards file a if on files e-h.

    For file play: defined only when Black's king is on a file immediately next to the rook's file.
    1. Find square on Black's king's rank, on file immediately next to rook's file on opposite side from Black king.
    2. Neighbouring square on that file towards rank 8 if Black king on ranks 1-4, or towards rank 1 if on ranks 5-8.
    """
    bk = board.king(chess.BLACK)
    wr = get_white_rook(board)
    if bk is None or wr is None:
        return None
    bk_file, bk_rank = chess.square_file(bk), chess.square_rank(bk)
    wr_file, wr_rank = chess.square_file(wr), chess.square_rank(wr)

    if direction == 'rank':
        if abs(bk_rank - wr_rank) != 1:
            return None  # Strictly defined only when immediately next
        # Rank on opposite side from Black king
        target_rank = wr_rank - 1 if bk_rank > wr_rank else wr_rank + 1
        if bk_file <= 3:  # files a-d (0..3) -> towards h (+1)
            target_file = bk_file + 1
        else:             # files e-h (4..7) -> towards a (-1)
            target_file = bk_file - 1
        return chess.square(target_file, target_rank)

    elif direction == 'file':
        if abs(bk_file - wr_file) != 1:
            return None  # Strictly defined only when immediately next
        # File on opposite side from Black king
        target_file = wr_file - 1 if bk_file > wr_file else wr_file + 1
        if bk_rank <= 3:  # ranks 1-4 (0..3) -> towards rank 8 (+1)
            target_rank = bk_rank + 1
        else:             # ranks 5-8 (4..7) -> towards rank 1 (-1)
            target_rank = bk_rank - 1
        return chess.square(target_file, target_rank)

    return None


def move_king_towards_square(board: chess.Board, target_square: int) -> Optional[chess.Move]:
    """
    Moving our king towards a square:
    Step towards it along the shared rank or file. If neither is shared,
    step diagonally, reducing both coordinate differences.
    """
    wk = board.king(chess.WHITE)
    if wk is None:
        return None
    wf, wr = chess.square_file(wk), chess.square_rank(wk)
    tf, tr = chess.square_file(target_square), chess.square_rank(target_square)

    if wf == tf:
        step_f = wf
        step_r = wr + (1 if tr > wr else -1)
    elif wr == tr:
        step_f = wf + (1 if tf > wf else -1)
        step_r = wr
    else:
        step_f = wf + (1 if tf > wf else -1)
        step_r = wr + (1 if tr > wr else -1)

    step_sq = chess.square(step_f, step_r)
    mv = chess.Move(wk, step_sq)
    return mv


# ---------------------------------------------------------------------------
# Phase Entry Checks
# ---------------------------------------------------------------------------

def phase_0_entry(board: chess.Board) -> bool:
    """
    Phase zero: stalemate prevention
    Enter if: Black's king is in a corner, the kings are in opposition, and
    either the kings share a file and the rook stands on the neighbouring file,
    or the kings share a rank and the rook stands on the neighbouring rank.
    """
    bk = board.king(chess.BLACK)
    wk = board.king(chess.WHITE)
    wr = get_white_rook(board)
    if bk is None or wk is None or wr is None:
        return False
    if bk not in (chess.A1, chess.A8, chess.H1, chess.H8):
        return False
    if not kings_opposition(board):
        return False

    bk_file, bk_rank = chess.square_file(bk), chess.square_rank(bk)
    wk_file, wk_rank = chess.square_file(wk), chess.square_rank(wk)
    wr_file, wr_rank = chess.square_file(wr), chess.square_rank(wr)

    share_file = (wk_file == bk_file and abs(wr_file - bk_file) == 1)
    share_rank = (wk_rank == bk_rank and abs(wr_rank - bk_rank) == 1)
    return share_file or share_rank


def phase_1_entry(board: chess.Board) -> bool:
    """Phase one: build a half cage. Enter if: there is no half cage."""
    return not has_half_cage(board)


def phase_2_entry(board: chess.Board) -> bool:
    """Phase two: shrink the half cage and mate. Enter if: there is a half cage."""
    return has_half_cage(board)


# ---------------------------------------------------------------------------
# Core Rule Implementations
# ---------------------------------------------------------------------------

def rule_0_1_step(board: chess.Board, step: int) -> Tuple[List[chess.Move], Optional[str]]:
    """0.1 Stalemate prevention - sharing a file (manoeuvre)."""
    bk = board.king(chess.BLACK)
    wr = get_white_rook(board)
    wk = board.king(chess.WHITE)
    if wr is None or bk is None or wk is None:
        return [], "Missing piece"
    wr_file, wr_rank = chess.square_file(wr), chess.square_rank(wr)
    bk_file, bk_rank = chess.square_file(bk), chess.square_rank(bk)

    if step == 1:
        # Move rook along its rank one square further from kings' file.
        df = 1 if wr_file > bk_file else -1
        target_file = wr_file + df
        if not (0 <= target_file <= 7):
            return [], "Target off board"
        mv = chess.Move(wr, chess.square(target_file, wr_rank))
        return [mv], None
    elif step == 2:
        # Move rook one square along its file farther from Black king's rank.
        # If that would leave the board, move it one square the other way instead.
        dr = 1 if wr_rank > bk_rank else -1
        target_rank = wr_rank + dr
        if not (0 <= target_rank <= 7):
            target_rank = wr_rank - dr
        mv = chess.Move(wr, chess.square(wr_file, target_rank))
        return [mv], None
    elif step == 3:
        # Move rook along its file onto Black king's rank: mate.
        mv = chess.Move(wr, chess.square(wr_file, bk_rank))
        return [mv], None
    return [], f"Invalid manoeuvre step {step}"


def rule_0_2_step(board: chess.Board, step: int) -> Tuple[List[chess.Move], Optional[str]]:
    """0.2 Stalemate prevention - sharing a rank (manoeuvre)."""
    bk = board.king(chess.BLACK)
    wr = get_white_rook(board)
    wk = board.king(chess.WHITE)
    if wr is None or bk is None or wk is None:
        return [], "Missing piece"
    wr_file, wr_rank = chess.square_file(wr), chess.square_rank(wr)
    bk_file, bk_rank = chess.square_file(bk), chess.square_rank(bk)

    if step == 1:
        # Move rook along its file one square further from kings' rank.
        dr = 1 if wr_rank > bk_rank else -1
        target_rank = wr_rank + dr
        if not (0 <= target_rank <= 7):
            return [], "Target off board"
        mv = chess.Move(wr, chess.square(wr_file, target_rank))
        return [mv], None
    elif step == 2:
        # Move rook one square along its rank farther from Black king's file.
        # If that would leave the board, move it one square the other way instead.
        df = 1 if wr_file > bk_file else -1
        target_file = wr_file + df
        if not (0 <= target_file <= 7):
            target_file = wr_file - df
        mv = chess.Move(wr, chess.square(target_file, wr_rank))
        return [mv], None
    elif step == 3:
        # Move rook along its rank onto Black king's file: mate.
        mv = chess.Move(wr, chess.square(bk_file, wr_rank))
        return [mv], None
    return [], f"Invalid manoeuvre step {step}"


def evaluate_phase_1_rules(board: chess.Board, start_rule: str = '1.1') -> Tuple[Optional[str], List[chess.Move], Optional[str]]:
    """
    Evaluates rules of Phase 1 in order starting from start_rule.
    Returns (rule_name, candidate_moves, error_message).
    """
    rules_order = ['1.1', '1.2', '1.3', '1.4']
    if start_rule in rules_order:
        rules_to_check = rules_order[rules_order.index(start_rule):]
    else:
        rules_to_check = rules_order

    wr = get_white_rook(board)
    bk = board.king(chess.BLACK)
    wk = board.king(chess.WHITE)
    if wr is None or bk is None or wk is None:
        return None, [], "Missing pieces"

    for r in rules_to_check:
        if r == '1.1':
            # 1.1 Half cage now. If rook can make a half cage by moving to a square
            # that Black king does not attack or that our king guards, make the smallest
            # rank cage or smallest file cage such a move can make. If both can be made,
            # either may be chosen, even when their depths differ.
            rank_cands: Dict[int, List[chess.Move]] = {}
            file_cands: Dict[int, List[chess.Move]] = {}

            for mv in board.legal_moves:
                if mv.from_square == wr:
                    to_sq = mv.to_square
                    # square condition: Black king does not attack or our king guards
                    not_attacked = not board.is_attacked_by(chess.BLACK, to_sq)
                    guarded = board.is_attacked_by(chess.WHITE, to_sq)
                    if not_attacked or guarded:
                        b_after = board.copy(stack=False)
                        b_after.push(mv)
                        rd = rank_cage(b_after)
                        fd = file_cage(b_after)
                        if rd is not None:
                            rank_cands.setdefault(rd, []).append(mv)
                        if fd is not None:
                            file_cands.setdefault(fd, []).append(mv)

            candidates: List[chess.Move] = []
            if rank_cands:
                min_rd = min(rank_cands.keys())
                candidates.extend(rank_cands[min_rd])
            if file_cands:
                min_fd = min(file_cands.keys())
                candidates.extend(file_cands[min_fd])

            if candidates:
                # Deduplicate if a move makes both minimal cages
                unique_cands = list(dict.fromkeys(candidates))
                return '1.1', unique_cands, None

        elif r == '1.2':
            # 1.2 Reach a king-free edge line. If rook is not on a king-free edge line
            # and can move to a king-free edge line where Black king does not attack it,
            # move it to any such square, including a corner.
            if not is_square_on_king_free_edge_line(board, wr):
                candidates = []
                for mv in board.legal_moves:
                    if mv.from_square == wr:
                        to_sq = mv.to_square
                        if is_square_on_king_free_edge_line(board, to_sq):
                            if not board.is_attacked_by(chess.BLACK, to_sq):
                                candidates.append(mv)
                if candidates:
                    return '1.2', candidates, None

        elif r == '1.3':
            # 1.3 Go to a corner. If rook is not in a corner, move it to a corner
            # where Black king does not attack it.
            corners = (chess.A1, chess.A8, chess.H1, chess.H8)
            if wr not in corners:
                candidates = []
                for mv in board.legal_moves:
                    if mv.from_square == wr and mv.to_square in corners:
                        if not board.is_attacked_by(chess.BLACK, mv.to_square):
                            candidates.append(mv)
                if candidates:
                    return '1.3', candidates, None

        elif r == '1.4':
            # 1.4 Go to another corner. Move rook to another corner where Black king
            # does not attack it.
            corners = (chess.A1, chess.A8, chess.H1, chess.H8)
            candidates = []
            for mv in board.legal_moves:
                if mv.from_square == wr and mv.to_square in corners and mv.to_square != wr:
                    if not board.is_attacked_by(chess.BLACK, mv.to_square):
                        candidates.append(mv)
            if candidates:
                return '1.4', candidates, None

    return None, [], "Phase 1: No rule supplied a candidate"


def evaluate_phase_2_rules(board: chess.Board, direction: str, start_rule: str) -> Tuple[Optional[str], List[chess.Move], Optional[str]]:
    """
    Evaluates rules of Phase 2 (rank or file) in order starting from start_rule.
    """
    wr = get_white_rook(board)
    bk = board.king(chess.BLACK)
    wk = board.king(chess.WHITE)
    if wr is None or bk is None or wk is None:
        return None, [], "Missing pieces"

    wr_file, wr_rank = chess.square_file(wr), chess.square_rank(wr)
    bk_file, bk_rank = chess.square_file(bk), chess.square_rank(bk)
    wk_file, wk_rank = chess.square_file(wk), chess.square_rank(wk)

    if direction == 'rank':
        rules_order = ['2.R1', '2.R2', '2.R3', '2.R4', '2.R5', '2.R6', '2.R7']
        rules_to_check = rules_order[rules_order.index(start_rule):] if start_rule in rules_order else rules_order

        curr_depth = rank_cage(board)

        for r in rules_to_check:
            if r == '2.R1':
                # 2.R1 Tighten the rank cage. * If you can tighten the rank cage by moving
                # the rook to a square Black king does not attack, tighten as much as possible.
                cands_by_depth: Dict[int, List[chess.Move]] = {}
                if curr_depth is not None:
                    for mv in board.legal_moves:
                        if mv.from_square == wr:
                            if not board.is_attacked_by(chess.BLACK, mv.to_square):
                                b_after = board.copy(stack=False)
                                b_after.push(mv)
                                new_d = rank_cage(b_after)
                                if new_d is not None and new_d < curr_depth:
                                    cands_by_depth.setdefault(new_d, []).append(mv)
                if cands_by_depth:
                    min_d = min(cands_by_depth.keys())
                    return '2.R1', cands_by_depth[min_d], None

            elif r == '2.R2':
                # 2.R2 Tightening square attacked. * If moving the rook one square along
                # its file towards Black king would tighten the rank cage, but Black king attacks that square,
                # move rook along its rank to edge file farthest from Black king's file.
                if curr_depth is not None:
                    step = 1 if bk_rank > wr_rank else -1
                    tighten_rank = wr_rank + step
                    if 0 <= tighten_rank <= 7:
                        tighten_sq = chess.square(wr_file, tighten_rank)
                        # Check if moving rook here would tighten rank cage
                        # (hypothetical move, checking depth)
                        # If king attacks that square:
                        if board.is_attacked_by(chess.BLACK, tighten_sq):
                            # Destination: edge file farthest from Black king's file
                            farthest_file = 7 if bk_file <= 3 else 0
                            dest_sq = chess.square(farthest_file, wr_rank)
                            mv = chess.Move(wr, dest_sq)
                            if mv in board.legal_moves:
                                return '2.R2', [mv], None
                            else:
                                # Instruction gap / illegal move
                                return '2.R2', [], f"Rule 2.R2 destination {chess.square_name(dest_sq)} is obstructed or illegal"

            elif r == '2.R3':
                # 2.R3 Evade rook. * If Black king attacks the rook, move rook along its rank
                # to edge file farthest from Black king's file.
                if board.is_attacked_by(chess.BLACK, wr):
                    farthest_file = 7 if bk_file <= 3 else 0
                    dest_sq = chess.square(farthest_file, wr_rank)
                    mv = chess.Move(wr, dest_sq)
                    if mv in board.legal_moves:
                        return '2.R3', [mv], None
                    else:
                        return '2.R3', [], f"Rule 2.R3 destination {chess.square_name(dest_sq)} is obstructed or illegal"

            elif r == '2.R4':
                # 2.R4 Check in king opposition. * If the kings stand in opposition,
                # move the rook along its file onto Black king's rank to check.
                if kings_opposition(board):
                    dest_sq = chess.square(wr_file, bk_rank)
                    mv = chess.Move(wr, dest_sq)
                    if mv in board.legal_moves:
                        return '2.R4', [mv], None
                    else:
                        return '2.R4', [], f"Rule 2.R4 check move to {chess.square_name(dest_sq)} is illegal"

            elif r == '2.R5':
                # 2.R5 Check with mate trap. * If rank cage depth > 2, Black king is two ranks
                # from our king with rook on rank between them, and either our king is on file c
                # with Black king on file a or b, or our king on file f with Black king on g or h,
                # move rook along its file onto Black king's rank to check.
                if (curr_depth is not None and curr_depth > 2 and
                        abs(bk_rank - wk_rank) == 2 and
                        wr_rank == (wk_rank + bk_rank) // 2 and
                        ((wk_file == 2 and bk_file in (0, 1)) or (wk_file == 5 and bk_file in (6, 7)))):
                    dest_sq = chess.square(wr_file, bk_rank)
                    mv = chess.Move(wr, dest_sq)
                    if mv in board.legal_moves:
                        return '2.R5', [mv], None
                    else:
                        return '2.R5', [], f"Rule 2.R5 move to {chess.square_name(dest_sq)} is illegal"

            elif r == '2.R6':
                # 2.R6 King approach. * Determine king approach square anew. If our king is not on it,
                # move it towards that square.
                app_sq = king_approach_square(board, 'rank')
                if app_sq is None:
                    # Undefined king approach square when depth > 2
                    return '2.R6', [], "Rule 2.R6: King approach square is undefined when Black king is not adjacent to rook's rank"
                if wk != app_sq:
                    mv = move_king_towards_square(board, app_sq)
                    if mv and mv in board.legal_moves:
                        return '2.R6', [mv], None
                    else:
                        return '2.R6', [], f"Rule 2.R6 king step towards {chess.square_name(app_sq)} is illegal or blocked"

            elif r == '2.R7':
                # 2.R7 Rook waiting move. * Move rook along its rank to edge file farthest from Black king's file.
                # If already on that file, move one square inward instead.
                farthest_file = 7 if bk_file <= 3 else 0
                if wr_file == farthest_file:
                    dest_file = 6 if farthest_file == 7 else 1
                else:
                    dest_file = farthest_file
                dest_sq = chess.square(dest_file, wr_rank)
                mv = chess.Move(wr, dest_sq)
                if mv in board.legal_moves:
                    return '2.R7', [mv], None
                else:
                    return '2.R7', [], f"Rule 2.R7 move to {chess.square_name(dest_sq)} is illegal"

        return None, [], "Phase 2 (Rank): No rule supplied a candidate"

    elif direction == 'file':
        rules_order = ['2.F1', '2.F2', '2.F3', '2.F4', '2.F5', '2.F6', '2.F7']
        rules_to_check = rules_order[rules_order.index(start_rule):] if start_rule in rules_order else rules_order

        curr_depth = file_cage(board)

        for r in rules_to_check:
            if r == '2.F1':
                # 2.F1 Tighten the file cage. *
                cands_by_depth: Dict[int, List[chess.Move]] = {}
                if curr_depth is not None:
                    for mv in board.legal_moves:
                        if mv.from_square == wr:
                            if not board.is_attacked_by(chess.BLACK, mv.to_square):
                                b_after = board.copy(stack=False)
                                b_after.push(mv)
                                new_d = file_cage(b_after)
                                if new_d is not None and new_d < curr_depth:
                                    cands_by_depth.setdefault(new_d, []).append(mv)
                if cands_by_depth:
                    min_d = min(cands_by_depth.keys())
                    return '2.F1', cands_by_depth[min_d], None

            elif r == '2.F2':
                # 2.F2 Tightening square attacked. *
                if curr_depth is not None:
                    step = 1 if bk_file > wr_file else -1
                    tighten_file = wr_file + step
                    if 0 <= tighten_file <= 7:
                        tighten_sq = chess.square(tighten_file, wr_rank)
                        if board.is_attacked_by(chess.BLACK, tighten_sq):
                            farthest_rank = 7 if bk_rank <= 3 else 0
                            dest_sq = chess.square(wr_file, farthest_rank)
                            mv = chess.Move(wr, dest_sq)
                            if mv in board.legal_moves:
                                return '2.F2', [mv], None
                            else:
                                return '2.F2', [], f"Rule 2.F2 destination {chess.square_name(dest_sq)} is obstructed or illegal"

            elif r == '2.F3':
                # 2.F3 Evade rook. *
                if board.is_attacked_by(chess.BLACK, wr):
                    farthest_rank = 7 if bk_rank <= 3 else 0
                    dest_sq = chess.square(wr_file, farthest_rank)
                    mv = chess.Move(wr, dest_sq)
                    if mv in board.legal_moves:
                        return '2.F3', [mv], None
                    else:
                        return '2.F3', [], f"Rule 2.F3 destination {chess.square_name(dest_sq)} is obstructed or illegal"

            elif r == '2.F4':
                # 2.F4 Check in king opposition. *
                if kings_opposition(board):
                    dest_sq = chess.square(bk_file, wr_rank)
                    mv = chess.Move(wr, dest_sq)
                    if mv in board.legal_moves:
                        return '2.F4', [mv], None
                    else:
                        return '2.F4', [], f"Rule 2.F4 check move to {chess.square_name(dest_sq)} is illegal"

            elif r == '2.F5':
                # 2.F5 Check with mate trap. *
                if (curr_depth is not None and curr_depth > 2 and
                        abs(bk_file - wk_file) == 2 and
                        wr_file == (wk_file + bk_file) // 2 and
                        ((wk_rank == 2 and bk_rank in (0, 1)) or (wk_rank == 5 and bk_rank in (6, 7)))):
                    dest_sq = chess.square(bk_file, wr_rank)
                    mv = chess.Move(wr, dest_sq)
                    if mv in board.legal_moves:
                        return '2.F5', [mv], None
                    else:
                        return '2.F5', [], f"Rule 2.F5 move to {chess.square_name(dest_sq)} is illegal"

            elif r == '2.F6':
                # 2.F6 King approach. *
                app_sq = king_approach_square(board, 'file')
                if app_sq is None:
                    return '2.F6', [], "Rule 2.F6: King approach square is undefined when Black king is not adjacent to rook's file"
                if wk != app_sq:
                    mv = move_king_towards_square(board, app_sq)
                    if mv and mv in board.legal_moves:
                        return '2.F6', [mv], None
                    else:
                        return '2.F6', [], f"Rule 2.F6 king step towards {chess.square_name(app_sq)} is illegal or blocked"

            elif r == '2.F7':
                # 2.F7 Rook waiting move. *
                farthest_rank = 7 if bk_rank <= 3 else 0
                if wr_rank == farthest_rank:
                    dest_rank = 6 if farthest_rank == 7 else 1
                else:
                    dest_rank = farthest_rank
                dest_sq = chess.square(wr_file, dest_rank)
                mv = chess.Move(wr, dest_sq)
                if mv in board.legal_moves:
                    return '2.F7', [mv], None
                else:
                    return '2.F7', [], f"Rule 2.F7 move to {chess.square_name(dest_sq)} is illegal"

        return None, [], "Phase 2 (File): No rule supplied a candidate"

    return None, [], f"Invalid direction {direction}"


# ---------------------------------------------------------------------------
# High-Level Step Function
# ---------------------------------------------------------------------------

def select_moves(board: chess.Board, state: KRKState) -> Tuple[List[chess.Move], str, KRKState, Dict[str, Any]]:
    """
    Selects White's candidate moves from the current position and state.
    Returns:
      (candidate_moves, rule_label, new_state, info_dict)
    """
    info: Dict[str, Any] = {"claimed_single_move": False, "mismatch": None, "error": None}

    # 1. Active Manoeuvre Continuation
    if state.manoeuvre_rule is not None:
        m_rule = state.manoeuvre_rule
        m_step = state.manoeuvre_step or 1

        if m_rule == '0.1':
            cands, err = rule_0_1_step(board, m_step)
            info["claimed_single_move"] = True
            if err:
                info["error"] = err
                return [], f"0.1.{m_step}", state, info
            next_state = KRKState(phase=0, manoeuvre_rule='0.1' if m_step < 3 else None,
                                  manoeuvre_step=m_step + 1 if m_step < 3 else None)
            return cands, f"0.1.{m_step}", next_state, info

        elif m_rule == '0.2':
            cands, err = rule_0_2_step(board, m_step)
            info["claimed_single_move"] = True
            if err:
                info["error"] = err
                return [], f"0.2.{m_step}", state, info
            next_state = KRKState(phase=0, manoeuvre_rule='0.2' if m_step < 3 else None,
                                  manoeuvre_step=m_step + 1 if m_step < 3 else None)
            return cands, f"0.2.{m_step}", next_state, info

        elif m_rule in ('2.R5_manoeuvre', '2.F5_manoeuvre'):
            direction = 'rank' if '2.R5' in m_rule else 'file'
            wr = get_white_rook(board)
            bk = board.king(chess.BLACK)
            if wr is None or bk is None:
                info["error"] = "Missing pieces"
                return [], m_rule, state, info

            wr_file, wr_rank = chess.square_file(wr), chess.square_rank(wr)
            bk_file, bk_rank = chess.square_file(bk), chess.square_rank(bk)

            if m_step == 1:
                # Step 1: Rook waiting move.
                # In 2.R5: Move rook along rank to edge file farthest from Black king's file.
                # If already on that file, move one square inward instead. *
                if direction == 'rank':
                    farthest_file = 7 if bk_file <= 3 else 0
                    dest_file = (6 if farthest_file == 7 else 1) if wr_file == farthest_file else farthest_file
                    dest_sq = chess.square(dest_file, wr_rank)
                else:
                    farthest_rank = 7 if bk_rank <= 3 else 0
                    dest_rank = (6 if farthest_rank == 7 else 1) if wr_rank == farthest_rank else farthest_rank
                    dest_sq = chess.square(wr_file, dest_rank)

                mv = chess.Move(wr, dest_sq)
                info["claimed_single_move"] = True
                if mv in board.legal_moves:
                    next_state = KRKState(phase=2, direction=direction,
                                          manoeuvre_rule=m_rule, manoeuvre_step=2)
                    return [mv], f"{'2.R5' if direction == 'rank' else '2.F5'}.step1", next_state, info
                else:
                    info["error"] = f"Manoeuvre step 1 move {chess.square_name(dest_sq)} is illegal"
                    return [], f"{'2.R5' if direction == 'rank' else '2.F5'}.step1", state, info

            elif m_step == 2:
                # Step 2: Mate.
                # In 2.R5: After Black's reply, move rook along rank onto Black king's file: mate. *
                if direction == 'rank':
                    dest_sq = chess.square(bk_file, wr_rank)
                else:
                    dest_sq = chess.square(wr_file, bk_rank)
                mv = chess.Move(wr, dest_sq)
                info["claimed_single_move"] = True
                if mv in board.legal_moves:
                    next_state = KRKState(phase=2, direction=direction, manoeuvre_rule=None, manoeuvre_step=None)
                    return [mv], f"{'2.R5' if direction == 'rank' else '2.F5'}.step2", next_state, info
                else:
                    info["error"] = f"Manoeuvre step 2 move {chess.square_name(dest_sq)} is illegal"
                    return [], f"{'2.R5' if direction == 'rank' else '2.F5'}.step2", state, info

    # 2. Initial Phase Determination (if state.phase is None)
    current_phase = state.phase
    if current_phase is None:
        if phase_0_entry(board):
            current_phase = 0
        elif phase_1_entry(board):
            current_phase = 1
        elif phase_2_entry(board):
            current_phase = 2
        else:
            info["error"] = "No phase entry condition held in starting position"
            return [], "None", state, info

    # 3. Phase 0 Execution
    if current_phase == 0:
        wk = board.king(chess.WHITE)
        bk = board.king(chess.BLACK)
        if wk is None or bk is None:
            info["error"] = "Missing kings"
            return [], "0", state, info
        wf, bf = chess.square_file(wk), chess.square_file(bk)
        if wf == bf:
            # 0.1 Stalemate prevention - sharing a file
            cands, err = rule_0_1_step(board, 1)
            info["claimed_single_move"] = True
            if err:
                info["error"] = err
                return [], "0.1.1", state, info
            next_state = KRKState(phase=0, manoeuvre_rule='0.1', manoeuvre_step=2)
            return cands, "0.1.1", next_state, info
        else:
            # 0.2 Stalemate prevention - sharing a rank
            cands, err = rule_0_2_step(board, 1)
            info["claimed_single_move"] = True
            if err:
                info["error"] = err
                return [], "0.2.1", state, info
            next_state = KRKState(phase=0, manoeuvre_rule='0.2', manoeuvre_step=2)
            return cands, "0.2.1", next_state, info

    # 4. Phase 1 Execution
    elif current_phase == 1:
        start_rule = state.continuation_rule or '1.1'
        rule_name, cands, err = evaluate_phase_1_rules(board, start_rule)
        if err or not rule_name:
            info["error"] = err or "Phase 1: No move found"
            return [], "Phase1_gap", state, info

        # Check continuation
        if rule_name == '1.1':
            # "Then after any Black move, proceed to phase two."
            next_state = KRKState(phase=2, direction=None, continuation_rule=None)
        else:
            # "Then after any Black move, continue with 1.1."
            next_state = KRKState(phase=1, continuation_rule='1.1')
        return cands, rule_name, next_state, info

    # 5. Phase 2 Execution
    elif current_phase == 2:
        # Determine or retain playing direction
        direction = state.direction
        if direction is None:
            r_exists = (rank_cage(board) is not None)
            f_exists = (file_cage(board) is not None)
            if r_exists and not f_exists:
                direction = 'rank'
            elif f_exists and not r_exists:
                direction = 'file'
            elif r_exists and f_exists:
                # Default preference or tied direction choice
                direction = 'rank'
            else:
                info["error"] = "Phase 2 entered without any half cage"
                return [], "Phase2_gap", state, info

        start_rule = state.continuation_rule or ('2.R1' if direction == 'rank' else '2.F1')
        rule_name, cands, err = evaluate_phase_2_rules(board, direction, start_rule)
        if err or not rule_name:
            info["error"] = err or f"Phase 2 ({direction}): No move found"
            return [], f"Phase2_{direction}_gap", state, info

        info["claimed_single_move"] = True

        # Special branching for 2.R5 / 2.F5
        if rule_name in ('2.R5', '2.F5'):
            # The continuation depends on Black's reply!
            # Recorded in state so after Black reply we inspect if cage still exists
            next_state = KRKState(phase=2, direction=direction, continuation_rule=f"{rule_name}_check_after_reply")
        elif rule_name in ('2.R4', '2.F4'):
            bk = board.king(chess.BLACK)
            bk_coord = chess.square_rank(bk) if direction == 'rank' else chess.square_file(bk)
            if bk_coord in (0, 7):
                # Mate: game terminates
                next_state = KRKState(phase=2, direction=direction, continuation_rule=None)
            else:
                next_state = KRKState(phase=2, direction=direction, continuation_rule='2.R1' if direction == 'rank' else '2.F1')
        else:
            next_state = KRKState(phase=2, direction=direction, continuation_rule='2.R1' if direction == 'rank' else '2.F1')

        return cands, rule_name, next_state, info

    info["error"] = f"Unknown phase {current_phase}"
    return [], "Error", state, info


def update_state_after_black_reply(board: chess.Board, state: KRKState) -> KRKState:
    """
    Updates method memory after Black has played a move.
    Particularly handles Phase 2.R5/2.F5 branching:
    "if we still have a rank cage, continue with 2.R1. Otherwise continue with this two-move manoeuvre"
    """
    if state.continuation_rule == '2.R5_check_after_reply':
        if rank_cage(board) is not None:
            return KRKState(phase=2, direction=state.direction, continuation_rule='2.R1')
        else:
            return KRKState(phase=2, direction=state.direction, manoeuvre_rule='2.R5_manoeuvre', manoeuvre_step=1)
    elif state.continuation_rule == '2.F5_check_after_reply':
        if file_cage(board) is not None:
            return KRKState(phase=2, direction=state.direction, continuation_rule='2.F1')
        else:
            return KRKState(phase=2, direction=state.direction, manoeuvre_rule='2.F5_manoeuvre', manoeuvre_step=1)
    return state


# ---------------------------------------------------------------------------
# CLI & Standalone Execution Interface
# ---------------------------------------------------------------------------

def main():
    import sys
    import argparse

    parser = argparse.ArgumentParser(description="KRK Half-Board Method Independent Implementation")
    parser.add_argument("fen", nargs="?", default="8/8/8/8/8/4k3/8/R3K3 w - - 0 1", help="Starting FEN string")
    parser.add_argument("--game", action="store_true", help="Play a full game from the starting FEN")
    parser.add_argument("--direction", choices=["rank", "file"], default=None, help="Force initial Phase 2 direction if tied")
    args = parser.parse_args()

    board = chess.Board(args.fen)
    state = KRKState(direction=args.direction)

    if not args.game:
        # Single-move candidate evaluation
        cands, rule, next_state, info = select_moves(board, state)
        print(f"FEN: {board.fen()}")
        print(f"Selecting Rule: {rule}")
        print(f"Claimed Single Move (*): {info.get('claimed_single_move', False)}")
        print(f"Candidate Moves: {[board.san(m) for m in cands]} ({[m.uci() for m in cands]})")
        print(f"Next State: {next_state}")
        if info.get("error"):
            print(f"Instruction Gap / Error: {info['error']}")
    else:
        # Full game playout
        move_num = 1
        print(f"=== Starting KRK Game from {board.fen()} ===")
        while not board.is_game_over() and move_num <= 50:
            pre_fen = board.fen()
            cands, rule, next_state, info = select_moves(board, state)
            if not cands:
                print(f"Move {move_num}. White has no candidate move! Error: {info.get('error')}")
                break

            # If tied choices exist, take the first permitted candidate
            w_move = cands[0]
            san_move = board.san(w_move)
            print(f"Move {move_num}w: {san_move} (Rule: {rule}, State: {next_state})")
            print(f"  Pre-move FEN: {pre_fen}")
            if len(cands) > 1:
                print(f"  Tied candidates: {[board.san(m) for m in cands]}")

            board.push(w_move)
            state = next_state

            if board.is_game_over():
                break

            # Black reply: pick a legal reply that maximizes distance to rook / edge if defending
            # For independent demonstration, pick legal move
            black_moves = list(board.legal_moves)
            # Simple defensive heuristic: prefer moves that stay off the edge or delay opposition
            b_move = black_moves[0]
            for bm in black_moves:
                # prefer not moving into opposition if possible
                b_after = board.copy(stack=False)
                b_after.push(bm)
                if not kings_opposition(b_after):
                    b_move = bm
                    break

            b_san = board.san(b_move)
            print(f"Move {move_num}b: {b_san}")
            board.push(b_move)
            state = update_state_after_black_reply(board, state)
            move_num += 1

        print(f"=== Game Over: {board.result()} ===")
        print(f"Is Checkmate: {board.is_checkmate()}")
        print(f"Final FEN: {board.fen()}")


if __name__ == "__main__":
    main()

