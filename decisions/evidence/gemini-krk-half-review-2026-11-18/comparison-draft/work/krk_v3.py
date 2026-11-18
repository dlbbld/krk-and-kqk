"""
KRK Half-Board Method Independent Implementation (Version 2)
============================================================
Version 2 Reviewer Implementation Correction:
Represents every permitted choice and its successor memory without arbitrary
tie-breaking or direction suppression. Specifically, when entering Phase 2 with
both half cages existing and direction unset, the public interface exposes BOTH
the rank play branch (with its candidate moves and successor state direction='rank')
and the file play branch (with its candidate moves and successor state direction='file').

Retains original krk.py unchanged as frozen artifact.
Uses python-chess strictly for chess legality and board representation.
"""

from dataclasses import dataclass
from typing import List, Optional, Tuple, Dict, Any
import chess


@dataclass(frozen=True)
class KRKState:
    phase: Optional[int] = None           # 0, 1, or 2
    direction: Optional[str] = None       # 'rank' or 'file' (Phase 2 persistent memory)
    continuation_rule: Optional[str] = None  # Referred rule to resume checking at
    manoeuvre_rule: Optional[str] = None  # Rule owning active manoeuvre (e.g. '0.1', '0.2', '2.R5', '2.F5')
    manoeuvre_step: Optional[int] = None  # 1-based step in active manoeuvre


@dataclass
class CandidateChoice:
    """
    Represents an allowed White candidate choice along with its selecting rule
    and the exact successor method memory state it commits White to.
    """
    move: chess.Move
    rule: str
    next_state: KRKState
    info: Dict[str, Any]

    def __repr__(self):
        return f"CandidateChoice(move={self.move.uci()}, rule='{self.rule}', next_state={self.next_state})"


# ---------------------------------------------------------------------------
# Definitions & Helpers (Identical to krk.py)
# ---------------------------------------------------------------------------

def kings_opposition(board: chess.Board) -> bool:
    """Opposition: The kings share a rank or file with one square between them."""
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
    wk = board.king(chess.WHITE)
    bk = board.king(chess.BLACK)
    wr = get_white_rook(board)
    if wk is None or bk is None or wr is None:
        return None
    wr_rank = chess.square_rank(wr)
    wk_rank = chess.square_rank(wk)
    bk_rank = chess.square_rank(bk)

    if wk_rank < wr_rank < bk_rank:
        return 8 - wr_rank
    elif bk_rank < wr_rank < wk_rank:
        return wr_rank + 1
    return None


def file_cage(board: chess.Board) -> Optional[int]:
    wk = board.king(chess.WHITE)
    bk = board.king(chess.BLACK)
    wr = get_white_rook(board)
    if wk is None or bk is None or wr is None:
        return None
    wr_file = chess.square_file(wr)
    wk_file = chess.square_file(wk)
    bk_file = chess.square_file(bk)

    if wk_file < wr_file < bk_file:
        return 8 - wr_file
    elif bk_file < wr_file < wk_file:
        return wr_file + 1
    return None


def has_half_cage(board: chess.Board) -> bool:
    return (rank_cage(board) is not None) or (file_cage(board) is not None)


def king_free_edge_line(board: chess.Board, line_type: str, line_index: int) -> bool:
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
    bk = board.king(chess.BLACK)
    wr = get_white_rook(board)
    if bk is None or wr is None:
        return None
    bk_file, bk_rank = chess.square_file(bk), chess.square_rank(bk)
    wr_file, wr_rank = chess.square_file(wr), chess.square_rank(wr)

    if direction == 'rank':
        if abs(bk_rank - wr_rank) != 1:
            return None
        target_rank = wr_rank - 1 if bk_rank > wr_rank else wr_rank + 1
        if bk_file <= 3:
            target_file = bk_file + 1
        else:
            target_file = bk_file - 1
        return chess.square(target_file, target_rank)

    elif direction == 'file':
        if abs(bk_file - wr_file) != 1:
            return None
        target_file = wr_file - 1 if bk_file > wr_file else wr_file + 1
        if bk_rank <= 3:
            target_rank = bk_rank + 1
        else:
            target_rank = bk_rank - 1
        return chess.square(target_file, target_rank)

    return None


