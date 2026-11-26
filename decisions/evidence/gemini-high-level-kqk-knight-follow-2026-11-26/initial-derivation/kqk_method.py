"""Independent implementation of the KQK Knight Follow method.

Derived strictly from 'Definitions', 'How to follow the instructions', and
'Playing instructions' in /work/method.md. Uses /work/chess (python-chess 1.11.2)
only for ordinary chess mechanics (board state, legal moves, checkmate, stalemate).
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple
import chess


CORNERS: Tuple[int, ...] = (chess.A8, chess.H8, chess.A1, chess.H1)

DIAG_NEXT_TO_CORNER: Dict[int, int] = {
    chess.A8: chess.B7,
    chess.H8: chess.G7,
    chess.A1: chess.B2,
    chess.H1: chess.G2,
}

LOCK_SQUARES_BY_CORNER: Dict[int, Tuple[int, int]] = {
    chess.A8: (chess.D7, chess.B5),
    chess.H8: (chess.E7, chess.G5),
    chess.A1: (chess.D2, chess.B4),
    chess.H1: (chess.E2, chess.G4),
}

SUPPORT_SQUARE_BY_CORNER: Dict[int, int] = {
    chess.A8: chess.C6,
    chess.H8: chess.F6,
    chess.A1: chess.C3,
    chess.H1: chess.F3,
}

MATING_SQUARE_BY_CORNER: Dict[int, int] = {
    chess.A8: chess.B7,
    chess.H8: chess.G7,
    chess.A1: chess.B2,
    chess.H1: chess.G2,
}

ONE_MOVE_RULES = frozenset({"0.1", "3.1", "3.2", "3.3", "4.1", "4.2"})
TERMINAL_RULES = frozenset({"0.1", "4.2"})

# Remembered state values for White's turn:
# - "START": initial turn of the game (enter starting from Phase 0)
# - "PROCEED_2": proceed to Phase 2 (after 1.1, or 1.2 when valid quarter cage present)
# - "PROCEED_3": proceed to Phase 3 (after 2.1, or 2.2 when queen at knight distance)
# - "CONT_1.1": continue with rule 1.1 (after 1.2 without valid quarter cage, or 1.3)
# - "CONT_2.1": continue with rule 2.1 (after 2.2 when queen not at knight distance)
# - "CONT_3.1": continue with rule 3.1 (after 3.2, 3.3, 3.4 without target cage, or 3.5)
# - "CONT_4.1": continue with rule 4.1 (after 3.1, 3.4 with target cage, or 4.1)
STATE_START = "START"
STATE_PROCEED_2 = "PROCEED_2"
STATE_PROCEED_3 = "PROCEED_3"
STATE_CONT_1_1 = "CONT_1.1"
STATE_CONT_2_1 = "CONT_2.1"
STATE_CONT_3_1 = "CONT_3.1"
STATE_CONT_4_1 = "CONT_4.1"


def extract_pieces(board: chess.Board) -> Tuple[int, int, int]:
    """Return (K_sq, Q_sq, k_sq) from a KQK board."""
    wk = board.king(chess.WHITE)
    bk = board.king(chess.BLACK)
    wq_bb = board.pieces_mask(chess.QUEEN, chess.WHITE)
    if wk is None or bk is None or not wq_bb:
        raise ValueError(f"Board is not KQK: {board.fen()}")
    wq = chess.lsb(wq_bb)
    return wk, wq, bk


def is_guarded_by_our_king(sq: int, wk: int) -> bool:
    """Square next to our king, including diagonally."""
    return chess.square_distance(sq, wk) == 1


def is_attacked_by_black_king(sq: int, bk: int) -> bool:
    """Square next to Black's king, including diagonally."""
    return chess.square_distance(sq, bk) == 1


def is_free_corner(sq: int, wk: int, wq: int, bk: int) -> bool:
    """An unoccupied board corner."""
    return sq in CORNERS and sq != wk and sq != wq and sq != bk


def is_knight_distance(q_sq: int, bk_sq: int) -> bool:
    """Our queen is at knight distance from Black's king."""
    df = abs(chess.square_file(q_sq) - chess.square_file(bk_sq))
    dr = abs(chess.square_rank(q_sq) - chess.square_rank(bk_sq))
    return (df == 1 and dr == 2) or (df == 2 and dr == 1)


