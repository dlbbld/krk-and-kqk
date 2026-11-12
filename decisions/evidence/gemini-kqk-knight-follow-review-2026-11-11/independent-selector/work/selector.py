"""Phase 4 (`mate`) rule evaluators, complete 4-phase selector, and Black-reply advancement.

Implements Phase 4 (Rules 4.1 and 4.2) of `/review/instructions.md` and dispatches
Phases 1-2 (`/review/core.py`), Phase 3 (`/review/phase_three.py`), and Phase 4
according to the written phase entry conditions and named-rule continuations,
including advancement after every legal Black reply while preserving all candidate
records and audit flags.
"""

from __future__ import annotations

from dataclasses import dataclass, replace
from typing import Optional
import chess

import core
import phase_three


# ---------------------------------------------------------------------------
# Rule quotations (`### Phase four: mate`)
# ---------------------------------------------------------------------------

RULE_4_1_QUOTE = (
    "4.1 Reach the support mating square. * If our king is not on the support "
    "mating square, move it one square, staying outside the valid quarter cage. "
    "If our king shares the support mating square's rank or file, step along "
    "that line towards it. Otherwise, step diagonally towards the support mating "
    "square. If that step would enter the valid quarter cage, take a straight "
    "step towards the support mating square along a rank or file, staying "
    "outside the valid quarter cage. Then after any Black move, continue with 4.1."
)

RULE_4_2_QUOTE = (
    "4.2 Mate. * Move the queen to the mating square. This is mate."
)

RULE_QUOTES: dict[str, str] = {
    "4.1": RULE_4_1_QUOTE,
    "4.2": RULE_4_2_QUOTE,
}


# ---------------------------------------------------------------------------
# Phase 4 entry condition and Rules 4.1 - 4.2
# ---------------------------------------------------------------------------


def phase4_entry_condition(board: chess.Board) -> bool:
    """**Enter if:** the final cage is present."""
    return core.has_final_cage(board)


def _rule_4_1_precondition(board: chess.Board) -> bool:
    """True when a final cage is present and our king is not on its support mating square."""
    final_cage = core.get_final_cage(board)
    if final_cage is None:
        return False
    row = core.get_finishing_row_for_final_cage(final_cage, fen=board.fen())
    pieces = core.get_kqk_squares(board)
    return pieces.white_king != row.support_mating_square


def rule_4_1_candidates(board: chess.Board) -> tuple[core.CandidateMove, ...]:
    """Evaluate Rule 4.1 (`Reach the support mating square`) and return all allowed candidates."""
    final_cage = core.get_final_cage(board)
    if final_cage is None:
        return ()

    row = core.get_finishing_row_for_final_cage(final_cage, fen=board.fen())
    support_sq = row.support_mating_square
    pieces = core.get_kqk_squares(board)
    wk_sq = pieces.white_king

    if wk_sq == support_sq:
        return ()

    wk_f = chess.square_file(wk_sq)
    wk_r = chess.square_rank(wk_sq)
    sup_f = chess.square_file(support_sq)
    sup_r = chess.square_rank(support_sq)

    df = sup_f - wk_f
    dr = sup_r - wk_r
    step_f = 0 if df == 0 else (1 if df > 0 else -1)
    step_r = 0 if dr == 0 else (1 if dr > 0 else -1)

    if wk_f == sup_f or wk_r == sup_r:
        line_sq = chess.square(wk_f + step_f, wk_r + step_r)
        target_squares: tuple[chess.Square, ...] = (
            (line_sq,) if line_sq not in final_cage.squares else ()
        )
    else:
        diag_sq = chess.square(wk_f + step_f, wk_r + step_r)
        if diag_sq not in final_cage.squares:
            target_squares = (diag_sq,)
        else:
            rank_step_sq = chess.square(wk_f + step_f, wk_r)
            file_step_sq = chess.square(wk_f, wk_r + step_r)
            target_squares = tuple(
                sq
                for sq in (rank_step_sq, file_step_sq)
                if sq not in final_cage.squares
            )

    if not target_squares:
        return ()

    continuation = core.Continuation(
        kind=core.ContinuationKind.CONTINUE_RULE,
        target_rule="4.1",
        requires_black_move=True,
        authorizes_mate_termination=False,
        description="after any Black move, continue with 4.1",
    )

    candidates: list[core.CandidateMove] = []
    for move in board.legal_moves:
        if move.from_square != wk_sq:
            continue
        if move.to_square not in target_squares:
            continue
        if move.to_square in final_cage.squares:
            continue

        candidates.append(
            core._build_candidate(
                board=board,
                move=move,
                phase=4,
                rule_id="4.1",
                continuation=continuation,
                rule_quotation=RULE_4_1_QUOTE,
            )
        )

    return tuple(candidates)