def move_king_towards_square(board: chess.Board, target_square: int) -> Optional[chess.Move]:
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
    return chess.Move(wk, step_sq)


# ---------------------------------------------------------------------------
# Phase Entry Checks
# ---------------------------------------------------------------------------

def phase_0_entry(board: chess.Board) -> bool:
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
    return not has_half_cage(board)


def phase_2_entry(board: chess.Board) -> bool:
    return has_half_cage(board)


# ---------------------------------------------------------------------------
# Core Rule Implementations
# ---------------------------------------------------------------------------

def rule_0_1_step(board: chess.Board, step: int) -> Tuple[List[chess.Move], Optional[str]]:
    bk = board.king(chess.BLACK)
    wr = get_white_rook(board)
    wk = board.king(chess.WHITE)
    if wr is None or bk is None or wk is None:
        return [], "Missing piece"
    wr_file, wr_rank = chess.square_file(wr), chess.square_rank(wr)
    bk_file, bk_rank = chess.square_file(bk), chess.square_rank(bk)

    if step == 1:
        df = 1 if wr_file > bk_file else -1
        target_file = wr_file + df
        if not (0 <= target_file <= 7):
            return [], "Target off board"
        mv = chess.Move(wr, chess.square(target_file, wr_rank))
        return [mv], None
    elif step == 2:
        dr = 1 if wr_rank > bk_rank else -1
        target_rank = wr_rank + dr
        if not (0 <= target_rank <= 7):
            target_rank = wr_rank - dr
        mv = chess.Move(wr, chess.square(wr_file, target_rank))
        return [mv], None
    elif step == 3:
        mv = chess.Move(wr, chess.square(wr_file, bk_rank))
        return [mv], None
    return [], f"Invalid manoeuvre step {step}"


def rule_0_2_step(board: chess.Board, step: int) -> Tuple[List[chess.Move], Optional[str]]:
    bk = board.king(chess.BLACK)
    wr = get_white_rook(board)
    wk = board.king(chess.WHITE)
    if wr is None or bk is None or wk is None:
        return [], "Missing piece"
    wr_file, wr_rank = chess.square_file(wr), chess.square_rank(wr)
    bk_file, bk_rank = chess.square_file(bk), chess.square_rank(bk)

    if step == 1:
        dr = 1 if wr_rank > bk_rank else -1
        target_rank = wr_rank + dr
        if not (0 <= target_rank <= 7):
            return [], "Target off board"
        mv = chess.Move(wr, chess.square(wr_file, target_rank))
        return [mv], None
    elif step == 2:
        df = 1 if wr_file > bk_file else -1
        target_file = wr_file + df
        if not (0 <= target_file <= 7):
            target_file = wr_file - df
        mv = chess.Move(wr, chess.square(target_file, wr_rank))
        return [mv], None
    elif step == 3:
        mv = chess.Move(wr, chess.square(bk_file, wr_rank))
        return [mv], None
    return [], f"Invalid manoeuvre step {step}"