def in_rect_block(sq: int, q_sq: int, corner: int) -> bool:
    """True if sq is inside the rectangular block with opposite corners q_sq and corner (inclusive)."""
    qf, qr = chess.square_file(q_sq), chess.square_rank(q_sq)
    cf, cr = chess.square_file(corner), chess.square_rank(corner)
    sf, sr = chess.square_file(sq), chess.square_rank(sq)
    return min(qf, cf) <= sf <= max(qf, cf) and min(qr, cr) <= sr <= max(qr, cr)


def is_quarter_cage_for_corner(wk: int, wq: int, bk: int, corner: int) -> bool:
    """Check whether (wq, corner) forms a quarter cage."""
    qf, qr = chess.square_file(wq), chess.square_rank(wq)
    bkf, bkr = chess.square_file(bk), chess.square_rank(bk)
    if bkf == qf or bkr == qr:
        return False
    if not in_rect_block(bk, wq, corner):
        return False
    if in_rect_block(wk, wq, corner):
        return False
    return True


def is_valid_quarter_cage_for_corner(wk: int, wq: int, bk: int, corner: int) -> bool:
    """A quarter cage in which the queen is neither diagonally next to its corner nor a knight's move from its corner."""
    if not is_quarter_cage_for_corner(wk, wq, bk, corner):
        return False
    df = abs(chess.square_file(wq) - chess.square_file(corner))
    dr = abs(chess.square_rank(wq) - chess.square_rank(corner))
    if df == 1 and dr == 1:
        return False
    if (df == 1 and dr == 2) or (df == 2 and dr == 1):
        return False
    return True


def get_valid_quarter_cage_corner(wk: int, wq: int, bk: int) -> Optional[int]:
    """Return the board corner of the valid quarter cage if one exists, else None."""
    for c in CORNERS:
        if is_valid_quarter_cage_for_corner(wk, wq, bk, c):
            return c
    return None


def get_target_cage_corner(wk: int, wq: int, bk: int) -> Optional[int]:
    """Return the corner of the target cage if present, else None."""
    c = get_valid_quarter_cage_corner(wk, wq, bk)
    if c is not None and wq in LOCK_SQUARES_BY_CORNER[c]:
        return c
    return None


def get_king_free_edge_lines(wk: int, bk: int) -> Tuple[str, ...]:
    """Return identifiers of the outer edge lines ('r1', 'r8', 'fa', 'fh') with neither king standing on them."""
    wkf, wkr = chess.square_file(wk), chess.square_rank(wk)
    bkf, bkr = chess.square_file(bk), chess.square_rank(bk)
    lines = []
    if wkr != 0 and bkr != 0:
        lines.append("r1")
    if wkr != 7 and bkr != 7:
        lines.append("r8")
    if wkf != 0 and bkf != 0:
        lines.append("fa")
    if wkf != 7 and bkf != 7:
        lines.append("fh")
    return tuple(lines)


def square_on_edge_line(sq: int, line: str) -> bool:
    sf, sr = chess.square_file(sq), chess.square_rank(sq)
    if line == "r1":
        return sr == 0
    if line == "r8":
        return sr == 7
    if line == "fa":
        return sf == 0
    if line == "fh":
        return sf == 7
    raise ValueError(f"Unknown edge line: {line}")


def square_on_any_king_free_edge_line(sq: int, wk: int, bk: int) -> bool:
    for line in get_king_free_edge_lines(wk, bk):
        if square_on_edge_line(sq, line):
            return True
    return False


@dataclass(frozen=True)
class MoveChoice:
    move: chess.Move
    rule: str
    phase: int
    next_state_kind: str  # Describes how remembered state updates after Black's reply (or terminal)
    target_cage_after_white: bool = False


@dataclass(frozen=True)
class SelectionResult:
    state_in: str
    entered_via: str  # e.g. "PHASE_0", "PHASE_1", ..., or "RULE_1.1", etc.
    phase: int
    rule: Optional[str]
    choices: Tuple[MoveChoice, ...]
    is_instruction_gap: bool = False
    gap_reason: Optional[str] = None
    one_move_violation: bool = False  # True if a (*) rule applied and gave 0 or >1 moves