def _rule_4_2_precondition(board: chess.Board) -> bool:
    """True when a final cage is present so its mating square is defined."""
    return core.has_final_cage(board)


def rule_4_2_candidates(board: chess.Board) -> tuple[core.CandidateMove, ...]:
    """Evaluate Rule 4.2 (`Mate`) and return all allowed candidates."""
    final_cage = core.get_final_cage(board)
    if final_cage is None:
        return ()

    row = core.get_finishing_row_for_final_cage(final_cage, fen=board.fen())
    mating_sq = row.mating_square
    pieces = core.get_kqk_squares(board)
    q_sq = pieces.white_queen

    continuation = core.Continuation(
        kind=core.ContinuationKind.FINISHED_MATE,
        requires_black_move=False,
        authorizes_mate_termination=True,
        description="This is mate",
    )

    candidates: list[core.CandidateMove] = []
    for move in board.legal_moves:
        if move.from_square != q_sq:
            continue
        if move.to_square != mating_sq:
            continue

        candidate = core._build_candidate(
            board=board,
            move=move,
            phase=4,
            rule_id="4.2",
            continuation=continuation,
            rule_quotation=RULE_4_2_QUOTE,
        )
        if not candidate.delivers_mate and candidate.continuation_mismatch is None:
            mismatch = core.GapReport(
                kind=core.GapKind.CONTINUATION_MISMATCH,
                fen=board.fen(),
                phase=4,
                rule_id="4.2",
                message=(
                    f"DEEP RED continuation mismatch in rule 4.2: move "
                    f"{candidate.san} ({candidate.uci}) does not deliver checkmate "
                    f"({candidate.post_fen}), contradicting 'This is mate.'"
                ),
                quotation=RULE_4_2_QUOTE,
            )
            candidate = replace(candidate, continuation_mismatch=mismatch)

        candidates.append(candidate)

    return tuple(candidates)


PHASE_4_RULES = (
    ("4.1", True, rule_4_1_candidates),
    ("4.2", True, rule_4_2_candidates),
)

_STAR_PRECONDITIONS = {
    "4.1": _rule_4_1_precondition,
    "4.2": _rule_4_2_precondition,
}


def select_phase4(
    board: chess.Board,
    start_rule: str = "4.1",
    check_entry: bool = True,
) -> core.SelectionResult:
    """Run Phase 4 rule selection on `board` starting at `start_rule`.

    If `check_entry` is True and Phase 4's entry condition (`has_final_cage`)
    does not hold, returns `entered_phase=False` and `skipped_to_phase=None`.
    When continuing directly at a named rule (`check_entry=False`), evaluates
    rules in order starting at `start_rule` without rechecking the phase entry
    condition, returning the first rule that supplies a candidate while
    preserving ties, `*` violations, and continuation/instruction gaps.
    """
    rule_ids = [r[0] for r in PHASE_4_RULES]
    if start_rule not in rule_ids:
        raise ValueError(f"Unknown Phase 4 rule: {start_rule!r}")

    if check_entry and not phase4_entry_condition(board):
        return core.SelectionResult(
            fen=board.fen(),
            entered_phase=False,
            phase=4,
            rule_id=None,
            is_star_rule=False,
            skipped_to_phase=None,
            entry_reason="Phase 4 skipped: the final cage is not present.",
        )

    start_idx = rule_ids.index(start_rule)
    accumulated_gaps: list[core.GapReport] = []

    for rule_id, is_star, fn in PHASE_4_RULES[start_idx:]:
        candidates = fn(board)
        if candidates:
            if is_star and len(candidates) != 1:
                accumulated_gaps.append(
                    core.GapReport(
                        kind=core.GapKind.STAR_UNIQUENESS_VIOLATION,
                        fen=board.fen(),
                        phase=4,
                        rule_id=rule_id,
                        message=(
                            f"Star uniqueness violation in rule {rule_id}: (*) rule "
                            f"supplied {len(candidates)} candidate moves "
                            f"({[c.san for c in candidates]}), expected exactly 1."
                        ),
                        quotation=RULE_QUOTES[rule_id],
                    )
                )
            for c in candidates:
                if c.continuation_mismatch is not None:
                    accumulated_gaps.append(c.continuation_mismatch)

            return core.SelectionResult(
                fen=board.fen(),
                entered_phase=True,
                phase=4,
                rule_id=rule_id,
                is_star_rule=is_star,
                candidates=candidates,
                gaps=tuple(accumulated_gaps),
                entry_reason=(
                    "Entered Phase 4 via entry condition."
                    if check_entry
                    else f"Continued directly at rule {start_rule}."
                ),
            )

        precond_fn = _STAR_PRECONDITIONS.get(rule_id)
        if is_star and precond_fn is not None and precond_fn(board):
            accumulated_gaps.append(
                core.GapReport(
                    kind=core.GapKind.STAR_UNIQUENESS_VIOLATION,
                    fen=board.fen(),
                    phase=4,
                    rule_id=rule_id,
                    message=(
                        f"Star uniqueness violation in rule {rule_id}: (*) rule "
                        "precondition held, but 0 legal candidate moves were available."
                    ),
                    quotation=RULE_QUOTES[rule_id],
                )
            )

    accumulated_gaps.append(
        core.GapReport(
            kind=core.GapKind.INSTRUCTION_GAP,
            fen=board.fen(),
            phase=4,
            rule_id=start_rule,
            message=(
                f"Phase 4 exhausted starting from rule {start_rule}: none of rules "
                f"{rule_ids[start_idx:]} supplied a candidate move."
            ),
        )
    )
    return core.SelectionResult(
        fen=board.fen(),
        entered_phase=True,
        phase=4,
        rule_id=None,
        is_star_rule=False,
        candidates=(),
        gaps=tuple(accumulated_gaps),
        entry_reason=(
            "Entered Phase 4 via entry condition, but no rule matched."
            if check_entry
            else f"Continued at rule {start_rule}, but no rule matched."
        ),
    )