def evaluate_phase_1_rules(board: chess.Board, start_rule: str = '1.1') -> Tuple[Optional[str], List[chess.Move], Optional[str]]:
    rules_order = ['1.1', '1.2', '1.3', '1.4']
    rules_to_check = rules_order[rules_order.index(start_rule):] if start_rule in rules_order else rules_order

    wr = get_white_rook(board)
    bk = board.king(chess.BLACK)
    wk = board.king(chess.WHITE)
    if wr is None or bk is None or wk is None:
        return None, [], "Missing pieces"

    for r in rules_to_check:
        if r == '1.1':
            rank_cands: Dict[int, List[chess.Move]] = {}
            file_cands: Dict[int, List[chess.Move]] = {}

            for mv in board.legal_moves:
                if mv.from_square == wr:
                    to_sq = mv.to_square
                    not_attacked = not board.is_attacked_by(chess.BLACK, to_sq)
                    # Implementation correction: literal instruction requires that "our king guards" to_sq.
                    # Do not check all White pieces (which would count the moving rook attacking its own destination).
                    guarded = (chess.square_distance(wk, to_sq) <= 1)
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
                unique_cands = list(dict.fromkeys(candidates))
                return '1.1', unique_cands, None

        elif r == '1.2':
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
                if curr_depth is not None:
                    step = 1 if bk_rank > wr_rank else -1
                    tighten_rank = wr_rank + step
                    if 0 <= tighten_rank <= 7:
                        tighten_sq = chess.square(wr_file, tighten_rank)
                        if board.is_attacked_by(chess.BLACK, tighten_sq):
                            farthest_file = 7 if bk_file <= 3 else 0
                            dest_sq = chess.square(farthest_file, wr_rank)
                            mv = chess.Move(wr, dest_sq)
                            if mv in board.legal_moves:
                                return '2.R2', [mv], None
                            else:
                                return '2.R2', [], f"Rule 2.R2 destination {chess.square_name(dest_sq)} is obstructed or illegal"

            elif r == '2.R3':
                if board.is_attacked_by(chess.BLACK, wr):
                    farthest_file = 7 if bk_file <= 3 else 0
                    dest_sq = chess.square(farthest_file, wr_rank)
                    mv = chess.Move(wr, dest_sq)
                    if mv in board.legal_moves:
                        return '2.R3', [mv], None
                    else:
                        return '2.R3', [], f"Rule 2.R3 destination {chess.square_name(dest_sq)} is obstructed or illegal"

            elif r == '2.R4':
                if kings_opposition(board):
                    dest_sq = chess.square(wr_file, bk_rank)
                    mv = chess.Move(wr, dest_sq)
                    if mv in board.legal_moves:
                        return '2.R4', [mv], None
                    else:
                        return '2.R4', [], f"Rule 2.R4 check move to {chess.square_name(dest_sq)} is illegal"

            elif r == '2.R5':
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
                app_sq = king_approach_square(board, 'rank')
                if app_sq is None:
                    return '2.R6', [], "Rule 2.R6: King approach square is undefined when Black king is not adjacent to rook's rank"
                if wk != app_sq:
                    mv = move_king_towards_square(board, app_sq)
                    if mv and mv in board.legal_moves:
                        return '2.R6', [mv], None
                    else:
                        return '2.R6', [], f"Rule 2.R6 king step towards {chess.square_name(app_sq)} is illegal or blocked"

            elif r == '2.R7':
                farthest_file = 7 if bk_file <= 3 else 0
                dest_file = (6 if farthest_file == 7 else 1) if wr_file == farthest_file else farthest_file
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
                if board.is_attacked_by(chess.BLACK, wr):
                    farthest_rank = 7 if bk_rank <= 3 else 0
                    dest_sq = chess.square(wr_file, farthest_rank)
                    mv = chess.Move(wr, dest_sq)
                    if mv in board.legal_moves:
                        return '2.F3', [mv], None
                    else:
                        return '2.F3', [], f"Rule 2.F3 destination {chess.square_name(dest_sq)} is obstructed or illegal"

            elif r == '2.F4':
                if kings_opposition(board):
                    dest_sq = chess.square(bk_file, wr_rank)
                    mv = chess.Move(wr, dest_sq)
                    if mv in board.legal_moves:
                        return '2.F4', [mv], None
                    else:
                        return '2.F4', [], f"Rule 2.F4 check move to {chess.square_name(dest_sq)} is illegal"

            elif r == '2.F5':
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
                farthest_rank = 7 if bk_rank <= 3 else 0
                dest_rank = (6 if farthest_rank == 7 else 1) if wr_rank == farthest_rank else farthest_rank
                dest_sq = chess.square(wr_file, dest_rank)
                mv = chess.Move(wr, dest_sq)
                if mv in board.legal_moves:
                    return '2.F7', [mv], None
                else:
                    return '2.F7', [], f"Rule 2.F7 move to {chess.square_name(dest_sq)} is illegal"

        return None, [], "Phase 2 (File): No rule supplied a candidate"

    return None, [], f"Invalid direction {direction}"


# ---------------------------------------------------------------------------
# Public Candidate Generation Interface (V2)
# ---------------------------------------------------------------------------