def resolve_entry_rule(board: chess.Board, remembered_state: str) -> Tuple[int, str, str]:
    """Determine (phase, starting_rule_id, entered_via) for White's turn given remembered_state."""
    wk, wq, bk = extract_pieces(board)
    valid_c = get_valid_quarter_cage_corner(wk, wq, bk)
    target_c = get_target_cage_corner(wk, wq, bk)
    q_knight = is_knight_distance(wq, bk)

    if remembered_state == STATE_CONT_1_1:
        return 1, "1.1", "CONT_1.1"
    if remembered_state == STATE_CONT_2_1:
        return 2, "2.1", "CONT_2.1"
    if remembered_state == STATE_CONT_3_1:
        return 3, "3.1", "CONT_3.1"
    if remembered_state == STATE_CONT_4_1:
        return 4, "4.1", "CONT_4.1"

    start_phase = 0
    if remembered_state == STATE_START:
        start_phase = 0
    elif remembered_state == STATE_PROCEED_2:
        start_phase = 2
    elif remembered_state == STATE_PROCEED_3:
        start_phase = 3
    else:
        raise ValueError(f"Unknown remembered_state: {remembered_state}")

    for p in range(start_phase, 5):
        if p == 0:
            # Enter if: Black's king is in a corner, our king guards the square
            # diagonally next to that corner, and the queen can move to that square.
            if bk in CORNERS:
                diag_sq = DIAG_NEXT_TO_CORNER[bk]
                if is_guarded_by_our_king(diag_sq, wk):
                    if chess.Move(wq, diag_sq) in board.legal_moves:
                        return 0, "0.1", "PHASE_0"
        elif p == 1:
            # Enter if: there is no valid quarter cage.
            if valid_c is None:
                return 1, "1.1", "PHASE_1"
        elif p == 2:
            # Enter if: there is a valid quarter cage, there is no target cage,
            # and the queen is not at knight distance.
            if valid_c is not None and target_c is None and not q_knight:
                return 2, "2.1", "PHASE_2"
        elif p == 3:
            # Enter if: there is no target cage.
            if target_c is None:
                return 3, "3.1", "PHASE_3"
        elif p == 4:
            # Enter if: the target cage is present.
            if target_c is not None:
                return 4, "4.1", "PHASE_4"

    return -1, "NONE", "NO_PHASE_ENTERED"


