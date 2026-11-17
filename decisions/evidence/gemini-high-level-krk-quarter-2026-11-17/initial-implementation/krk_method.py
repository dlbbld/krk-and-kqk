"""Independent implementation of the KRK quarter-board method.

Implements exclusively the authoritative sections of /work/method.md:
- Definitions
- How to follow the instructions
- Playing instructions

Uses python-chess (/work/chess) solely for board representation, legal move
generation, and terminal game-state detection (checkmate, stalemate, etc.).
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import List, Optional, Tuple
import chess


CORNERS: Tuple[int, int, int, int] = (chess.A1, chess.H1, chess.A8, chess.H8)

ONE_MOVE_RULES = frozenset({
    "1.1(1)",
    "1.1(2)",
    "1.1(3)",
    "2.1(1)",
    "2.1(2)",
    "2.1(3)",
    "3.1",
    "3.2(1)",
    "3.2(2)",
    "3.3",
    "4.R1",
    "4.R2",
    "4.R3",
    "4.R4",
    "4.F1",
    "4.F2",
    "4.F3",
    "4.F4",
    "5.R1",
    "5.R2(1)",
    "5.R2(2)",
    "5.F1",
    "5.F2(1)",
    "5.F2(2)",
})


def sq_file(sq: int) -> int:
    return chess.square_file(sq)


def sq_rank(sq: int) -> int:
    return chess.square_rank(sq)


def king_distance(sq1: int, sq2: int) -> int:
    """King distance (Chebyshev distance): greater of file and rank differences."""
    return max(abs(sq_file(sq1) - sq_file(sq2)), abs(sq_rank(sq1) - sq_rank(sq2)))


def in_opposition(wk: int, bk: int) -> bool:
    """Opposition: the kings share a rank or file with one square between them."""
    return (
        (sq_file(wk) == sq_file(bk) and abs(sq_rank(wk) - sq_rank(bk)) == 2)
        or (sq_rank(wk) == sq_rank(bk) and abs(sq_file(wk) - sq_file(bk)) == 2)
    )


def is_guarded_by_our_king(sq: int, wk: int) -> bool:
    """Square guarded by our king: a square next to our king, including diagonally."""
    return king_distance(sq, wk) == 1


def are_connected(wk: int, wr: int) -> bool:
    """Connected: our rook is on a square guarded by our king."""
    return is_guarded_by_our_king(wr, wk)


@dataclass(frozen=True)
class QuarterCage:
    rook_sq: int
    corner: int
    f_min: int
    f_max: int
    r_min: int
    r_max: int

    @property
    def width(self) -> int:
        return self.f_max - self.f_min + 1

    @property
    def height(self) -> int:
        return self.r_max - self.r_min + 1

    @property
    def size(self) -> int:
        """Quarter cage size: the number of squares in the quarter cage."""
        return self.width * self.height

    @property
    def is_valid(self) -> bool:
        """Valid quarter cage: does not consist of two times two squares."""
        return not (self.width == 2 and self.height == 2)

    @property
    def is_invalid(self) -> bool:
        """Invalid quarter cage: consisting of two times two squares."""
        return self.width == 2 and self.height == 2

    @property
    def is_one_rank(self) -> bool:
        """One-rank quarter cage: valid quarter cage contained on exactly two ranks."""
        return self.is_valid and self.height == 2

    @property
    def is_one_file(self) -> bool:
        """One-file quarter cage: valid quarter cage contained on exactly two files."""
        return self.is_valid and self.width == 2

    @property
    def is_one_line(self) -> bool:
        """One-line quarter cage: a one-rank quarter cage or a one-file quarter cage."""
        return self.is_one_rank or self.is_one_file

    def contains(self, sq: int) -> bool:
        return (
            self.f_min <= sq_file(sq) <= self.f_max
            and self.r_min <= sq_rank(sq) <= self.r_max
        )


def get_pieces(board: chess.Board) -> Tuple[int, int, int]:
    """Return (wk, wr, bk) squares from a KRK board."""
    wk = board.king(chess.WHITE)
    bk = board.king(chess.BLACK)
    rooks = list(board.pieces(chess.ROOK, chess.WHITE))
    if wk is None or bk is None or len(rooks) != 1:
        raise ValueError(f"Not a valid KRK board: {board.fen()}")
    return wk, rooks[0], bk


def get_quarter_cage(wk: int, wr: int, bk: int) -> Optional[QuarterCage]:
    """Return the quarter cage on (wk, wr, bk), or None if none exists."""
    rf, rr = sq_file(wr), sq_rank(wr)
    bf, br = sq_file(bk), sq_rank(bk)
    if bf == rf or br == rr:
        return None
    wf, wr_rank = sq_file(wk), sq_rank(wk)
    found: List[QuarterCage] = []
    for c in CORNERS:
        cf, cr = sq_file(c), sq_rank(c)
        f_min, f_max = (rf, cf) if rf <= cf else (cf, rf)
        r_min, r_max = (rr, cr) if rr <= cr else (cr, rr)
        if f_min <= bf <= f_max and r_min <= br <= r_max:
            # Our king must be outside the whole block.
            if not (f_min <= wf <= f_max and r_min <= wr_rank <= r_max):
                found.append(QuarterCage(wr, c, f_min, f_max, r_min, r_max))
    if len(found) > 1:
        raise RuntimeError("Multiple quarter cages found simultaneously.")
    return found[0] if found else None


def get_king_shrink_targets(qc: QuarterCage) -> Tuple[int, int]:
    """King shrink targets: exist only when there is a valid quarter cage.
    Two squares next to the rook towards the quarter cage's corner:
    one on the rook's file and one on the rook's rank.
    """
    if not qc.is_valid:
        raise ValueError("King shrink targets exist only for a valid quarter cage.")
    rf, rr = sq_file(qc.rook_sq), sq_rank(qc.rook_sq)
    cf, cr = sq_file(qc.corner), sq_rank(qc.corner)
    df = 1 if cf > rf else -1
    dr = 1 if cr > rr else -1
    on_file = chess.square(rf, rr + dr)
    on_rank = chess.square(rf + df, rr)
    return (on_file, on_rank)


def get_lock_squares(qc: QuarterCage) -> Tuple[int, int]:
    """Return (rook_cage_lock_square, king_cage_lock_square) for a one-line quarter cage."""
    if not qc.is_one_line:
        raise ValueError("Lock squares are defined only for a one-line quarter cage.")
    cf, cr = sq_file(qc.corner), sq_rank(qc.corner)
    inside: List[int] = []
    outside: List[int] = []
    for sq in chess.SQUARES:
        df = abs(sq_file(sq) - cf)
        dr = abs(sq_rank(sq) - cr)
        if (df == 1 and dr == 2) or (df == 2 and dr == 1):
            if qc.contains(sq):
                inside.append(sq)
            else:
                outside.append(sq)
    if len(inside) != 1 or len(outside) != 1:
        raise RuntimeError(f"Unexpected lock squares for {qc}: inside={inside}, outside={outside}")
    return inside[0], outside[0]


def has_target_cage(wk: int, wr: int, bk: int) -> bool:
    """Target cage: a one-line quarter cage with our rook on the rook cage lock
    square and our king on the king cage lock square.
    """
    qc = get_quarter_cage(wk, wr, bk)
    if qc is None or not qc.is_one_line:
        return False
    rook_lock, king_lock = get_lock_squares(qc)
    return wr == rook_lock and wk == king_lock


@dataclass(frozen=True)
class MemoryState:
    """Remembered state of the player under the KRK quarter-board method.

    Attributes:
        kind:
            - 'START': initial position of a game (check phase 1..5 entry conditions)
            - 'PROCEED_PHASE': proceed to `target` ('2', '3', or '4')
            - 'AFTER_2_3': after Black's move following 2.3 (if valid quarter cage ->
              proceed to phase 3; else -> continue with 2.1)
            - 'RULE': resume checking at `target` ('1.1', '2.1', '3.1', '4.R1',
              '4.F1', '5.R1', '5.F1') without rechecking the phase's entry condition
            - 'MANOEUVRE': perform a prescribed manoeuvre step `target`:
              '3.2(2)', '5.R2(2)', '5.F2(2)',
              '1.1:A:2', '1.1:A:3', '1.1:B:2', '1.1:B:3',
              '2.1:A:2', '2.1:A:3', '2.1:B:2', '2.1:B:3'
            - 'DONE': terminal move has been played ("That is mate." / "This is mate.")
        target: phase number, rule id, or manoeuvre step identifier.
        rook_lock: remembered rook cage lock square (used throughout phase 4).
        king_lock: remembered king cage lock square (used throughout phase 4).
    """

    kind: str = "START"
    target: str = "1"
    rook_lock: Optional[int] = None
    king_lock: Optional[int] = None

    def describe(self) -> str:
        if self.kind == "START":
            return "START"
        if self.kind == "DONE":
            return "DONE"
        if self.rook_lock is not None and self.king_lock is not None:
            rl = chess.square_name(self.rook_lock)
            kl = chess.square_name(self.king_lock)
            return f"{self.kind}:{self.target}(rook_lock={rl},king_lock={kl})"
        return f"{self.kind}:{self.target}"


@dataclass(frozen=True)
class MoveChoice:
    move: chess.Move
    rule_number: str       # Exact instruction rule number, e.g. '1.2', '3.2', '5.R2'
    step_label: str        # Detailed step label for companion/audit, e.g. '3.2(2)', '1.1(1)'
    phase: int             # Phase number (1..5)
    next_state: MemoryState
    requires_continuation: bool  # True if rule text requires a Black reply and continuation
    is_one_move_rule: bool       # True if marked (*) in the instructions


@dataclass(frozen=True)
class TurnDecision:
    resolved_state: MemoryState
    choices: Tuple[MoveChoice, ...]
    gap_rule: Optional[str] = None
    gap_reason: Optional[str] = None
    one_move_violation_rule: Optional[str] = None
    one_move_violation_count: Optional[int] = None


def resolve_state_for_white(board: chess.Board, state: MemoryState) -> Tuple[MemoryState, Optional[str], Optional[str]]:
    """Resolve phase entry conditions when `state` is START, PROCEED_PHASE, or AFTER_2_3.

    Returns (resolved_state, gap_rule, gap_reason).
    Once resolved, `resolved_state.kind` is 'RULE' or 'MANOEUVRE'.
    """
    wk, wr, bk = get_pieces(board)
    qc = get_quarter_cage(wk, wr, bk)

    curr = state
    if curr.kind == "AFTER_2_3":
        if qc is not None and qc.is_valid:
            curr = MemoryState("PROCEED_PHASE", "3")
        else:
            return MemoryState("RULE", "2.1"), None, None

    if curr.kind in ("RULE", "MANOEUVRE", "DONE"):
        return curr, None, None

    if curr.kind == "START":
        start_phase = 1
    elif curr.kind == "PROCEED_PHASE":
        start_phase = int(curr.target)
    else:
        return curr, "STATE", f"Unknown state kind {curr.kind}"

    for phase in range(start_phase, 6):
        if phase == 1:
            # Enter if: our king and rook are not connected.
            if not are_connected(wk, wr):
                return MemoryState("RULE", "1.1"), None, None
        elif phase == 2:
            # Enter if: there is no quarter cage or there is an invalid quarter cage.
            if qc is None or qc.is_invalid:
                return MemoryState("RULE", "2.1"), None, None
        elif phase == 3:
            # Enter if: there is no one-line quarter cage.
            if qc is None or not qc.is_one_line:
                return MemoryState("RULE", "3.1"), None, None
        elif phase == 4:
            # Enter if: there is no target cage.
            if not has_target_cage(wk, wr, bk):
                # On entering this phase, determine the rook cage lock square and the
                # king cage lock square. Together they define the target cage. Use these
                # same squares throughout the phase without recalculating them.
                if qc is None or not qc.is_one_line:
                    return (
                        MemoryState("RULE", "4"),
                        "Phase 4 entry",
                        "Entered Phase 4 without a one-line quarter cage to determine lock squares.",
                    )
                r_lock, k_lock = get_lock_squares(qc)
                if qc.is_one_rank:
                    return MemoryState("RULE", "4.R1", r_lock, k_lock), None, None
                else:
                    return MemoryState("RULE", "4.F1", r_lock, k_lock), None, None
        elif phase == 5:
            # Enter if: there is the target cage.
            if has_target_cage(wk, wr, bk):
                assert qc is not None
                if qc.is_one_rank:
                    return MemoryState("RULE", "5.R1"), None, None
                elif qc.is_one_file:
                    return MemoryState("RULE", "5.F1"), None, None
                else:
                    return (
                        MemoryState("RULE", "5"),
                        "Phase 5 entry",
                        "Entered Phase 5 without a one-rank or one-file quarter cage.",
                    )

    return (
        MemoryState("RULE", "NONE"),
        "Phase entry",
        f"No phase entry condition held starting from phase {start_phase}.",
    )


def _legal_moves_for_piece(board: chess.Board, from_sq: int) -> List[chess.Move]:
    return [m for m in board.legal_moves if m.from_square == from_sq]


def _king_step_squares(wk: int) -> List[int]:
    """All squares on the board at king distance 1 from `wk` (geometric king steps)."""
    return [sq for sq in chess.SQUARES if king_distance(wk, sq) == 1]


def _execute_corner_mating_task_step1(
    board: chess.Board, wk: int, wr: int, bk: int, origin_rule: str, phase: int
) -> TurnDecision:
    """Execute step 1 of the corner mating task invoked by 1.1 or 2.1."""
    step_label = f"{origin_rule}(1)"
    resolved = MemoryState("RULE", origin_rule)

    # Follow A if the kings share a file; follow B if the kings share a rank.
    if sq_file(wk) == sq_file(bk):
        edge_file = sq_file(wk)
        if abs(sq_file(wr) - edge_file) <= 1:
            # 3-move manoeuvre, step 1:
            # Move the rook along its rank to the file two files away from the kings' edge file. *
            target_files = [f for f in range(8) if abs(f - edge_file) == 2]
            if len(target_files) != 1:
                return TurnDecision(resolved, (), origin_rule, "Ambiguous or missing file two files away from edge file.")
            tf = target_files[0]
            dest = chess.square(tf, sq_rank(wr))
            candidates = [chess.Move(wr, dest)] if dest != wr else []
            next_st = MemoryState("MANOEUVRE", f"{origin_rule}:A:2")
            choices = tuple(
                MoveChoice(m, origin_rule, step_label, phase, next_st, True, True)
                for m in candidates
            )
            return _finalize_decision(resolved, choices, origin_rule, step_label, True)
        else:
            # Otherwise: 1. Rank mate. Move the rook along its file onto Black's king's rank. This is mate. *
            dest = chess.square(sq_file(wr), sq_rank(bk))
            candidates = [chess.Move(wr, dest)] if dest != wr else []
            next_st = MemoryState("DONE", origin_rule)
            choices = tuple(
                MoveChoice(m, origin_rule, step_label, phase, next_st, False, True)
                for m in candidates
            )
            return _finalize_decision(resolved, choices, origin_rule, step_label, True)

    elif sq_rank(wk) == sq_rank(bk):
        edge_rank = sq_rank(wk)
        if abs(sq_rank(wr) - edge_rank) <= 1:
            # 3-move manoeuvre, step 1:
            # Move the rook along its file to the rank two ranks away from the kings' edge rank. *
            target_ranks = [r for r in range(8) if abs(r - edge_rank) == 2]
            if len(target_ranks) != 1:
                return TurnDecision(resolved, (), origin_rule, "Ambiguous or missing rank two ranks away from edge rank.")
            tr = target_ranks[0]
            dest = chess.square(sq_file(wr), tr)
            candidates = [chess.Move(wr, dest)] if dest != wr else []
            next_st = MemoryState("MANOEUVRE", f"{origin_rule}:B:2")
            choices = tuple(
                MoveChoice(m, origin_rule, step_label, phase, next_st, True, True)
                for m in candidates
            )
            return _finalize_decision(resolved, choices, origin_rule, step_label, True)
        else:
            # Otherwise: 1. File mate. Move the rook along its rank onto Black's king's file. This is mate. *
            dest = chess.square(sq_file(bk), sq_rank(wr))
            candidates = [chess.Move(wr, dest)] if dest != wr else []
            next_st = MemoryState("DONE", origin_rule)
            choices = tuple(
                MoveChoice(m, origin_rule, step_label, phase, next_st, False, True)
                for m in candidates
            )
            return _finalize_decision(resolved, choices, origin_rule, step_label, True)

    return TurnDecision(
        resolved,
        (),
        origin_rule,
        "Corner mating task invoked when kings share neither a file nor a rank.",
    )


def _execute_corner_mating_task_continuation(
    board: chess.Board, resolved: MemoryState
) -> TurnDecision:
    """Execute step 2 or 3 of the corner mating task."""
    wk, wr, bk = get_pieces(board)
    origin_rule, branch, step_str = resolved.target.split(":")
    step = int(step_str)
    phase = 1 if origin_rule == "1.1" else 2
    step_label = f"{origin_rule}({step})"

    if branch == "A":
        if step == 2:
            # 2. Rook waiting move. After Black's reply, move the rook one square along its
            # file farther from Black's king's rank. If that would leave the board, move
            # it one square the other way instead. *
            if sq_rank(wr) == sq_rank(bk):
                return TurnDecision(
                    resolved, (), step_label, "Rook and Black king share a rank in Corner Task A step 2."
                )
            dr_far = 1 if sq_rank(wr) > sq_rank(bk) else -1
            tr = sq_rank(wr) + dr_far
            if not (0 <= tr <= 7):
                tr = sq_rank(wr) - dr_far
            dest = chess.square(sq_file(wr), tr)
            candidates = [chess.Move(wr, dest)] if dest != wr else []
            next_st = MemoryState("MANOEUVRE", f"{origin_rule}:A:3")
            choices = tuple(
                MoveChoice(m, origin_rule, step_label, phase, next_st, True, True)
                for m in candidates
            )
            return _finalize_decision(resolved, choices, origin_rule, step_label, True)
        elif step == 3:
            # 3. Rank mate. After Black's reply, move the rook along its file onto
            # Black's king's rank. This is mate. *
            dest = chess.square(sq_file(wr), sq_rank(bk))
            candidates = [chess.Move(wr, dest)] if dest != wr else []
            next_st = MemoryState("DONE", origin_rule)
            choices = tuple(
                MoveChoice(m, origin_rule, step_label, phase, next_st, False, True)
                for m in candidates
            )
            return _finalize_decision(resolved, choices, origin_rule, step_label, True)

    elif branch == "B":
        if step == 2:
            # 2. Rook waiting move. After Black's reply, move the rook one square along its
            # rank farther from Black's king's file. If that would leave the board, move
            # it one square the other way instead. *
            if sq_file(wr) == sq_file(bk):
                return TurnDecision(
                    resolved, (), step_label, "Rook and Black king share a file in Corner Task B step 2."
                )
            df_far = 1 if sq_file(wr) > sq_file(bk) else -1
            tf = sq_file(wr) + df_far
            if not (0 <= tf <= 7):
                tf = sq_file(wr) - df_far
            dest = chess.square(tf, sq_rank(wr))
            candidates = [chess.Move(wr, dest)] if dest != wr else []
            next_st = MemoryState("MANOEUVRE", f"{origin_rule}:B:3")
            choices = tuple(
                MoveChoice(m, origin_rule, step_label, phase, next_st, True, True)
                for m in candidates
            )
            return _finalize_decision(resolved, choices, origin_rule, step_label, True)
        elif step == 3:
            # 3. File mate. After Black's reply, move the rook along its rank onto
            # Black's king's file. This is mate. *
            dest = chess.square(sq_file(bk), sq_rank(wr))
            candidates = [chess.Move(wr, dest)] if dest != wr else []
            next_st = MemoryState("DONE", origin_rule)
            choices = tuple(
                MoveChoice(m, origin_rule, step_label, phase, next_st, False, True)
                for m in candidates
            )
            return _finalize_decision(resolved, choices, origin_rule, step_label, True)

    return TurnDecision(resolved, (), origin_rule, f"Invalid corner task continuation {resolved.target}")


def _finalize_decision(
    resolved: MemoryState,
    choices: Tuple[MoveChoice, ...],
    rule_number: str,
    step_label: str,
    is_one_move: bool,
) -> TurnDecision:
    gap_rule: Optional[str] = None
    gap_reason: Optional[str] = None
    one_move_rule: Optional[str] = None
    one_move_count: Optional[int] = None

    if len(choices) == 0:
        gap_rule = step_label
        gap_reason = f"Rule/step {step_label} applied or was reached with no move."
    if is_one_move and len(choices) != 1:
        one_move_rule = step_label
        one_move_count = len(choices)

    return TurnDecision(
        resolved_state=resolved,
        choices=choices,
        gap_rule=gap_rule,
        gap_reason=gap_reason,
        one_move_violation_rule=one_move_rule,
        one_move_violation_count=one_move_count,
    )


def choose_white_moves(board: chess.Board, state: MemoryState = MemoryState()) -> TurnDecision:
    """Return all White moves permitted by the method on `board` with `state`."""
    resolved, gap_rule, gap_reason = resolve_state_for_white(board, state)
    if gap_rule is not None:
        return TurnDecision(resolved, (), gap_rule, gap_reason)

    wk, wr, bk = get_pieces(board)
    rook_moves = _legal_moves_for_piece(board, wr)
    king_moves = _legal_moves_for_piece(board, wk)
    geom_king_sqs = _king_step_squares(wk)

    # 1. Active multi-move manoeuvres
    if resolved.kind == "MANOEUVRE":
        if resolved.target.startswith(("1.1:", "2.1:")):
            return _execute_corner_mating_task_continuation(board, resolved)

        if resolved.target == "3.2(2)":
            # 2. Shrink with rook. After Black's reply, if our king is on the rook's rank,
            # move the rook one square along its file towards Black's king's rank.
            # Otherwise move the rook one square along its rank towards Black's king's file. *
            # If after the rook move there is a one-rank quarter cage or a one-file
            # quarter cage, then after Black's reply proceed to phase four. Otherwise,
            # after Black's reply continue with 3.1.
            if sq_rank(wk) == sq_rank(wr):
                if sq_rank(bk) == sq_rank(wr):
                    return TurnDecision(
                        resolved, (), "3.2(2)", "Black king shares rook's rank in 3.2(2).", "3.2(2)", 0
                    )
                dr = 1 if sq_rank(bk) > sq_rank(wr) else -1
                tr = sq_rank(wr) + dr
                target_sq = chess.square(sq_file(wr), tr) if 0 <= tr <= 7 else None
            else:
                if sq_file(bk) == sq_file(wr):
                    return TurnDecision(
                        resolved, (), "3.2(2)", "Black king shares rook's file in 3.2(2).", "3.2(2)", 0
                    )
                df = 1 if sq_file(bk) > sq_file(wr) else -1
                tf = sq_file(wr) + df
                target_sq = chess.square(tf, sq_rank(wr)) if 0 <= tf <= 7 else None

            choices_list: List[MoveChoice] = []
            if target_sq is not None:
                m = chess.Move(wr, target_sq)
                qc_after = get_quarter_cage(wk, target_sq, bk)
                if qc_after is not None and (qc_after.is_one_rank or qc_after.is_one_file):
                    next_st = MemoryState("PROCEED_PHASE", "4")
                else:
                    next_st = MemoryState("RULE", "3.1")
                choices_list.append(MoveChoice(m, "3.2", "3.2(2)", 3, next_st, True, True))
            return _finalize_decision(resolved, tuple(choices_list), "3.2", "3.2(2)", True)

        if resolved.target == "5.R2(2)":
            # 2. Rank mate. After Black's reply, move the rook along its file onto Black's
            # king's rank. That is mate. *
            dest = chess.square(sq_file(wr), sq_rank(bk))
            candidates = [chess.Move(wr, dest)] if dest != wr else []
            next_st = MemoryState("DONE", "5.R2")
            choices = tuple(
                MoveChoice(m, "5.R2", "5.R2(2)", 5, next_st, False, True)
                for m in candidates
            )
            return _finalize_decision(resolved, choices, "5.R2", "5.R2(2)", True)

        if resolved.target == "5.F2(2)":
            # 2. File mate. After Black's reply, move the rook along its rank onto Black's
            # king's file. That is mate. *
            dest = chess.square(sq_file(bk), sq_rank(wr))
            candidates = [chess.Move(wr, dest)] if dest != wr else []
            next_st = MemoryState("DONE", "5.F2")
            choices = tuple(
                MoveChoice(m, "5.F2", "5.F2(2)", 5, next_st, False, True)
                for m in candidates
            )
            return _finalize_decision(resolved, choices, "5.F2", "5.F2(2)", True)

        return TurnDecision(resolved, (), resolved.target, f"Unknown manoeuvre {resolved.target}")

    # 2. Rule evaluation by phase
    target = resolved.target

    # --- PHASE 1 ---
    if target == "1.1":
        # 1.1 Stalemate prevention. If Black's king is in a corner and the kings
        # are in opposition, perform the corner mating task.
        if bk in CORNERS and in_opposition(wk, bk):
            return _execute_corner_mating_task_step1(board, wk, wr, bk, "1.1", 1)

        # 1.2 Build the quarter cage. If the rook can move to a square guarded by
        # our king so that there is a valid quarter cage, do so - Then after any Black
        # move, proceed to phase three.
        cands_1_2: List[MoveChoice] = []
        for m in rook_moves:
            if is_guarded_by_our_king(m.to_square, wk):
                qc_after = get_quarter_cage(wk, m.to_square, bk)
                if qc_after is not None and qc_after.is_valid:
                    cands_1_2.append(
                        MoveChoice(m, "1.2", "1.2", 1, MemoryState("PROCEED_PHASE", "3"), True, False)
                    )
        if cands_1_2:
            return _finalize_decision(resolved, tuple(cands_1_2), "1.2", "1.2", False)

        # 1.3 Connect. If the rook can move to a square guarded by our king, do so -
        # Then after any Black move, proceed to phase two.
        cands_1_3: List[MoveChoice] = []
        for m in rook_moves:
            if is_guarded_by_our_king(m.to_square, wk):
                cands_1_3.append(
                    MoveChoice(m, "1.3", "1.3", 1, MemoryState("PROCEED_PHASE", "2"), True, False)
                )
        if cands_1_3:
            return _finalize_decision(resolved, tuple(cands_1_3), "1.3", "1.3", False)

        # 1.4 Prepare the connection. Move the rook to our king's file or an adjacent
        # file, or to our king's rank or an adjacent rank, to a square not attacked by
        # Black's king - Then after any Black move, continue with 1.1.
        cands_1_4: List[MoveChoice] = []
        for m in rook_moves:
            sq = m.to_square
            near_file = abs(sq_file(sq) - sq_file(wk)) <= 1
            near_rank = abs(sq_rank(sq) - sq_rank(wk)) <= 1
            not_attacked_by_bk = king_distance(sq, bk) > 1
            if (near_file or near_rank) and not_attacked_by_bk:
                cands_1_4.append(
                    MoveChoice(m, "1.4", "1.4", 1, MemoryState("RULE", "1.1"), True, False)
                )
        if cands_1_4:
            return _finalize_decision(resolved, tuple(cands_1_4), "1.4", "1.4", False)

        return TurnDecision(resolved, (), "Phase 1 (1.1-1.4)", "No rule in Phase 1 supplied a candidate move.")

    # --- PHASE 2 ---
    if target == "2.1":
        # 2.1 Stalemate prevention. If Black's king is in a corner and the kings
        # are in opposition, perform the corner mating task.
        if bk in CORNERS and in_opposition(wk, bk):
            return _execute_corner_mating_task_step1(board, wk, wr, bk, "2.1", 2)

        # 2.2 Build with the rook. If the rook can move to a square guarded by our king
        # which builds a valid quarter cage, do so - Then after any Black move, proceed
        # to phase three.
        cands_2_2: List[MoveChoice] = []
        for m in rook_moves:
            if is_guarded_by_our_king(m.to_square, wk):
                qc_after = get_quarter_cage(wk, m.to_square, bk)
                if qc_after is not None and qc_after.is_valid:
                    cands_2_2.append(
                        MoveChoice(m, "2.2", "2.2", 2, MemoryState("PROCEED_PHASE", "3"), True, False)
                    )
        if cands_2_2:
            return _finalize_decision(resolved, tuple(cands_2_2), "2.2", "2.2", False)

        # 2.3 Step the rook off the shared line. If the rook is on our king's rank,
        # move it one square along its file, in either direction. Otherwise the rook is
        # on our king's file: move it one square along its rank, in either direction -
        # Then after Black's move, if there is a valid quarter cage, proceed to phase
        # three. Otherwise, continue with 2.1.
        if sq_rank(wr) == sq_rank(wk):
            cands_2_3 = [
                MoveChoice(chess.Move(wr, chess.square(sq_file(wr), r)), "2.3", "2.3", 2, MemoryState("AFTER_2_3", "2.3"), True, False)
                for r in (sq_rank(wr) - 1, sq_rank(wr) + 1)
                if 0 <= r <= 7
            ]
            return _finalize_decision(resolved, tuple(cands_2_3), "2.3", "2.3", False)
        elif sq_file(wr) == sq_file(wk):
            cands_2_3 = [
                MoveChoice(chess.Move(wr, chess.square(f, sq_rank(wr))), "2.3", "2.3", 2, MemoryState("AFTER_2_3", "2.3"), True, False)
                for f in (sq_file(wr) - 1, sq_file(wr) + 1)
                if 0 <= f <= 7
            ]
            return _finalize_decision(resolved, tuple(cands_2_3), "2.3", "2.3", False)
        else:
            return TurnDecision(
                resolved, (), "2.3", "Reached 2.3 when rook is neither on our king's rank nor file."
            )

    # --- PHASE 3 ---
    if target == "3.1":
        qc = get_quarter_cage(wk, wr, bk)
        if qc is None or not qc.is_valid:
            return TurnDecision(
                resolved, (), "3.1", "In Phase 3 without a valid quarter cage."
            )

        # 3.1 Shrink. * If the rook can move to a square guarded by our king which
        # creates a smaller valid quarter cage with the same quarter cage corner, play
        # the move creating the smallest such valid quarter cage - Then if after White's
        # move there is a one-rank quarter cage or a one-file quarter cage, after any
        # Black move, proceed to phase four. Otherwise, after any Black move, continue
        # with 3.1.
        shrink_candidates: List[Tuple[int, chess.Move, QuarterCage]] = []
        for m in rook_moves:
            if is_guarded_by_our_king(m.to_square, wk):
                qc_after = get_quarter_cage(wk, m.to_square, bk)
                if (
                    qc_after is not None
                    and qc_after.is_valid
                    and qc_after.corner == qc.corner
                    and qc_after.size < qc.size
                ):
                    shrink_candidates.append((qc_after.size, m, qc_after))

        if shrink_candidates:
            min_size = min(s for s, _, _ in shrink_candidates)
            cands_3_1: List[MoveChoice] = []
            for s, m, qc_after in shrink_candidates:
                if s == min_size:
                    if qc_after.is_one_rank or qc_after.is_one_file:
                        next_st = MemoryState("PROCEED_PHASE", "4")
                    else:
                        next_st = MemoryState("RULE", "3.1")
                    cands_3_1.append(MoveChoice(m, "3.1", "3.1", 3, next_st, True, True))
            return _finalize_decision(resolved, tuple(cands_3_1), "3.1", "3.1", True)

        # Before checking rules 3.2-3.4, determine the king shrink targets from the
        # rook's current square.
        targets = get_king_shrink_targets(qc)

        # 3.2 Shrink with king and rook. If our king can move to a king shrink target,
        # perform this two-move manoeuvre:
        # 1. King to shrink target. Move our king to the king shrink target. *
        cands_3_2 = [
            MoveChoice(m, "3.2", "3.2(1)", 3, MemoryState("MANOEUVRE", "3.2(2)"), True, True)
            for m in king_moves
            if m.to_square in targets
        ]
        if cands_3_2:
            return _finalize_decision(resolved, tuple(cands_3_2), "3.2", "3.2(1)", True)

        # 3.3 King waiting move. * If our king is at king distance one from a king shrink
        # target but cannot move onto it because Black's king attacks it:
        attacked_nearby_targets = [
            t for t in targets
            if king_distance(wk, t) == 1 and king_distance(bk, t) == 1
        ]
        if attacked_nearby_targets:
            next_st = MemoryState("RULE", "3.1")
            if sq_file(wk) == sq_file(wr):
                # Move our king along its rank onto Black's king's file.
                cands_3_3 = [
                    MoveChoice(chess.Move(wk, sq), "3.3", "3.3", 3, next_st, True, True)
                    for sq in geom_king_sqs
                    if sq_rank(sq) == sq_rank(wk) and sq_file(sq) == sq_file(bk)
                ]
            elif sq_file(wk) == sq_file(bk):
                # Move our king along its rank onto the rook's file, guarding the rook.
                cands_3_3 = [
                    MoveChoice(chess.Move(wk, sq), "3.3", "3.3", 3, next_st, True, True)
                    for sq in geom_king_sqs
                    if sq_rank(sq) == sq_rank(wk)
                    and sq_file(sq) == sq_file(wr)
                    and is_guarded_by_our_king(wr, sq)
                ]
            elif sq_rank(wk) == sq_rank(wr):
                # Move our king along its file onto Black's king's rank.
                cands_3_3 = [
                    MoveChoice(chess.Move(wk, sq), "3.3", "3.3", 3, next_st, True, True)
                    for sq in geom_king_sqs
                    if sq_file(sq) == sq_file(wk) and sq_rank(sq) == sq_rank(bk)
                ]
            else:
                # Move our king along its file onto the rook's rank, guarding the rook.
                cands_3_3 = [
                    MoveChoice(chess.Move(wk, sq), "3.3", "3.3", 3, next_st, True, True)
                    for sq in geom_king_sqs
                    if sq_file(sq) == sq_file(wk)
                    and sq_rank(sq) == sq_rank(wr)
                    and is_guarded_by_our_king(wr, sq)
                ]
            return _finalize_decision(resolved, tuple(cands_3_3), "3.3", "3.3", True)

        # 3.4 Approach. Move our king along its rank onto the rook's file, or along
        # its file onto the rook's rank. Either move may be chosen. Then after any
        # Black move, continue with 3.1.
        next_st = MemoryState("RULE", "3.1")
        cands_3_4 = [
            MoveChoice(chess.Move(wk, sq), "3.4", "3.4", 3, next_st, True, False)
            for sq in geom_king_sqs
            if (sq_rank(sq) == sq_rank(wk) and sq_file(sq) == sq_file(wr))
            or (sq_file(sq) == sq_file(wk) and sq_rank(sq) == sq_rank(wr))
        ]
        if cands_3_4:
            return _finalize_decision(resolved, tuple(cands_3_4), "3.4", "3.4", False)

        return TurnDecision(resolved, (), "Phase 3 (3.1-3.4)", "No rule in Phase 3 supplied a candidate move.")

    # --- PHASE 4 (Rank: 4.R1-4.R4) ---
    if target == "4.R1":
        qc = get_quarter_cage(wk, wr, bk)
        if qc is None or not qc.is_valid:
            return TurnDecision(resolved, (), "4.R1", "In Phase 4.R without a valid quarter cage.")
        r_lock = resolved.rook_lock
        k_lock = resolved.king_lock
        if r_lock is None or k_lock is None:
            return TurnDecision(resolved, (), "4.R1", "Missing remembered lock squares in Phase 4.R.")

        next_4r1 = MemoryState("RULE", "4.R1", r_lock, k_lock)

        # 4.R1 Approach or reach the rook cage lock square. *
        if wr != r_lock:
            shrink_cands: List[Tuple[int, chess.Move]] = []
            for m in rook_moves:
                if is_guarded_by_our_king(m.to_square, wk):
                    qc_after = get_quarter_cage(wk, m.to_square, bk)
                    if (
                        qc_after is not None
                        and qc_after.is_valid
                        and qc_after.corner == qc.corner
                        and qc_after.size < qc.size
                    ):
                        shrink_cands.append((qc_after.size, m))
            if shrink_cands:
                min_s = min(s for s, _ in shrink_cands)
                cands_4r1 = tuple(
                    MoveChoice(m, "4.R1", "4.R1", 4, next_4r1, True, True)
                    for s, m in shrink_cands
                    if s == min_s
                )
                return _finalize_decision(resolved, cands_4r1, "4.R1", "4.R1", True)

        # 4.R2 Build the target cage. *
        if wr == r_lock:
            cands_4r2 = tuple(
                MoveChoice(m, "4.R2", "4.R2", 4, MemoryState("RULE", "5.R1"), True, True)
                for m in king_moves
                if m.to_square == k_lock
            )
            if cands_4r2:
                return _finalize_decision(resolved, cands_4r2, "4.R2", "4.R2", True)

        # 4.R3 King backward step to force shrinking. *
        # If the kings share a file with one square between them, move our king onto
        # the rook's file, guarding the rook - Then after any Black move, continue with 4.R1.
        if sq_file(wk) == sq_file(bk) and abs(sq_rank(wk) - sq_rank(bk)) == 2:
            cands_4r3 = tuple(
                MoveChoice(chess.Move(wk, sq), "4.R3", "4.R3", 4, next_4r1, True, True)
                for sq in geom_king_sqs
                if sq_file(sq) == sq_file(wr) and sq != wr and is_guarded_by_our_king(wr, sq)
            )
            return _finalize_decision(resolved, cands_4r3, "4.R3", "4.R3", True)

        # 4.R4 Approach the king cage lock square. *
        if sq_rank(wk) == sq_rank(k_lock):
            # Move our king one square along that rank towards the king cage lock square.
            if sq_file(wk) == sq_file(k_lock):
                return TurnDecision(resolved, (), "4.R4", "King already on king_lock file in 4.R4 branch 1.", "4.R4", 0)
            df = 1 if sq_file(k_lock) > sq_file(wk) else -1
            dest = chess.square(sq_file(wk) + df, sq_rank(wk))
            cands_4r4 = (MoveChoice(chess.Move(wk, dest), "4.R4", "4.R4", 4, next_4r1, True, True),)
            return _finalize_decision(resolved, cands_4r4, "4.R4", "4.R4", True)
        elif sq_rank(wk) == sq_rank(wr):
            # Otherwise, if our king is on the rook's rank, move our king diagonally to
            # the square that guards the rook and is outside the valid quarter cage.
            cands_4r4 = tuple(
                MoveChoice(chess.Move(wk, sq), "4.R4", "4.R4", 4, next_4r1, True, True)
                for sq in geom_king_sqs
                if abs(sq_file(sq) - sq_file(wk)) == 1
                and abs(sq_rank(sq) - sq_rank(wk)) == 1
                and is_guarded_by_our_king(wr, sq)
                and not qc.contains(sq)
            )
            return _finalize_decision(resolved, cands_4r4, "4.R4", "4.R4", True)
        else:
            # Otherwise, move our king one square along its file onto the rook's rank.
            cands_4r4 = tuple(
                MoveChoice(chess.Move(wk, sq), "4.R4", "4.R4", 4, next_4r1, True, True)
                for sq in geom_king_sqs
                if sq_file(sq) == sq_file(wk)
                and abs(sq_rank(sq) - sq_rank(wk)) == 1
                and sq_rank(sq) == sq_rank(wr)
            )
            return _finalize_decision(resolved, cands_4r4, "4.R4", "4.R4", True)

    # --- PHASE 4 (File: 4.F1-4.F4) ---
    if target == "4.F1":
        qc = get_quarter_cage(wk, wr, bk)
        if qc is None or not qc.is_valid:
            return TurnDecision(resolved, (), "4.F1", "In Phase 4.F without a valid quarter cage.")
        r_lock = resolved.rook_lock
        k_lock = resolved.king_lock
        if r_lock is None or k_lock is None:
            return TurnDecision(resolved, (), "4.F1", "Missing remembered lock squares in Phase 4.F.")

        next_4f1 = MemoryState("RULE", "4.F1", r_lock, k_lock)

        # 4.F1 Approach or reach the rook cage lock square. *
        if wr != r_lock:
            shrink_cands_f: List[Tuple[int, chess.Move]] = []
            for m in rook_moves:
                if is_guarded_by_our_king(m.to_square, wk):
                    qc_after = get_quarter_cage(wk, m.to_square, bk)
                    if (
                        qc_after is not None
                        and qc_after.is_valid
                        and qc_after.corner == qc.corner
                        and qc_after.size < qc.size
                    ):
                        shrink_cands_f.append((qc_after.size, m))
            if shrink_cands_f:
                min_s = min(s for s, _ in shrink_cands_f)
                cands_4f1 = tuple(
                    MoveChoice(m, "4.F1", "4.F1", 4, next_4f1, True, True)
                    for s, m in shrink_cands_f
                    if s == min_s
                )
                return _finalize_decision(resolved, cands_4f1, "4.F1", "4.F1", True)

        # 4.F2 Build the target cage. *
        if wr == r_lock:
            cands_4f2 = tuple(
                MoveChoice(m, "4.F2", "4.F2", 4, MemoryState("RULE", "5.F1"), True, True)
                for m in king_moves
                if m.to_square == k_lock
            )
            if cands_4f2:
                return _finalize_decision(resolved, cands_4f2, "4.F2", "4.F2", True)

        # 4.F3 King backward step to force shrinking. *
        # If the kings share a rank with one square between them, move our king onto
        # the rook's rank, guarding the rook - Then after any Black move, continue with 4.F1.
        if sq_rank(wk) == sq_rank(bk) and abs(sq_file(wk) - sq_file(bk)) == 2:
            cands_4f3 = tuple(
                MoveChoice(chess.Move(wk, sq), "4.F3", "4.F3", 4, next_4f1, True, True)
                for sq in geom_king_sqs
                if sq_rank(sq) == sq_rank(wr) and sq != wr and is_guarded_by_our_king(wr, sq)
            )
            return _finalize_decision(resolved, cands_4f3, "4.F3", "4.F3", True)

        # 4.F4 Approach the king cage lock square. *
        if sq_file(wk) == sq_file(k_lock):
            # Move our king one square along that file towards the king cage lock square.
            if sq_rank(wk) == sq_rank(k_lock):
                return TurnDecision(resolved, (), "4.F4", "King already on king_lock rank in 4.F4 branch 1.", "4.F4", 0)
            dr = 1 if sq_rank(k_lock) > sq_rank(wk) else -1
            dest = chess.square(sq_file(wk), sq_rank(wk) + dr)
            cands_4f4 = (MoveChoice(chess.Move(wk, dest), "4.F4", "4.F4", 4, next_4f1, True, True),)
            return _finalize_decision(resolved, cands_4f4, "4.F4", "4.F4", True)
        elif sq_file(wk) == sq_file(wr):
            # Otherwise, if our king is on the rook's file, move our king diagonally to
            # the square that guards the rook and is outside the valid quarter cage.
            cands_4f4 = tuple(
                MoveChoice(chess.Move(wk, sq), "4.F4", "4.F4", 4, next_4f1, True, True)
                for sq in geom_king_sqs
                if abs(sq_file(sq) - sq_file(wk)) == 1
                and abs(sq_rank(sq) - sq_rank(wk)) == 1
                and is_guarded_by_our_king(wr, sq)
                and not qc.contains(sq)
            )
            return _finalize_decision(resolved, cands_4f4, "4.F4", "4.F4", True)
        else:
            # Otherwise, move our king one square along its rank onto the rook's file.
            cands_4f4 = tuple(
                MoveChoice(chess.Move(wk, sq), "4.F4", "4.F4", 4, next_4f1, True, True)
                for sq in geom_king_sqs
                if sq_rank(sq) == sq_rank(wk)
                and abs(sq_file(sq) - sq_file(wk)) == 1
                and sq_file(sq) == sq_file(wr)
            )
            return _finalize_decision(resolved, cands_4f4, "4.F4", "4.F4", True)

    # --- PHASE 5 (Rank: 5.R1-5.R2) ---
    if target == "5.R1":
        qc = get_quarter_cage(wk, wr, bk)
        if qc is None:
            return TurnDecision(resolved, (), "5.R1", "In Phase 5.R without a quarter cage.")
        # 5.R1 Mate. * If Black's king is in the quarter cage's corner, move the
        # rook along its file onto Black's king's rank. That is mate.
        if bk == qc.corner:
            dest = chess.square(sq_file(wr), sq_rank(bk))
            cands_5r1 = (
                (MoveChoice(chess.Move(wr, dest), "5.R1", "5.R1", 5, MemoryState("DONE", "5.R1"), False, True),)
                if dest != wr else ()
            )
            return _finalize_decision(resolved, cands_5r1, "5.R1", "5.R1", True)

        # 5.R2 Wait and mate. Perform this two-move manoeuvre:
        # 1. Rook waiting move. Move the rook one square along its file to the square
        # guarded by our king. *
        cands_5r2 = tuple(
            MoveChoice(chess.Move(wr, chess.square(sq_file(wr), r)), "5.R2", "5.R2(1)", 5, MemoryState("MANOEUVRE", "5.R2(2)"), True, True)
            for r in (sq_rank(wr) - 1, sq_rank(wr) + 1)
            if 0 <= r <= 7 and is_guarded_by_our_king(chess.square(sq_file(wr), r), wk)
        )
        return _finalize_decision(resolved, cands_5r2, "5.R2", "5.R2(1)", True)

    # --- PHASE 5 (File: 5.F1-5.F2) ---
    if target == "5.F1":
        qc = get_quarter_cage(wk, wr, bk)
        if qc is None:
            return TurnDecision(resolved, (), "5.F1", "In Phase 5.F without a quarter cage.")
        # 5.F1 Mate. * If Black's king is in the quarter cage's corner, move the
        # rook along its rank onto Black's king's file. That is mate.
        if bk == qc.corner:
            dest = chess.square(sq_file(bk), sq_rank(wr))
            cands_5f1 = (
                (MoveChoice(chess.Move(wr, dest), "5.F1", "5.F1", 5, MemoryState("DONE", "5.F1"), False, True),)
                if dest != wr else ()
            )
            return _finalize_decision(resolved, cands_5f1, "5.F1", "5.F1", True)

        # 5.F2 Wait and mate. Perform this two-move manoeuvre:
        # 1. Rook waiting move. Move the rook one square along its rank to the square
        # guarded by our king. *
        cands_5f2 = tuple(
            MoveChoice(chess.Move(wr, chess.square(f, sq_rank(wr))), "5.F2", "5.F2(1)", 5, MemoryState("MANOEUVRE", "5.F2(2)"), True, True)
            for f in (sq_file(wr) - 1, sq_file(wr) + 1)
            if 0 <= f <= 7 and is_guarded_by_our_king(chess.square(f, sq_rank(wr)), wk)
        )
        return _finalize_decision(resolved, cands_5f2, "5.F2", "5.F2(1)", True)

    return TurnDecision(resolved, (), target, f"Unhandled target {target}")