def select_all_candidates(board: chess.Board, state: KRKState) -> List[CandidateChoice]:
    """
    Returns EVERY candidate choice permitted by the instructions along with its
    selecting rule and resulting successor state memory.
    
    If entering Phase 2 with both half cages existing and direction unset,
    this interface exposes candidate choices under BOTH rank play (direction='rank')
    and file play (direction='file').
    """
    # 1. Active Manoeuvre
    if state.manoeuvre_rule is not None:
        m_rule = state.manoeuvre_rule
        m_step = state.manoeuvre_step or 1
        choices = []

        if m_rule in ('0.1', '0.2'):
            step_fn = rule_0_1_step if m_rule == '0.1' else rule_0_2_step
            cands, err = step_fn(board, m_step)
            info = {"claimed_single_move": True, "error": err}
            if not err:
                next_st = KRKState(phase=0, manoeuvre_rule=m_rule if m_step < 3 else None,
                                   manoeuvre_step=m_step + 1 if m_step < 3 else None)
                for mv in cands:
                    choices.append(CandidateChoice(move=mv, rule=f"{m_rule}.{m_step}", next_state=next_st, info=info))
            return choices

        elif m_rule in ('2.R5_manoeuvre', '2.F5_manoeuvre'):
            direction = 'rank' if '2.R5' in m_rule else 'file'
            wr = get_white_rook(board)
            bk = board.king(chess.BLACK)
            if wr is None or bk is None:
                return []
            wr_file, wr_rank = chess.square_file(wr), chess.square_rank(wr)
            bk_file, bk_rank = chess.square_file(bk), chess.square_rank(bk)

            rule_tag = '2.R5' if direction == 'rank' else '2.F5'
            if m_step == 1:
                if direction == 'rank':
                    farthest_file = 7 if bk_file <= 3 else 0
                    dest_file = (6 if farthest_file == 7 else 1) if wr_file == farthest_file else farthest_file
                    dest_sq = chess.square(dest_file, wr_rank)
                else:
                    farthest_rank = 7 if bk_rank <= 3 else 0
                    dest_rank = (6 if farthest_rank == 7 else 1) if wr_rank == farthest_rank else farthest_rank
                    dest_sq = chess.square(wr_file, dest_rank)
                mv = chess.Move(wr, dest_sq)
                if mv in board.legal_moves:
                    next_st = KRKState(phase=2, direction=direction, manoeuvre_rule=m_rule, manoeuvre_step=2)
                    choices.append(CandidateChoice(move=mv, rule=f"{rule_tag}.step1", next_state=next_st, info={"claimed_single_move": True}))
                return choices

            elif m_step == 2:
                dest_sq = chess.square(bk_file, wr_rank) if direction == 'rank' else chess.square(wr_file, bk_rank)
                mv = chess.Move(wr, dest_sq)
                if mv in board.legal_moves:
                    next_st = KRKState(phase=2, direction=direction, manoeuvre_rule=None, manoeuvre_step=None)
                    choices.append(CandidateChoice(move=mv, rule=f"{rule_tag}.step2", next_state=next_st, info={"claimed_single_move": True}))
                return choices

    # 2. Phase Determination
    current_phase = state.phase
    if current_phase is None:
        if phase_0_entry(board):
            current_phase = 0
        elif phase_1_entry(board):
            current_phase = 1
        elif phase_2_entry(board):
            current_phase = 2
        else:
            return []

    # 3. Phase 0
    if current_phase == 0:
        wk = board.king(chess.WHITE)
        bk = board.king(chess.BLACK)
        if wk is None or bk is None:
            return []
        wf, bf = chess.square_file(wk), chess.square_file(bk)
        if wf == bf:
            cands, err = rule_0_1_step(board, 1)
            next_st = KRKState(phase=0, manoeuvre_rule='0.1', manoeuvre_step=2)
            return [CandidateChoice(move=m, rule="0.1.1", next_state=next_st, info={"claimed_single_move": True, "error": err}) for m in cands]
        else:
            cands, err = rule_0_2_step(board, 1)
            next_st = KRKState(phase=0, manoeuvre_rule='0.2', manoeuvre_step=2)
            return [CandidateChoice(move=m, rule="0.2.1", next_state=next_st, info={"claimed_single_move": True, "error": err}) for m in cands]

    # 4. Phase 1
    elif current_phase == 1:
        start_rule = state.continuation_rule or '1.1'
        rule_name, cands, err = evaluate_phase_1_rules(board, start_rule)
        if err or not rule_name:
            return []

        next_st = KRKState(phase=2, direction=None, continuation_rule=None) if rule_name == '1.1' else KRKState(phase=1, continuation_rule='1.1')
        return [CandidateChoice(move=m, rule=rule_name, next_state=next_st, info={"claimed_single_move": False}) for m in cands]

    # 5. Phase 2
    elif current_phase == 2:
        directions_to_evaluate: List[str] = []
        if state.direction is not None:
            directions_to_evaluate.append(state.direction)
        else:
            r_exists = (rank_cage(board) is not None)
            f_exists = (file_cage(board) is not None)
            if r_exists and not f_exists:
                directions_to_evaluate.append('rank')
            elif f_exists and not r_exists:
                directions_to_evaluate.append('file')
            elif r_exists and f_exists:
                # Both cages exist: expose BOTH allowed choices
                directions_to_evaluate.extend(['rank', 'file'])
            else:
                return []

        all_choices = []
        for direction in directions_to_evaluate:
            start_rule = state.continuation_rule or ('2.R1' if direction == 'rank' else '2.F1')
            rule_name, cands, err = evaluate_phase_2_rules(board, direction, start_rule)
            if err or not rule_name:
                continue

            # Successor memory for this direction choice
            if rule_name in ('2.R5', '2.F5'):
                next_st = KRKState(phase=2, direction=direction, continuation_rule=f"{rule_name}_check_after_reply")
            elif rule_name in ('2.R4', '2.F4'):
                bk = board.king(chess.BLACK)
                bk_coord = chess.square_rank(bk) if direction == 'rank' else chess.square_file(bk)
                if bk_coord in (0, 7):
                    next_st = KRKState(phase=2, direction=direction, continuation_rule=None)
                else:
                    next_st = KRKState(phase=2, direction=direction, continuation_rule='2.R1' if direction == 'rank' else '2.F1')
            else:
                next_st = KRKState(phase=2, direction=direction, continuation_rule='2.R1' if direction == 'rank' else '2.F1')

            for m in cands:
                all_choices.append(CandidateChoice(move=m, rule=rule_name, next_state=next_st, info={"claimed_single_move": True, "direction_chosen": direction}))

        return all_choices

    return []