phase_four_entry_condition = phase4_entry_condition
select_phase_four = select_phase4


# ---------------------------------------------------------------------------
# Complete 4-phase selector dispatching `core`, `phase_three`, and Phase 4
# ---------------------------------------------------------------------------

PHASE_1_RULE_IDS: tuple[str, ...] = ("1.1", "1.2", "1.3")
PHASE_2_RULE_IDS: tuple[str, ...] = ("2.1",)
PHASE_3_RULE_IDS: tuple[str, ...] = ("3.1", "3.2", "3.3", "3.4", "3.5", "3.6")
PHASE_4_RULE_IDS: tuple[str, ...] = ("4.1", "4.2")


def select_move(
    board: chess.Board,
    state: Optional[core.MethodState] = None,
) -> core.SelectionResult:
    """Dispatch Phases 1-2 (`core`), Phase 3 (`phase_three`), and Phase 4 (`selector`).

    - `ResumeMode.FINISHED`: returns an unentered `SelectionResult` indicating the
      method is already finished.
    - `ResumeMode.CONTINUE_RULE`: jumps directly to `state.target_rule` in its
      corresponding module without rechecking the phase entry condition, then
      evaluates rules in order from that rule within the phase.
    - `ResumeMode.START` or `ResumeMode.PROCEED_PHASE`: checks phase entry
      conditions in forward order starting at `state.target_phase` (default 1),
      skipping any phase whose entry condition does not hold and evaluating the
      first phase whose entry condition holds.
    """
    if state is None:
        state = core.MethodState.initial()

    if state.mode == core.ResumeMode.FINISHED:
        return core.SelectionResult(
            fen=board.fen(),
            entered_phase=False,
            phase=None,
            rule_id=None,
            is_star_rule=False,
            entry_reason="Method state is already finished.",
        )

    if state.mode == core.ResumeMode.CONTINUE_RULE:
        target_rule = state.target_rule
        if target_rule in PHASE_1_RULE_IDS or target_rule in PHASE_2_RULE_IDS:
            return core.select_phases_one_and_two(board, state)
        if target_rule in PHASE_3_RULE_IDS:
            return phase_three.select_phase3(
                board, start_rule=target_rule, check_entry=False
            )
        if target_rule in PHASE_4_RULE_IDS:
            return select_phase4(
                board, start_rule=target_rule, check_entry=False
            )
        raise ValueError(f"Unknown target_rule in MethodState: {target_rule!r}")

    if state.mode not in (core.ResumeMode.START, core.ResumeMode.PROCEED_PHASE):
        raise ValueError(f"Unsupported ResumeMode in MethodState: {state.mode!r}")

    start_phase = state.target_phase if state.target_phase is not None else 1
    if start_phase not in (1, 2, 3, 4):
        raise ValueError(f"Invalid target_phase in MethodState: {start_phase!r}")

    if start_phase in (1, 2):
        p12 = core.select_phases_one_and_two(board, state)
        if p12.entered_phase:
            return p12
        start_phase = p12.skipped_to_phase or 3

    if start_phase == 3:
        p3 = phase_three.select_phase3(board, start_rule="3.1", check_entry=True)
        if p3.entered_phase:
            return p3
        start_phase = p3.skipped_to_phase or 4

    if start_phase == 4:
        p4 = select_phase4(board, start_rule="4.1", check_entry=True)
        if p4.entered_phase:
            return p4
        gap = core.GapReport(
            kind=core.GapKind.INSTRUCTION_GAP,
            fen=board.fen(),
            phase=4,
            rule_id=None,
            message=(
                "No phase entry condition held through Phase 4: Phase 4 entry "
                "condition (`has_final_cage`) is false and no later phase exists."
            ),
        )
        return replace(p4, gaps=(*p4.gaps, gap))

    raise ValueError(f"Unhandled phase progression state: {start_phase!r}")


