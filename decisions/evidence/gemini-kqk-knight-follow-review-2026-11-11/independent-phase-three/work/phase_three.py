"""Phase 3 (`reach the final cage`) rule evaluators and selector.

Implements Rules 3.1 through 3.6 of `/review/instructions.md` literally using
`/review/core.py`, preserving ties, `*` uniqueness violations, and genuine
instruction/continuation gaps without adding filters or repair logic.
"""

from __future__ import annotations

import chess

import core


# ---------------------------------------------------------------------------
# Rule quotations (`### Phase three: reach the final cage`)
# ---------------------------------------------------------------------------

RULE_3_1_QUOTE = (
    "3.1 Corner finish. * If Black is in a corner, move the queen to a cage "
    "lock square of that corner - Then after any Black move, continue with 4.1."
)

RULE_3_2_QUOTE = (
    "3.2 Invert from edge rank. * If the queen stands on an edge rank and "
    "Black's king is at knight distance, move the queen along its file to knight "
    "distance from Black's king - Then after any Black move, continue with 3.1."
)

RULE_3_3_QUOTE = (
    "3.3 Invert from edge file. * If the queen stands on an edge file and "
    "Black's king is at knight distance, move the queen along its rank to knight "
    "distance from Black's king - Then after any Black move, continue with 3.1."
)

RULE_3_4_QUOTE = (
    "3.4 Restore knight distance. If the queen is not at knight distance and "
    "you can move it to a square at knight distance, keeping a valid quarter cage "
    "with the same corner, play it - Then if after White's move there is a final "
    "cage, after any Black move, continue with 4.1. Otherwise, after any Black "
    "move, continue with 3.1."
)

RULE_3_5_QUOTE = (
    "3.5 Follow. * If the queen is at knight distance and you can move it to "
    "another square at knight distance, keeping a valid quarter cage with the same "
    "corner, play it - Then if after White's move there is a final cage, after any "
    "Black move, continue with 4.1. Otherwise, after any Black move, continue with "
    "3.1."
)

RULE_3_6_QUOTE = (
    "3.6 Waiting move. Move our king to any square outside the valid quarter cage - Then "
    "after any Black move, continue with 3.1."
)

RULE_QUOTES: dict[str, str] = {
    "3.1": RULE_3_1_QUOTE,
    "3.2": RULE_3_2_QUOTE,
    "3.3": RULE_3_3_QUOTE,
    "3.4": RULE_3_4_QUOTE,
    "3.5": RULE_3_5_QUOTE,
    "3.6": RULE_3_6_QUOTE,
}


# ---------------------------------------------------------------------------
# Phase 3 entry condition and Rules 3.1 - 3.6
# ---------------------------------------------------------------------------


def phase3_entry_condition(board: chess.Board) -> bool:
    """**Enter if:** there is no final cage."""
    return not core.has_final_cage(board)


def _rule_3_1_precondition(board: chess.Board) -> bool:
    """True when Black's king stands in a board corner."""
    pieces = core.get_kqk_squares(board)
    return core.is_corner(pieces.black_king)


def rule_3_1_candidates(board: chess.Board) -> tuple[core.CandidateMove, ...]:
    """Evaluate Rule 3.1 (`Corner finish`) and return all allowed candidates."""
    pieces = core.get_kqk_squares(board)
    q_sq = pieces.white_queen
    bk_sq = pieces.black_king

    if not core.is_corner(bk_sq):
        return ()

    lock_squares = core.CAGE_LOCK_SQUARES_BY_CORNER[bk_sq]
    continuation = core.Continuation(
        kind=core.ContinuationKind.CONTINUE_RULE,
        target_rule="4.1",
        requires_black_move=True,
        authorizes_mate_termination=False,
        description="after any Black move, continue with 4.1",
    )

    candidates: list[core.CandidateMove] = []
    for move in board.legal_moves:
        if move.from_square != q_sq:
            continue
        if move.to_square not in lock_squares:
            continue

        candidates.append(
            core._build_candidate(
                board=board,
                move=move,
                phase=3,
                rule_id="3.1",
                continuation=continuation,
                rule_quotation=RULE_3_1_QUOTE,
            )
        )

    return tuple(candidates)


def _rule_3_2_precondition(board: chess.Board) -> bool:
    """True when White's queen stands on an edge rank at knight distance from Black's king."""
    pieces = core.get_kqk_squares(board)
    return core.is_on_edge_rank(pieces.white_queen) and core.is_knight_distance(
        pieces.white_queen, pieces.black_king
    )