def select_moves(board: chess.Board, state: KRKState, chosen_direction: Optional[str] = None) -> Tuple[List[chess.Move], str, KRKState, Dict[str, Any]]:
    """
    Backward-compatible single-rule evaluation function.
    If multiple directions are tied and unset, respects chosen_direction if supplied,
    otherwise returns all candidates and includes full CandidateChoice objects in info['choices'].
    """
    effective_state = state
    if chosen_direction and state.direction is None and state.phase == 2:
        effective_state = KRKState(phase=state.phase, direction=chosen_direction,
                                   continuation_rule=state.continuation_rule,
                                   manoeuvre_rule=state.manoeuvre_rule,
                                   manoeuvre_step=state.manoeuvre_step)

    choices = select_all_candidates(board, effective_state)
    if not choices:
        return [], "NoMove", state, {"error": "No move found"}

    moves = [c.move for c in choices]
    rule = choices[0].rule
    next_state = choices[0].next_state
    info = {"claimed_single_move": choices[0].info.get("claimed_single_move", False),
            "choices": choices,
            "total_choices": len(choices)}
    return moves, rule, next_state, info


def update_state_after_black_reply(board: chess.Board, state: KRKState) -> KRKState:
    """Updates method memory after Black has played a move."""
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
# CLI
# ---------------------------------------------------------------------------

def main():
    import argparse
    parser = argparse.ArgumentParser(description="KRK Half-Board Method Implementation V2")
    parser.add_argument("fen", nargs="?", default="8/8/8/8/8/4k3/8/R3K3 w - - 0 1", help="Starting FEN string")
    parser.add_argument("--direction", choices=["rank", "file"], default=None, help="Direction filter if both cages exist")
    args = parser.parse_args()

    board = chess.Board(args.fen)
    state = KRKState(direction=args.direction)

    choices = select_all_candidates(board, state)
    print(f"FEN: {board.fen()}")
    print(f"Total Candidate Choices: {len(choices)}")
    for i, c in enumerate(choices, 1):
        print(f"  Choice {i}: Move {board.san(c.move)} ({c.move.uci()}) | Rule: {c.rule} | Successor State: {c.next_state}")


if __name__ == "__main__":
    main()