def evaluate_rule(
    board: chess.Board,
    wk: int,
    wq: int,
    bk: int,
    legal_moves: List[chess.Move],
    rule_id: str,
) -> Tuple[bool, List[MoveChoice], Optional[str]]:
    """Evaluate a single rule on the current board.

    Returns (condition_holds, choices, gap_reason).
    - condition_holds: whether the rule's 'If ...' condition applies (or True for unconditional rules
      when reached, or True when a candidate move exists for 'If you can move...' rules).
    """
    valid_c = get_valid_quarter_cage_corner(wk, wq, bk)
    target_c = get_target_cage_corner(wk, wq, bk)
    qf, qr = chess.square_file(wq), chess.square_rank(wq)
    wkf, wkr = chess.square_file(wk), chess.square_rank(wk)
    bkf, bkr = chess.square_file(bk), chess.square_rank(bk)

    queen_moves = [m for m in legal_moves if m.from_square == wq]
    king_moves = [m for m in legal_moves if m.from_square == wk]

    if rule_id == "0.1":
        # 0.1 Corner mate. * Move the queen to the square diagonally next to the corner of Black's king.
        if bk not in CORNERS:
            return True, [], "Rule 0.1 reached with Black's king not in a corner"
        target_sq = DIAG_NEXT_TO_CORNER[bk]
        choices = [
            MoveChoice(m, "0.1", 0, "TERMINAL_MATE")
            for m in queen_moves
            if m.to_square == target_sq
        ]
        return True, choices, None

    if rule_id == "1.1":
        # 1.1 Build a valid quarter cage. If a queen move to a square guarded by our king
        # or a square not attacked by Black's king can build a valid quarter cage, play it -
        # Then after any Black move, proceed to phase two.
        choices = []
        for m in queen_moves:
            sq = m.to_square
            if is_guarded_by_our_king(sq, wk) or not is_attacked_by_black_king(sq, bk):
                if get_valid_quarter_cage_corner(wk, sq, bk) is not None:
                    choices.append(MoveChoice(m, "1.1", 1, "AFTER_1.1"))
        return len(choices) > 0, choices, None

    if rule_id == "1.2":
        # 1.2 Reach a king-free edge line. If the queen is neither in a corner nor on a
        # king-free edge line, move it to any king-free edge line, to a square not attacked
        # by Black's king, including a corner - Then after Black's move, if there is a valid
        # quarter cage, proceed to phase two. Otherwise, continue with 1.1.
        cond = (wq not in CORNERS) and (not square_on_any_king_free_edge_line(wq, wk, bk))
        if not cond:
            return False, [], None
        choices = []
        for m in queen_moves:
            sq = m.to_square
            if not is_attacked_by_black_king(sq, bk) and square_on_any_king_free_edge_line(sq, wk, bk):
                choices.append(MoveChoice(m, "1.2", 1, "AFTER_1.2"))
        return True, choices, None

    if rule_id == "1.3":
        # 1.3 Reach a corner. Move the queen to any free corner not attacked by Black's king -
        # Then after any Black move, continue with 1.1.
        choices = []
        for m in queen_moves:
            sq = m.to_square
            if is_free_corner(sq, wk, wq, bk) and not is_attacked_by_black_king(sq, bk):
                choices.append(MoveChoice(m, "1.3", 1, "AFTER_1.3"))
        return True, choices, None

    if rule_id == "2.1":
        # 2.1 Move to knight distance. If you can move the queen to a square at knight distance,
        # keeping a valid quarter cage with the same quarter cage corner, play it -
        # Then after any Black move, proceed to phase three.
        if valid_c is None:
            return False, [], "Rule 2.1 evaluated without a valid quarter cage"
        choices = []
        for m in queen_moves:
            sq = m.to_square
            if is_knight_distance(sq, bk) and get_valid_quarter_cage_corner(wk, sq, bk) == valid_c:
                choices.append(MoveChoice(m, "2.1", 2, "AFTER_2.1"))
        return len(choices) > 0, choices, None

    if rule_id == "2.2":
        # 2.2 Move to an adjacent rank or file. Move the queen to a rank or file next to that of
        # Black's king, to a square guarded by our king or a square not attacked by Black's king,
        # keeping a valid quarter cage with the same quarter cage corner -
        # Then after any Black move, if the queen is at knight distance, proceed to phase three.
        # Otherwise, continue with 2.1.
        if valid_c is None:
            return True, [], "Rule 2.2 evaluated without a valid quarter cage"
        choices = []
        for m in queen_moves:
            sq = m.to_square
            sf, sr = chess.square_file(sq), chess.square_rank(sq)
            if abs(sr - bkr) == 1 or abs(sf - bkf) == 1:
                if is_guarded_by_our_king(sq, wk) or not is_attacked_by_black_king(sq, bk):
                    if get_valid_quarter_cage_corner(wk, sq, bk) == valid_c:
                        choices.append(MoveChoice(m, "2.2", 2, "AFTER_2.2"))
        return True, choices, None

    if rule_id == "3.1":
        # 3.1 Corner finish. * If Black's king is in a corner, move the queen to a queen cage
        # lock square of that corner - Then after any Black move, continue with 4.1.
        if bk not in CORNERS:
            return False, [], None
        lock_sqs = LOCK_SQUARES_BY_CORNER[bk]
        choices = [
            MoveChoice(m, "3.1", 3, "AFTER_3.1")
            for m in queen_moves
            if m.to_square in lock_sqs
        ]
        return True, choices, None

    if rule_id == "3.2":
        # 3.2 Invert from edge rank. * If the queen stands on an edge rank and the queen is at
        # knight distance, move the queen along its file to knight distance from Black's king -
        # Then after any Black move, continue with 3.1.
        if not (qr in (0, 7) and is_knight_distance(wq, bk)):
            return False, [], None
        choices = [
            MoveChoice(m, "3.2", 3, "AFTER_3.2")
            for m in queen_moves
            if chess.square_file(m.to_square) == qf and is_knight_distance(m.to_square, bk)
        ]
        return True, choices, None

    if rule_id == "3.3":
        # 3.3 Invert from edge file. * If the queen stands on an edge file and the queen is at
        # knight distance, move the queen along its rank to knight distance from Black's king -
        # Then after any Black move, continue with 3.1.
        if not (qf in (0, 7) and is_knight_distance(wq, bk)):
            return False, [], None
        choices = [
            MoveChoice(m, "3.3", 3, "AFTER_3.3")
            for m in queen_moves
            if chess.square_rank(m.to_square) == qr and is_knight_distance(m.to_square, bk)
        ]
        return True, choices, None

    if rule_id == "3.4":
        # 3.4 Follow. If you can move the queen to a square at knight distance, keeping a valid
        # quarter cage with the same quarter cage corner, play it (also if the queen is already
        # at knight distance) - Then if after White's move there is a target cage, after any
        # Black move, continue with 4.1. Otherwise, after any Black move, continue with 3.1.
        if valid_c is None:
            return False, [], "Rule 3.4 evaluated without a valid quarter cage"
        choices = []
        for m in queen_moves:
            sq = m.to_square
            if is_knight_distance(sq, bk) and get_valid_quarter_cage_corner(wk, sq, bk) == valid_c:
                has_target_after = get_target_cage_corner(wk, sq, bk) is not None
                choices.append(MoveChoice(m, "3.4", 3, "AFTER_3.4", target_cage_after_white=has_target_after))
        return len(choices) > 0, choices, None

    if rule_id == "3.5":
        # 3.5 King waiting move. Move our king to any square outside the valid quarter cage -
        # Then after any Black move, continue with 3.1.
        if valid_c is None:
            return True, [], "Rule 3.5 evaluated without a valid quarter cage"
        choices = []
        for m in king_moves:
            sq = m.to_square
            if not in_rect_block(sq, wq, valid_c):
                choices.append(MoveChoice(m, "3.5", 3, "AFTER_3.5"))
        return True, choices, None

    if rule_id == "4.1":
        # 4.1 Reach the support mating square. * If our king is not on the support mating square,
        # move it one square.
        # - If our king shares the support mating square's rank or file, step along that line towards it.
        # - Otherwise, step diagonally towards the support mating square. If that step would enter the
        #   valid quarter cage, take a straight step towards the support mating square along a rank
        #   or file, staying outside the valid quarter cage.
        # Then after any Black move, continue with 4.1.
        if target_c is None:
            return True, [], "Rule 4.1 evaluated without a target cage present"
        support_sq = SUPPORT_SQUARE_BY_CORNER[target_c]
        if wk == support_sq:
            return False, [], None
        sf, sr = chess.square_file(support_sq), chess.square_rank(support_sq)
        df_sign = (1 if sf > wkf else (-1 if sf < wkf else 0))
        dr_sign = (1 if sr > wkr else (-1 if sr < wkr else 0))

        candidate_squares: List[int] = []
        if wkf == sf or wkr == sr:
            # Shares rank or file: step along that line towards it.
            candidate_squares.append(chess.square(wkf + df_sign, wkr + dr_sign))
        else:
            diag_sq = chess.square(wkf + df_sign, wkr + dr_sign)
            if not in_rect_block(diag_sq, wq, target_c):
                candidate_squares.append(diag_sq)
            else:
                # Take a straight step towards the support mating square along a rank or file,
                # staying outside the valid quarter cage.
                step_file_sq = chess.square(wkf + df_sign, wkr)
                step_rank_sq = chess.square(wkf, wkr + dr_sign)
                if not in_rect_block(step_file_sq, wq, target_c):
                    candidate_squares.append(step_file_sq)
                if not in_rect_block(step_rank_sq, wq, target_c):
                    candidate_squares.append(step_rank_sq)

        choices = [
            MoveChoice(m, "4.1", 4, "AFTER_4.1")
            for m in king_moves
            if m.to_square in candidate_squares
        ]
        return True, choices, None

    if rule_id == "4.2":
        # 4.2 Mate. * Move the queen to the mating square. This is mate.
        if target_c is None:
            return True, [], "Rule 4.2 evaluated without a target cage present"
        mating_sq = MATING_SQUARE_BY_CORNER[target_c]
        choices = [
            MoveChoice(m, "4.2", 4, "TERMINAL_MATE")
            for m in queen_moves
            if m.to_square == mating_sq
        ]
        return True, choices, None

    raise ValueError(f"Unknown rule_id: {rule_id}")