def rule_3_2_candidates(board: chess.Board) -> tuple[core.CandidateMove, ...]:
    """Evaluate Rule 3.2 (`Invert from edge rank`) and return all allowed candidates."""
    pieces = core.get_kqk_squares(board)
    q_sq = pieces.white_queen
    bk_sq = pieces.black_king

    if not (core.is_on_edge_rank(q_sq) and core.is_knight_distance(q_sq, bk_sq)):
        return ()

    q_file = chess.square_file(q_sq)
    continuation = core.Continuation(
        kind=core.ContinuationKind.CONTINUE_RULE,
        target_rule="3.1",
        requires_black_move=True,
        authorizes_mate_termination=False,
        description="after any Black move, continue with 3.1",
    )

    candidates: list[core.CandidateMove] = []
    for move in board.legal_moves:
        if move.from_square != q_sq:
            continue
        if chess.square_file(move.to_square) != q_file:
            continue
        if not core.is_knight_distance(move.to_square, bk_sq):
            continue

        candidates.append(
            core._build_candidate(
                board=board,
                move=move,
                phase=3,
                rule_id="3.2",
                continuation=continuation,
                rule_quotation=RULE_3_2_QUOTE,
            )
        )

    return tuple(candidates)


def _rule_3_3_precondition(board: chess.Board) -> bool:
    """True when White's queen stands on an edge file at knight distance from Black's king."""
    pieces = core.get_kqk_squares(board)
    return core.is_on_edge_file(pieces.white_queen) and core.is_knight_distance(
        pieces.white_queen, pieces.black_king
    )


def rule_3_3_candidates(board: chess.Board) -> tuple[core.CandidateMove, ...]:
    """Evaluate Rule 3.3 (`Invert from edge file`) and return all allowed candidates."""
    pieces = core.get_kqk_squares(board)
    q_sq = pieces.white_queen
    bk_sq = pieces.black_king

    if not (core.is_on_edge_file(q_sq) and core.is_knight_distance(q_sq, bk_sq)):
        return ()

    q_rank = chess.square_rank(q_sq)
    continuation = core.Continuation(
        kind=core.ContinuationKind.CONTINUE_RULE,
        target_rule="3.1",
        requires_black_move=True,
        authorizes_mate_termination=False,
        description="after any Black move, continue with 3.1",
    )

    candidates: list[core.CandidateMove] = []
    for move in board.legal_moves:
        if move.from_square != q_sq:
            continue
        if chess.square_rank(move.to_square) != q_rank:
            continue
        if not core.is_knight_distance(move.to_square, bk_sq):
            continue

        candidates.append(
            core._build_candidate(
                board=board,
                move=move,
                phase=3,
                rule_id="3.3",
                continuation=continuation,
                rule_quotation=RULE_3_3_QUOTE,
            )
        )

    return tuple(candidates)


def _knight_distance_cage_preserving_candidates(
    board: chess.Board,
    require_currently_at_knight_distance: bool,
    rule_id: str,
    rule_quotation: str,
) -> tuple[core.CandidateMove, ...]:
    """Shared evaluator for Rules 3.4 and 3.5."""
    pieces = core.get_kqk_squares(board)
    q_sq = pieces.white_queen
    bk_sq = pieces.black_king

    currently_knight = core.is_knight_distance(q_sq, bk_sq)
    if currently_knight != require_currently_at_knight_distance:
        return ()

    current_cage = core.get_valid_quarter_cage(board)
    if current_cage is None:
        return ()

    corner = current_cage.corner
    candidates: list[core.CandidateMove] = []

    for move in board.legal_moves:
        if move.from_square != q_sq:
            continue
        if not core.is_knight_distance(move.to_square, bk_sq):
            continue

        post_board = board.copy()
        post_board.push(move)
        new_cage = core.get_quarter_cage_for_corner(post_board, corner)
        if new_cage is None or not new_cage.is_valid:
            continue

        if core.has_final_cage(post_board):
            continuation = core.Continuation(
                kind=core.ContinuationKind.CONTINUE_RULE,
                target_rule="4.1",
                requires_black_move=True,
                authorizes_mate_termination=False,
                description=(
                    "if after White's move there is a final cage, after any "
                    "Black move, continue with 4.1"
                ),
            )
        else:
            continuation = core.Continuation(
                kind=core.ContinuationKind.CONTINUE_RULE,
                target_rule="3.1",
                requires_black_move=True,
                authorizes_mate_termination=False,
                description="otherwise, after any Black move, continue with 3.1",
            )

        candidates.append(
            core._build_candidate(
                board=board,
                move=move,
                phase=3,
                rule_id=rule_id,
                continuation=continuation,
                rule_quotation=rule_quotation,
            )
        )

    return tuple(candidates)


def rule_3_4_candidates(board: chess.Board) -> tuple[core.CandidateMove, ...]:
    """Evaluate Rule 3.4 (`Restore knight distance`) and return all allowed candidates."""
    return _knight_distance_cage_preserving_candidates(
        board=board,
        require_currently_at_knight_distance=False,
        rule_id="3.4",
        rule_quotation=RULE_3_4_QUOTE,
    )