select = select_move
select_all_phases = select_move
select_candidates = select_move
dispatch_selector = select_move


# ---------------------------------------------------------------------------
# Selector advancement after every legal Black reply
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class BlackReplyTransition:
    """Advancement record after a single legal Black reply to a White `CandidateMove`."""

    candidate: core.CandidateMove
    black_move: chess.Move
    black_san: str
    black_uci: str
    post_black_fen: str
    next_state: core.MethodState
    next_selection: Optional[core.SelectionResult] = None
    gaps: tuple[core.GapReport, ...] = ()

    @property
    def fen_after_black(self) -> str:
        return self.post_black_fen

    @property
    def board_after_black(self) -> chess.Board:
        return chess.Board(self.post_black_fen)

    @property
    def state_after_black(self) -> core.MethodState:
        return self.next_state


BlackReplyAdvancement = BlackReplyTransition


@dataclass(frozen=True)
class CandidateAdvancement:
    """Advancement of a single White `CandidateMove` across all legal Black replies."""

    candidate: core.CandidateMove
    terminal_state: Optional[core.MethodState] = None
    replies: tuple[BlackReplyTransition, ...] = ()
    gaps: tuple[core.GapReport, ...] = ()

    @property
    def move(self) -> chess.Move:
        return self.candidate.move

    @property
    def san(self) -> str:
        return self.candidate.san

    @property
    def uci(self) -> str:
        return self.candidate.uci

    @property
    def phase(self) -> int:
        return self.candidate.phase

    @property
    def rule_id(self) -> str:
        return self.candidate.rule_id

    @property
    def has_continuation_mismatch(self) -> bool:
        return self.candidate.continuation_mismatch is not None


@dataclass(frozen=True)
class TurnAdvancement:
    """Complete turn selection and advancement across every legal Black reply."""

    state: core.MethodState
    selection: core.SelectionResult
    candidate_advancements: tuple[CandidateAdvancement, ...] = ()
    gaps: tuple[core.GapReport, ...] = ()

    @property
    def fen(self) -> str:
        return self.selection.fen

    @property
    def entered_phase(self) -> bool:
        return self.selection.entered_phase

    @property
    def phase(self) -> Optional[int]:
        return self.selection.phase

    @property
    def rule_id(self) -> Optional[str]:
        return self.selection.rule_id

    @property
    def is_star_rule(self) -> bool:
        return self.selection.is_star_rule

    @property
    def candidates(self) -> tuple[core.CandidateMove, ...]:
        return self.selection.candidates

    @property
    def star_violation(self) -> bool:
        return self.selection.star_violation

    @property
    def has_continuation_mismatch(self) -> bool:
        return self.selection.has_continuation_mismatch


SelectorAdvancement = TurnAdvancement


def advance_state_after_black_reply(
    candidate: core.CandidateMove,
    black_move: chess.Move,
    post_white_board: Optional[chess.Board] = None,
) -> tuple[chess.Board, core.MethodState]:
    """Push legal `black_move` after `candidate` and resolve the next `MethodState`."""
    board_after_white = (
        post_white_board.copy()
        if post_white_board is not None
        else chess.Board(candidate.post_fen)
    )
    if black_move not in board_after_white.legal_moves:
        raise ValueError(
            f"Illegal Black reply {black_move.uci()} after White candidate "
            f"{candidate.san} ({candidate.post_fen})."
        )

    board_after_black = board_after_white.copy()
    board_after_black.push(black_move)
    next_state = core.resolve_continuation_after_black_move(
        continuation=candidate.continuation,
        board_after_black=board_after_black,
        selecting_rule_id=candidate.rule_id,
    )
    return board_after_black, next_state