PHASE_RULES: Dict[int, Tuple[str, ...]] = {
    0: ("0.1",),
    1: ("1.1", "1.2", "1.3"),
    2: ("2.1", "2.2"),
    3: ("3.1", "3.2", "3.3", "3.4", "3.5"),
    4: ("4.1", "4.2"),
}


def select_white_moves(board: chess.Board, remembered_state: str = STATE_START) -> SelectionResult:
    """Return every move the method permits on `board` under `remembered_state`."""
    phase, start_rule, entered_via = resolve_entry_rule(board, remembered_state)
    if phase == -1:
        return SelectionResult(
            state_in=remembered_state,
            entered_via=entered_via,
            phase=-1,
            rule=None,
            choices=(),
            is_instruction_gap=True,
            gap_reason="No phase entry condition held",
        )

    wk, wq, bk = extract_pieces(board)
    legal_moves = list(board.legal_moves)
    rules_in_phase = PHASE_RULES[phase]
    start_idx = rules_in_phase.index(start_rule)

    for rule_id in rules_in_phase[start_idx:]:
        cond_holds, choices, gap_reason = evaluate_rule(board, wk, wq, bk, legal_moves, rule_id)
        if gap_reason is not None:
            return SelectionResult(
                state_in=remembered_state,
                entered_via=entered_via,
                phase=phase,
                rule=rule_id,
                choices=(),
                is_instruction_gap=True,
                gap_reason=gap_reason,
                one_move_violation=(rule_id in ONE_MOVE_RULES),
            )
        if cond_holds:
            one_move_viol = (rule_id in ONE_MOVE_RULES) and (len(choices) != 1)
            if len(choices) == 0:
                return SelectionResult(
                    state_in=remembered_state,
                    entered_via=entered_via,
                    phase=phase,
                    rule=rule_id,
                    choices=(),
                    is_instruction_gap=True,
                    gap_reason=f"Rule {rule_id} condition held but supplied 0 legal moves",
                    one_move_violation=one_move_viol,
                )
            return SelectionResult(
                state_in=remembered_state,
                entered_via=entered_via,
                phase=phase,
                rule=rule_id,
                choices=tuple(choices),
                is_instruction_gap=False,
                gap_reason=None,
                one_move_violation=one_move_viol,
            )

    return SelectionResult(
        state_in=remembered_state,
        entered_via=entered_via,
        phase=phase,
        rule=None,
        choices=(),
        is_instruction_gap=True,
        gap_reason=f"Pass through phase {phase} starting at {start_rule} supplied no move",
    )