def rule_3_5_candidates(board: chess.Board) -> tuple[core.CandidateMove, ...]:
    """Evaluate Rule 3.5 (`Follow`) and return all allowed candidates."""
    return _knight_distance_cage_preserving_candidates(
        board=board,
        require_currently_at_knight_distance=True,
        rule_id="3.5",
        rule_quotation=RULE_3_5_QUOTE,
    )


def rule_3_6_candidates(board: chess.Board) -> tuple[core.CandidateMove, ...]:
    """Evaluate Rule 3.6 (`Waiting move`) and return all allowed candidates."""
    current_cage = core.get_valid_quarter_cage(board)
    if current_cage is None:
        return ()

    pieces = core.get_kqk_squares(board)
    wk_sq = pieces.white_king
    continuation = core.Continuation(
        kind=core.ContinuationKind.CONTINUE_RULE,
        target_rule="3.1",
        requires_black_move=True,
        authorizes_mate_termination=False,
        description="after any Black move, continue with 3.1",
    )

    candidates: list[core.CandidateMove] = []
    for move in board.legal_moves:
        if move.from_square != wk_sq:
            continue
        if move.to_square in current_cage.squares:
            continue

        candidates.append(
            core._build_candidate(
                board=board,
                move=move,
                phase=3,
                rule_id="3.6",
                continuation=continuation,
                rule_quotation=RULE_3_6_QUOTE,
            )
        )

    return tuple(candidates)


# ---------------------------------------------------------------------------
# Phase 3 selector
# ---------------------------------------------------------------------------

PHASE_3_RULES = (
    ("3.1", True, rule_3_1_candidates),
    ("3.2", True, rule_3_2_candidates),
    ("3.3", True, rule_3_3_candidates),
    ("3.4", False, rule_3_4_candidates),
    ("3.5", True, rule_3_5_candidates),
    ("3.6", False, rule_3_6_candidates),
)

_STAR_PRECONDITIONS = {
    "3.1": _rule_3_1_precondition,
    "3.2": _rule_3_2_precondition,
    "3.3": _rule_3_3_precondition,
}


def select_phase3(
    board: chess.Board,
    start_rule: str = "3.1",
    check_entry: bool = True,
) -> core.SelectionResult:
    """Run Phase 3 rule selection on `board` starting at `start_rule`.

    If `check_entry` is True and Phase 3's entry condition (`not has_final_cage`)
    does not hold, returns `entered_phase=False` and `skipped_to_phase=4`.
    When continuing directly at a named rule (`check_entry=False`), evaluates
    rules in order starting at `start_rule` without rechecking the phase entry
    condition, returning the first rule that supplies a candidate while
    preserving ties, `*` violations, and continuation/instruction gaps.
    """
    rule_ids = [r[0] for r in PHASE_3_RULES]
    if start_rule not in rule_ids:
        raise ValueError(f"Unknown Phase 3 rule: {start_rule!r}")

    if check_entry and not phase3_entry_condition(board):
        return core.SelectionResult(
            fen=board.fen(),
            entered_phase=False,
            phase=3,
            rule_id=None,
            is_star_rule=False,
            skipped_to_phase=4,
            entry_reason="Phase 3 skipped: the final cage is already present.",
        )

    start_idx = rule_ids.index(start_rule)
    accumulated_gaps: list[core.GapReport] = []

    for rule_id, is_star, fn in PHASE_3_RULES[start_idx:]:
        candidates = fn(board)
        if candidates:
            if is_star and len(candidates) != 1:
                accumulated_gaps.append(
                    core.GapReport(
                        kind=core.GapKind.STAR_UNIQUENESS_VIOLATION,
                        fen=board.fen(),
                        phase=3,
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
                phase=3,
                rule_id=rule_id,
                is_star_rule=is_star,
                candidates=candidates,
                gaps=tuple(accumulated_gaps),
                entry_reason=(
                    "Entered Phase 3 via entry condition."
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
                    phase=3,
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
            phase=3,
            rule_id=start_rule,
            message=(
                f"Phase 3 exhausted starting from rule {start_rule}: none of rules "
                f"{rule_ids[start_idx:]} supplied a candidate move."
            ),
        )
    )
    return core.SelectionResult(
        fen=board.fen(),
        entered_phase=True,
        phase=3,
        rule_id=None,
        is_star_rule=False,
        candidates=(),
        gaps=tuple(accumulated_gaps),
        entry_reason=(
            "Entered Phase 3 via entry condition, but no rule matched."
            if check_entry
            else f"Continued at rule {start_rule}, but no rule matched."
        ),
    )


phase_three_entry_condition = phase3_entry_condition
select_phase_three = select_phase3