def advance_after_black_reply(
    candidate: core.CandidateMove,
    black_move: chess.Move,
    post_white_board: Optional[chess.Board] = None,
    select_next: bool = True,
) -> BlackReplyTransition:
    """Advance `candidate` by one legal `black_move` and optionally run the next selection."""
    board_after_white = (
        post_white_board.copy()
        if post_white_board is not None
        else chess.Board(candidate.post_fen)
    )
    if black_move not in board_after_white.legal_moves:
        raise ValueError(
            f"Illegal Black reply {black_move.uci()} after White candidate "
            f"{candidate.san} ({candidate.post_fen})."
        )

    black_san = board_after_white.san(black_move)
    black_uci = black_move.uci()
    board_after_black, next_state = advance_state_after_black_reply(
        candidate=candidate,
        black_move=black_move,
        post_white_board=board_after_white,
    )

    next_selection: Optional[core.SelectionResult] = None
    reply_gaps: list[core.GapReport] = []
    if candidate.continuation_mismatch is not None:
        reply_gaps.append(candidate.continuation_mismatch)

    if select_next and next_state.mode != core.ResumeMode.FINISHED:
        next_selection = select_move(board_after_black, next_state)
        reply_gaps.extend(next_selection.gaps)

    return BlackReplyTransition(
        candidate=candidate,
        black_move=black_move,
        black_san=black_san,
        black_uci=black_uci,
        post_black_fen=board_after_black.fen(),
        next_state=next_state,
        next_selection=next_selection,
        gaps=tuple(reply_gaps),
    )


def advance_candidate_after_black_replies(
    candidate: core.CandidateMove,
    select_next: bool = True,
) -> CandidateAdvancement:
    """Advance `candidate` across every legal Black reply while preserving audit flags."""
    post_white_board = chess.Board(candidate.post_fen)
    legal_black_moves = tuple(post_white_board.legal_moves)

    accumulated_gaps: list[core.GapReport] = []
    if candidate.continuation_mismatch is not None:
        accumulated_gaps.append(candidate.continuation_mismatch)

    if not legal_black_moves:
        terminal_state: Optional[core.MethodState] = None
        if candidate.continuation.kind == core.ContinuationKind.FINISHED_MATE:
            terminal_state = core.resolve_continuation_after_black_move(
                continuation=candidate.continuation,
                board_after_black=post_white_board,
                selecting_rule_id=candidate.rule_id,
            )
        return CandidateAdvancement(
            candidate=candidate,
            terminal_state=terminal_state,
            replies=(),
            gaps=tuple(accumulated_gaps),
        )

    transitions: list[BlackReplyTransition] = []
    for black_move in legal_black_moves:
        transition = advance_after_black_reply(
            candidate=candidate,
            black_move=black_move,
            post_white_board=post_white_board,
            select_next=select_next,
        )
        transitions.append(transition)
        if transition.next_selection is not None:
            accumulated_gaps.extend(transition.next_selection.gaps)

    return CandidateAdvancement(
        candidate=candidate,
        terminal_state=None,
        replies=tuple(transitions),
        gaps=tuple(accumulated_gaps),
    )


def advance_selection_after_black_replies(
    selection: core.SelectionResult,
    state: Optional[core.MethodState] = None,
    select_next: bool = True,
) -> TurnAdvancement:
    """Advance all `CandidateMove` records in `selection` across every legal Black reply."""
    resolved_state = state if state is not None else core.MethodState.initial()
    accumulated_gaps: list[core.GapReport] = list(selection.gaps)
    candidate_advancements: list[CandidateAdvancement] = []

    for candidate in selection.candidates:
        if (
            candidate.continuation_mismatch is not None
            and candidate.continuation_mismatch not in accumulated_gaps
        ):
            accumulated_gaps.append(candidate.continuation_mismatch)

        adv = advance_candidate_after_black_replies(
            candidate=candidate,
            select_next=select_next,
        )
        candidate_advancements.append(adv)
        for reply in adv.replies:
            if reply.next_selection is not None:
                accumulated_gaps.extend(reply.next_selection.gaps)

    return TurnAdvancement(
        state=resolved_state,
        selection=selection,
        candidate_advancements=tuple(candidate_advancements),
        gaps=tuple(accumulated_gaps),
    )


def select_and_advance(
    board: chess.Board,
    state: Optional[core.MethodState] = None,
    select_next: bool = True,
) -> TurnAdvancement:
    """Run the complete selector on `(board, state)` and advance after every legal Black reply."""
    resolved_state = state if state is not None else core.MethodState.initial()
    selection = select_move(board, resolved_state)
    return advance_selection_after_black_replies(
        selection=selection,
        state=resolved_state,
        select_next=select_next,
    )