def next_remembered_state_after_black_move(board_after_black: chess.Board, choice: MoveChoice) -> str:
    """Compute the remembered state for White's next turn after Black's reply."""
    kind = choice.next_state_kind
    if kind == "AFTER_1.1":
        return STATE_PROCEED_2
    if kind == "AFTER_1.2":
        wk, wq, bk = extract_pieces(board_after_black)
        if get_valid_quarter_cage_corner(wk, wq, bk) is not None:
            return STATE_PROCEED_2
        return STATE_CONT_1_1
    if kind == "AFTER_1.3":
        return STATE_CONT_1_1
    if kind == "AFTER_2.1":
        return STATE_PROCEED_3
    if kind == "AFTER_2.2":
        wk, wq, bk = extract_pieces(board_after_black)
        if is_knight_distance(wq, bk):
            return STATE_PROCEED_3
        return STATE_CONT_2_1
    if kind in ("AFTER_3.1", "AFTER_4.1"):
        return STATE_CONT_4_1
    if kind in ("AFTER_3.2", "AFTER_3.3", "AFTER_3.5"):
        return STATE_CONT_3_1
    if kind == "AFTER_3.4":
        if choice.target_cage_after_white:
            return STATE_CONT_4_1
        return STATE_CONT_3_1
    raise ValueError(f"Unexpected next_state_kind after Black move: {kind}")
