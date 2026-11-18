#!/usr/bin/env python3
"""Literal implementation of the KRK quarter-board method from instructions.md.

Design constraints (per prompt.md):
- Implements the written definitions and rules literally.
- Returns ALL permitted candidates (including tied choices) at every step.
- Preserves required method memory (phase/rule continuation, Phase 4 fixed
  lock squares and branch, and active manoeuvre step).
- Treats `(*)` single-move annotations as claims to test, never as permission
  to pick one move.
- Never silently repairs gaps, falls through on missing instructions, or adds
  unstated safety filters/chess-engine logic. Genuine gaps return labelled
  instruction-gap results.
- Checks actual outcomes against stated continuations and exit states,
  reporting DEEP RED instruction/continuation mismatches separately from chess
  outcomes.
"""

from __future__ import annotations

import argparse
from dataclasses import dataclass, field
import json
from typing import Callable, Iterable

import chess

CORNERS: tuple[chess.Square, ...] = (chess.A1, chess.H1, chess.A8, chess.H8)


def king_distance(sq1: chess.Square, sq2: chess.Square) -> int:
    """King distance (Chebyshev distance): max(|df|, |dr|)."""
    return max(
        abs(chess.square_file(sq1) - chess.square_file(sq2)),
        abs(chess.square_rank(sq1) - chess.square_rank(sq2)),
    )


def is_opposition(wk: chess.Square, bk: chess.Square) -> bool:
    """Opposition: kings share a rank or file with one square between them."""
    wf, wr = chess.square_file(wk), chess.square_rank(wk)
    bf, br = chess.square_file(bk), chess.square_rank(bk)
    return (wf == bf and abs(wr - br) == 2) or (wr == br and abs(wf - bf) == 2)


def is_guarded_by_king(sq: chess.Square, wk: chess.Square) -> bool:
    """Square guarded by our king: a square next to our king, including diagonally."""
    return king_distance(sq, wk) == 1


def get_krk_pieces(board: chess.Board) -> tuple[chess.Square, chess.Square | None, chess.Square]:
    """Return (wk, wr_or_none, bk). Raises ValueError if kings are missing."""
    wk = board.king(chess.WHITE)
    bk = board.king(chess.BLACK)
    if wk is None or bk is None:
        raise ValueError(f"Missing king in board: {board.fen()}")
    rooks = list(board.pieces(chess.ROOK, chess.WHITE))
    if len(rooks) > 1:
        raise ValueError(f"Multiple White rooks in board: {board.fen()}")
    wr = rooks[0] if rooks else None
    return wk, wr, bk


def is_connected(board: chess.Board) -> bool:
    """Connected: our rook is on a square guarded by our king."""
    wk, wr, _ = get_krk_pieces(board)
    return wr is not None and is_guarded_by_king(wr, wk)


@dataclass(frozen=True)
class QuarterCage:
    rook: chess.Square
    corner: chess.Square
    f_min: int
    f_max: int
    r_min: int
    r_max: int

    @property
    def width_files(self) -> int:
        return self.f_max - self.f_min + 1

    @property
    def height_ranks(self) -> int:
        return self.r_max - self.r_min + 1

    @property
    def size(self) -> int:
        return self.width_files * self.height_ranks

    @property
    def is_invalid(self) -> bool:
        """Invalid quarter cage: two times two squares."""
        return self.width_files == 2 and self.height_ranks == 2

    @property
    def is_valid(self) -> bool:
        """Valid quarter cage: does not consist of two times two squares."""
        return not self.is_invalid

    @property
    def is_one_rank(self) -> bool:
        """One-rank quarter cage: valid quarter cage on exactly two ranks."""
        return self.is_valid and self.height_ranks == 2

    @property
    def is_one_file(self) -> bool:
        """One-file quarter cage: valid quarter cage on exactly two files."""
        return self.is_valid and self.width_files == 2

    @property
    def is_one_line(self) -> bool:
        """One-line quarter cage: one-rank or one-file quarter cage."""
        return self.is_one_rank or self.is_one_file

    def contains(self, sq: chess.Square) -> bool:
        f, r = chess.square_file(sq), chess.square_rank(sq)
        return self.f_min <= f <= self.f_max and self.r_min <= r <= self.r_max

    def king_shrink_targets(self) -> tuple[chess.Square, chess.Square]:
        """Two squares next to rook towards corner: one on rook's file, one on rook's rank."""
        if not self.is_valid:
            raise ValueError("King shrink targets exist only for a valid quarter cage.")
        rf, rr = chess.square_file(self.rook), chess.square_rank(self.rook)
        cf, cr = chess.square_file(self.corner), chess.square_rank(self.corner)
        df = 1 if cf > rf else -1
        dr = 1 if cr > rr else -1
        on_file = chess.square(rf, rr + dr)
        on_rank = chess.square(rf + df, rr)
        return (on_file, on_rank)

    def lock_squares(self) -> tuple[chess.Square, chess.Square]:
        """Return (rook_cage_lock_square, king_cage_lock_square) for a one-line cage."""
        if not self.is_one_line:
            raise ValueError("Lock squares are defined only for a one-line quarter cage.")
        cf, cr = chess.square_file(self.corner), chess.square_rank(self.corner)
        knight_sqs: list[chess.Square] = []
        for df, dr in ((1, 2), (2, 1), (-1, 2), (-2, 1), (1, -2), (2, -1), (-1, -2), (-2, -1)):
            nf, nr = cf + df, cr + dr
            if 0 <= nf <= 7 and 0 <= nr <= 7:
                knight_sqs.append(chess.square(nf, nr))
        inside = [sq for sq in knight_sqs if self.contains(sq)]
        outside = [sq for sq in knight_sqs if not self.contains(sq)]
        if len(inside) != 1 or len(outside) != 1:
            raise ValueError(
                f"Expected unique lock squares for one-line cage {self}, got inside={inside}, outside={outside}"
            )
        return (inside[0], outside[0])


def find_quarter_cages(board: chess.Board) -> list[QuarterCage]:
    """Return all quarter cages on the board (0 or 1 in standard geometry)."""
    wk, wr, bk = get_krk_pieces(board)
    if wr is None:
        return []
    rf, rr = chess.square_file(wr), chess.square_rank(wr)
    bf, br = chess.square_file(bk), chess.square_rank(bk)
    wf, wrk = chess.square_file(wk), chess.square_rank(wk)

    cages: list[QuarterCage] = []
    for corner in CORNERS:
        cf, cr = chess.square_file(corner), chess.square_rank(corner)
        f_min, f_max = min(rf, cf), max(rf, cf)
        r_min, r_max = min(rr, cr), max(rr, cr)
        bk_in_block = f_min <= bf <= f_max and r_min <= br <= r_max
        bk_off_rook_lines = bf != rf and br != rr
        wk_in_block = f_min <= wf <= f_max and r_min <= wrk <= r_max
        if bk_in_block and bk_off_rook_lines and not wk_in_block:
            cages.append(QuarterCage(wr, corner, f_min, f_max, r_min, r_max))
    return cages


def get_quarter_cage(board: chess.Board) -> QuarterCage | None:
    cages = find_quarter_cages(board)
    if len(cages) > 1:
        raise RuntimeError(f"Multiple quarter cages detected on {board.fen()}: {cages}")
    return cages[0] if cages else None


def is_target_cage(board: chess.Board) -> bool:
    """Target cage: one-line quarter cage with R on rook lock sq and WK on king lock sq."""
    cage = get_quarter_cage(board)
    if cage is None or not cage.is_one_line:
        return False
    wk, wr, _ = get_krk_pieces(board)
    rook_lock, king_lock = cage.lock_squares()
    return wr == rook_lock and wk == king_lock


@dataclass(frozen=True)
class MethodState:
    """Remembered state required by instructions.md across moves."""
    mode: str  # "proceed_phase" | "continue_rule" | "manoeuvre" | "terminal_mate"
    phase: int | None = None
    rule: str | None = None
    manoeuvre: str | None = None
    manoeuvre_step: int | None = None
    phase4_branch: str | None = None  # "R" | "F"
    rook_lock_sq: chess.Square | None = None
    king_lock_sq: chess.Square | None = None
    # Tracks exit-state verification when leaving a phase
    left_phase: int | None = None

    def summary(self) -> str:
        parts: list[str] = [f"mode={self.mode}"]
        if self.phase is not None:
            parts.append(f"phase={self.phase}")
        if self.rule is not None:
            parts.append(f"rule={self.rule}")
        if self.manoeuvre is not None:
            parts.append(f"manoeuvre={self.manoeuvre}#{self.manoeuvre_step}")
        if self.phase4_branch is not None:
            rl = chess.square_name(self.rook_lock_sq) if self.rook_lock_sq is not None else "None"
            kl = chess.square_name(self.king_lock_sq) if self.king_lock_sq is not None else "None"
            parts.append(f"p4={self.phase4_branch}(R_lock={rl},K_lock={kl})")
        return ", ".join(parts)


def initial_state() -> MethodState:
    return MethodState(mode="proceed_phase", phase=1)


@dataclass(frozen=True)
class Continuation:
    """What the selecting rule says must happen after White's move."""
    kind: str  # "expect_mate" | "after_black_proceed_phase" | "after_black_continue_rule" | "after_black_manoeuvre" | "after_black_2_3_conditional"
    description: str
    target_phase: int | None = None
    target_rule: str | None = None
    manoeuvre: str | None = None
    manoeuvre_step: int | None = None
    keep_phase4_memory: bool = False
    leaving_phase: int | None = None


@dataclass(frozen=True)
class CandidateMove:
    move: chess.Move
    continuation: Continuation
    white_move_mismatches: tuple[str, ...] = ()


@dataclass(frozen=True)
class StepResult:
    fen: str
    input_state: MethodState
    active_state: MethodState  # after phase-entry checks / Phase 4 lock determination
    selecting_rule: str
    single_move_claimed: bool
    candidates: tuple[CandidateMove, ...] = ()
    instruction_gap: str | None = None
    star_violation: bool = False
    diagnostics: tuple[str, ...] = ()

    @property
    def has_mismatches(self) -> bool:
        return (
            self.instruction_gap is not None
            or self.star_violation
            or any(c.white_move_mismatches for c in self.candidates)
        )


def _check_post_white_continuation(
    board_before: chess.Board,
    move: chess.Move,
    cont: Continuation,
    rule_id: str,
) -> tuple[str, ...]:
    """Check DEEP RED instruction/continuation mismatches immediately after White's move."""
    b2 = board_before.copy(stack=False)
    b2.push(move)
    mismatches: list[str] = []
    if cont.kind == "expect_mate":
        if not b2.is_checkmate():
            mismatches.append(
                f"DEEP_RED({rule_id}): rule asserts mate ('{cont.description}'), "
                f"but after {move.uci()} position {b2.fen()} is NOT checkmate "
                f"(stalemate={b2.is_stalemate()}, legal_black_moves={b2.legal_moves.count()})."
            )
    else:
        # Continuation explicitly requires a Black reply ("after any Black move" / "after Black's reply")
        if b2.is_checkmate():
            mismatches.append(
                f"DEEP_RED({rule_id}): rule continuation requires Black's reply ('{cont.description}'), "
                f"but White move {move.uci()} delivers CHECKMATE ({b2.fen()}); continuation cannot occur."
            )
        elif b2.is_stalemate():
            mismatches.append(
                f"DEEP_RED({rule_id}): rule continuation requires Black's reply ('{cont.description}'), "
                f"but White move {move.uci()} delivers STALEMATE ({b2.fen()}); continuation cannot occur."
            )
        elif b2.legal_moves.count() == 0:
            mismatches.append(
                f"DEEP_RED({rule_id}): rule continuation requires Black's reply ('{cont.description}'), "
                f"but Black has no legal moves after {move.uci()} ({b2.fen()})."
            )
    return tuple(mismatches)


def check_exit_state(phase: int, board_after_black: chess.Board) -> str | None:
    """Verify stated Exit state of `phase` after Black's reply (non-mate exit)."""
    _, wr, _ = get_krk_pieces(board_after_black)
    if wr is None:
        return f"EXIT_STATE_MISMATCH(Phase {phase}): White's rook was captured ({board_after_black.fen()})."
    if phase == 1:
        if not is_connected(board_after_black):
            return f"EXIT_STATE_MISMATCH(Phase 1): expected king and rook connected ({board_after_black.fen()})."
    elif phase == 2:
        cage = get_quarter_cage(board_after_black)
        if cage is None or not cage.is_valid:
            return f"EXIT_STATE_MISMATCH(Phase 2): expected a valid quarter cage ({board_after_black.fen()})."
    elif phase == 3:
        cage = get_quarter_cage(board_after_black)
        if cage is None or not cage.is_one_line:
            return f"EXIT_STATE_MISMATCH(Phase 3): expected a one-line quarter cage ({board_after_black.fen()})."
    elif phase == 4:
        if not is_target_cage(board_after_black):
            return f"EXIT_STATE_MISMATCH(Phase 4): expected the target cage ({board_after_black.fen()})."
    return None


def advance_after_black_reply(
    board_after_black: chess.Board,
    active_state: MethodState,
    cont: Continuation,
) -> tuple[MethodState, tuple[str, ...]]:
    """Compute next MethodState after Black's reply and report any exit/invariant mismatches."""
    mismatches: list[str] = []
    if board_after_black.turn != chess.WHITE:
        raise ValueError("Expected White to move after Black's reply.")

    _, wr, _ = get_krk_pieces(board_after_black)
    if wr is None:
        mismatches.append(
            f"DEEP_RED: White's rook was captured by Black ({board_after_black.fen()}); "
            f"KRK continuation '{cont.description}' cannot proceed."
        )

    leaving_phase = cont.leaving_phase
    if cont.kind == "after_black_2_3_conditional":
        cage = get_quarter_cage(board_after_black)
        if cage is not None and cage.is_valid:
            leaving_phase = 2
            next_state = MethodState(mode="proceed_phase", phase=3, left_phase=2)
        else:
            next_state = MethodState(mode="continue_rule", phase=2, rule="2.1")
    elif cont.kind == "after_black_proceed_phase":
        next_state = MethodState(
            mode="proceed_phase",
            phase=cont.target_phase,
            left_phase=leaving_phase,
        )
    elif cont.kind == "after_black_continue_rule":
        p4_branch = active_state.phase4_branch if cont.keep_phase4_memory else None
        r_lock = active_state.rook_lock_sq if cont.keep_phase4_memory else None
        k_lock = active_state.king_lock_sq if cont.keep_phase4_memory else None
        target_phase = int(cont.target_rule.split(".")[0]) if cont.target_rule else None
        next_state = MethodState(
            mode="continue_rule",
            phase=target_phase,
            rule=cont.target_rule,
            phase4_branch=p4_branch,
            rook_lock_sq=r_lock,
            king_lock_sq=k_lock,
            left_phase=leaving_phase,
        )
    elif cont.kind == "after_black_manoeuvre":
        next_state = MethodState(
            mode="manoeuvre",
            phase=active_state.phase,
            manoeuvre=cont.manoeuvre,
            manoeuvre_step=cont.manoeuvre_step,
        )
    elif cont.kind == "expect_mate":
        next_state = MethodState(mode="terminal_mate", phase=active_state.phase)
    else:
        raise ValueError(f"Unknown continuation kind: {cont.kind}")

    if leaving_phase is not None and wr is not None:
        exit_err = check_exit_state(leaving_phase, board_after_black)
        if exit_err is not None:
            mismatches.append(exit_err)

    return next_state, tuple(mismatches)


def _legal_rook_moves(board: chess.Board, wr: chess.Square) -> list[chess.Move]:
    return [m for m in board.legal_moves if m.from_square == wr]


def _legal_king_moves(board: chess.Board, wk: chess.Square) -> list[chess.Move]:
    return [m for m in board.legal_moves if m.from_square == wk]


def _make_result(
    board: chess.Board,
    input_state: MethodState,
    active_state: MethodState,
    rule_id: str,
    single_move_claimed: bool,
    moves_and_conts: Iterable[tuple[chess.Move, Continuation]],
    diagnostics: list[str] | None = None,
) -> StepResult:
    cands: list[CandidateMove] = []
    for move, cont in moves_and_conts:
        mm = _check_post_white_continuation(board, move, cont, rule_id)
        cands.append(CandidateMove(move=move, continuation=cont, white_move_mismatches=mm))
    star_violation = single_move_claimed and len(cands) != 1
    diags = list(diagnostics or [])
    if star_violation:
        diags.append(
            f"STAR_VIOLATION({rule_id}): marked (*), expected 1 move, found {len(cands)}: "
            f"{[c.move.uci() for c in cands]}"
        )
    return StepResult(
        fen=board.fen(),
        input_state=input_state,
        active_state=active_state,
        selecting_rule=rule_id,
        single_move_claimed=single_move_claimed,
        candidates=tuple(cands),
        instruction_gap=None,
        star_violation=star_violation,
        diagnostics=tuple(diags),
    )


def _make_gap(
    board: chess.Board,
    input_state: MethodState,
    active_state: MethodState,
    rule_id: str,
    single_move_claimed: bool,
    reason: str,
    diagnostics: list[str] | None = None,
) -> StepResult:
    return StepResult(
        fen=board.fen(),
        input_state=input_state,
        active_state=active_state,
        selecting_rule=rule_id,
        single_move_claimed=single_move_claimed,
        candidates=(),
        instruction_gap=f"INSTRUCTION_GAP({rule_id}): {reason}",
        star_violation=single_move_claimed,
        diagnostics=tuple(diagnostics or []),
    )


# ---------------------------------------------------------------------------
# Corner Mating Task
# ---------------------------------------------------------------------------

def _eval_corner_mating_start(
    board: chess.Board,
    input_state: MethodState,
    active_state: MethodState,
    caller_rule: str,
) -> StepResult:
    wk, wr, bk = get_krk_pieces(board)
    assert wr is not None
    wf, wrk = chess.square_file(wk), chess.square_rank(wk)
    bf, br = chess.square_file(bk), chess.square_rank(bk)
    rf, rr = chess.square_file(wr), chess.square_rank(wr)

    if wf == bf:
        # Branch A: kings sharing a file
        if bf not in (0, 7):
            return _make_gap(board, input_state, active_state, f"{caller_rule}->Corner.A", True,
                             "Black king is not on an edge file.")
        if abs(rf - bf) <= 1:
            rule_id = f"{caller_rule}->Corner.A.1"
            target_file = 2 if bf == 0 else 5
            target_sq = chess.square(target_file, rr)
            move = chess.Move(wr, target_sq)
            if move not in board.legal_moves:
                return _make_gap(board, input_state, active_state, rule_id, True,
                                 f"Required rook move {move.uci()} to file {target_file} is illegal.")
            cont = Continuation(
                kind="after_black_manoeuvre",
                description="After Black's reply, Corner.A step 2",
                manoeuvre="Corner.A",
                manoeuvre_step=2,
            )
            return _make_result(board, input_state, active_state, rule_id, True, [(move, cont)])
        else:
            rule_id = f"{caller_rule}->Corner.A.mate"
            target_sq = chess.square(rf, br)
            move = chess.Move(wr, target_sq)
            if move not in board.legal_moves:
                return _make_gap(board, input_state, active_state, rule_id, True,
                                 f"Required mating rook move {move.uci()} onto BK rank is illegal.")
            cont = Continuation(kind="expect_mate", description="This is mate.")
            return _make_result(board, input_state, active_state, rule_id, True, [(move, cont)])
    elif wrk == br:
        # Branch B: kings sharing a rank
        if br not in (0, 7):
            return _make_gap(board, input_state, active_state, f"{caller_rule}->Corner.B", True,
                             "Black king is not on an edge rank.")
        if abs(rr - br) <= 1:
            rule_id = f"{caller_rule}->Corner.B.1"
            target_rank = 2 if br == 0 else 5
            target_sq = chess.square(rf, target_rank)
            move = chess.Move(wr, target_sq)
            if move not in board.legal_moves:
                return _make_gap(board, input_state, active_state, rule_id, True,
                                 f"Required rook move {move.uci()} to rank {target_rank} is illegal.")
            cont = Continuation(
                kind="after_black_manoeuvre",
                description="After Black's reply, Corner.B step 2",
                manoeuvre="Corner.B",
                manoeuvre_step=2,
            )
            return _make_result(board, input_state, active_state, rule_id, True, [(move, cont)])
        else:
            rule_id = f"{caller_rule}->Corner.B.mate"
            target_sq = chess.square(bf, rr)
            move = chess.Move(wr, target_sq)
            if move not in board.legal_moves:
                return _make_gap(board, input_state, active_state, rule_id, True,
                                 f"Required mating rook move {move.uci()} onto BK file is illegal.")
            cont = Continuation(kind="expect_mate", description="This is mate.")
            return _make_result(board, input_state, active_state, rule_id, True, [(move, cont)])
    else:
        return _make_gap(board, input_state, active_state, f"{caller_rule}->Corner", True,
                         "Kings share neither a file nor a rank.")


def _eval_manoeuvre(board: chess.Board, state: MethodState) -> StepResult:
    wk, wr, bk = get_krk_pieces(board)
    if wr is None:
        return _make_gap(board, state, state, f"{state.manoeuvre}.{state.manoeuvre_step}", True,
                         "White rook is missing.")
    rf, rr = chess.square_file(wr), chess.square_rank(wr)
    wf, wrk = chess.square_file(wk), chess.square_rank(wk)
    bf, br = chess.square_file(bk), chess.square_rank(bk)

    m = state.manoeuvre
    step = state.manoeuvre_step

    if m == "3.2" and step == 2:
        rule_id = "3.2.2"
        if wrk == rr:
            if br == rr:
                return _make_gap(board, state, state, rule_id, True,
                                 "BK is already on rook's rank; 'towards Black's king's rank' is undefined.")
            dr = 1 if br > rr else -1
            nr = rr + dr
            if not (0 <= nr <= 7):
                return _make_gap(board, state, state, rule_id, True, "Target rank is off the board.")
            target = chess.square(rf, nr)
        else:
            if bf == rf:
                return _make_gap(board, state, state, rule_id, True,
                                 "BK is already on rook's file; 'towards Black's king's file' is undefined.")
            df = 1 if bf > rf else -1
            nf = rf + df
            if not (0 <= nf <= 7):
                return _make_gap(board, state, state, rule_id, True, "Target file is off the board.")
            target = chess.square(nf, rr)
        move = chess.Move(wr, target)
        if move not in board.legal_moves:
            return _make_gap(board, state, state, rule_id, True,
                             f"Required rook shrink move {move.uci()} is illegal.")
        b2 = board.copy(stack=False)
        b2.push(move)
        c2 = get_quarter_cage(b2)
        if c2 is not None and c2.is_one_line:
            cont = Continuation(
                kind="after_black_proceed_phase",
                description="After Black's reply, proceed to phase four",
                target_phase=4,
                leaving_phase=3,
            )
        else:
            cont = Continuation(
                kind="after_black_continue_rule",
                description="After Black's reply, continue with 3.1",
                target_rule="3.1",
            )
        return _make_result(board, state, state, rule_id, True, [(move, cont)])

    if m == "5.R2" and step == 2:
        rule_id = "5.R2.2"
        if rr == br:
            return _make_gap(board, state, state, rule_id, True,
                             "Rook is already on Black's king's rank.")
        move = chess.Move(wr, chess.square(rf, br))
        if move not in board.legal_moves:
            return _make_gap(board, state, state, rule_id, True,
                             f"Required mating move {move.uci()} is illegal.")
        return _make_result(
            board, state, state, rule_id, True,
            [(move, Continuation(kind="expect_mate", description="That is mate."))],
        )

    if m == "5.F2" and step == 2:
        rule_id = "5.F2.2"
        if rf == bf:
            return _make_gap(board, state, state, rule_id, True,
                             "Rook is already on Black's king's file.")
        move = chess.Move(wr, chess.square(bf, rr))
        if move not in board.legal_moves:
            return _make_gap(board, state, state, rule_id, True,
                             f"Required mating move {move.uci()} is illegal.")
        return _make_result(
            board, state, state, rule_id, True,
            [(move, Continuation(kind="expect_mate", description="That is mate."))],
        )

    if m == "Corner.A" and step == 2:
        rule_id = "Corner.A.2"
        if rr == br:
            return _make_gap(board, state, state, rule_id, True,
                             "Rook is on Black's king's rank; 'farther from Black's king's rank' is undefined.")
        dr = 1 if rr > br else -1
        nr = rr + dr
        if not (0 <= nr <= 7):
            nr = rr - dr
        move = chess.Move(wr, chess.square(rf, nr))
        if move not in board.legal_moves:
            return _make_gap(board, state, state, rule_id, True,
                             f"Required waiting move {move.uci()} is illegal.")
        cont = Continuation(
            kind="after_black_manoeuvre",
            description="After Black's reply, Corner.A step 3",
            manoeuvre="Corner.A",
            manoeuvre_step=3,
        )
        return _make_result(board, state, state, rule_id, True, [(move, cont)])

    if m == "Corner.A" and step == 3:
        rule_id = "Corner.A.3"
        if rr == br:
            return _make_gap(board, state, state, rule_id, True,
                             "Rook is already on Black's king's rank.")
        move = chess.Move(wr, chess.square(rf, br))
        if move not in board.legal_moves:
            return _make_gap(board, state, state, rule_id, True,
                             f"Required mating move {move.uci()} is illegal.")
        return _make_result(
            board, state, state, rule_id, True,
            [(move, Continuation(kind="expect_mate", description="This is mate."))],
        )

    if m == "Corner.B" and step == 2:
        rule_id = "Corner.B.2"
        if rf == bf:
            return _make_gap(board, state, state, rule_id, True,
                             "Rook is on Black's king's file; 'farther from Black's king's file' is undefined.")
        df = 1 if rf > bf else -1
        nf = rf + df
        if not (0 <= nf <= 7):
            nf = rf - df
        move = chess.Move(wr, chess.square(nf, rr))
        if move not in board.legal_moves:
            return _make_gap(board, state, state, rule_id, True,
                             f"Required waiting move {move.uci()} is illegal.")
        cont = Continuation(
            kind="after_black_manoeuvre",
            description="After Black's reply, Corner.B step 3",
            manoeuvre="Corner.B",
            manoeuvre_step=3,
        )
        return _make_result(board, state, state, rule_id, True, [(move, cont)])

    if m == "Corner.B" and step == 3:
        rule_id = "Corner.B.3"
        if rf == bf:
            return _make_gap(board, state, state, rule_id, True,
                             "Rook is already on Black's king's file.")
        move = chess.Move(wr, chess.square(bf, rr))
        if move not in board.legal_moves:
            return _make_gap(board, state, state, rule_id, True,
                             f"Required mating move {move.uci()} is illegal.")
        return _make_result(
            board, state, state, rule_id, True,
            [(move, Continuation(kind="expect_mate", description="This is mate."))],
        )

    return _make_gap(board, state, state, f"{m}.{step}", True, f"Unknown manoeuvre state {m} step {step}.")


# ---------------------------------------------------------------------------
# Phase evaluators (checking rules in order from a starting rule)
# ---------------------------------------------------------------------------

def _eval_phase1(board: chess.Board, input_state: MethodState, active_state: MethodState, start_rule: str) -> StepResult:
    wk, wr, bk = get_krk_pieces(board)
    assert wr is not None
    wf, wrk = chess.square_file(wk), chess.square_rank(wk)
    order = ["1.1", "1.2", "1.3", "1.4"]
    idx = order.index(start_rule)

    for rule_id in order[idx:]:
        if rule_id == "1.1":
            if bk in CORNERS and is_opposition(wk, bk):
                return _eval_corner_mating_start(board, input_state, active_state, "1.1")
        elif rule_id == "1.2":
            moves = []
            for m in _legal_rook_moves(board, wr):
                if is_guarded_by_king(m.to_square, wk):
                    b2 = board.copy(stack=False)
                    b2.push(m)
                    c2 = get_quarter_cage(b2)
                    if c2 is not None and c2.is_valid:
                        moves.append(m)
            if moves:
                cont = Continuation(
                    kind="after_black_proceed_phase",
                    description="Then after any Black move, proceed to phase three",
                    target_phase=3,
                    leaving_phase=1,
                )
                return _make_result(board, input_state, active_state, "1.2", False, [(m, cont) for m in moves])
        elif rule_id == "1.3":
            moves = [m for m in _legal_rook_moves(board, wr) if is_guarded_by_king(m.to_square, wk)]
            if moves:
                cont = Continuation(
                    kind="after_black_proceed_phase",
                    description="Then after any Black move, proceed to phase two",
                    target_phase=2,
                    leaving_phase=1,
                )
                return _make_result(board, input_state, active_state, "1.3", False, [(m, cont) for m in moves])
        elif rule_id == "1.4":
            moves = []
            for m in _legal_rook_moves(board, wr):
                tf, tr = chess.square_file(m.to_square), chess.square_rank(m.to_square)
                on_target_line = abs(tf - wf) <= 1 or abs(tr - wrk) <= 1
                not_attacked_by_bk = king_distance(m.to_square, bk) > 1
                if on_target_line and not_attacked_by_bk:
                    moves.append(m)
            if not moves:
                return _make_gap(board, input_state, active_state, "1.4", False,
                                 "No legal rook move to WK's/adjacent file or rank unattacked by BK.")
            cont = Continuation(
                kind="after_black_continue_rule",
                description="Then after any Black move, continue with 1.1",
                target_rule="1.1",
            )
            return _make_result(board, input_state, active_state, "1.4", False, [(m, cont) for m in moves])

    return _make_gap(board, input_state, active_state, "Phase1", False, "No Phase 1 rule supplied a candidate.")


def _eval_phase2(board: chess.Board, input_state: MethodState, active_state: MethodState, start_rule: str) -> StepResult:
    wk, wr, bk = get_krk_pieces(board)
    assert wr is not None
    wf, wrk = chess.square_file(wk), chess.square_rank(wk)
    rf, rr = chess.square_file(wr), chess.square_rank(wr)
    order = ["2.1", "2.2", "2.3"]
    idx = order.index(start_rule)

    for rule_id in order[idx:]:
        if rule_id == "2.1":
            if bk in CORNERS and is_opposition(wk, bk):
                return _eval_corner_mating_start(board, input_state, active_state, "2.1")
        elif rule_id == "2.2":
            moves = []
            for m in _legal_rook_moves(board, wr):
                if is_guarded_by_king(m.to_square, wk):
                    b2 = board.copy(stack=False)
                    b2.push(m)
                    c2 = get_quarter_cage(b2)
                    if c2 is not None and c2.is_valid:
                        moves.append(m)
            if moves:
                cont = Continuation(
                    kind="after_black_proceed_phase",
                    description="Then after any Black move, proceed to phase three",
                    target_phase=3,
                    leaving_phase=2,
                )
                return _make_result(board, input_state, active_state, "2.2", False, [(m, cont) for m in moves])
        elif rule_id == "2.3":
            if rr == wrk:
                moves = [
                    m for m in _legal_rook_moves(board, wr)
                    if chess.square_file(m.to_square) == rf and abs(chess.square_rank(m.to_square) - rr) == 1
                ]
            elif rf == wf:
                moves = [
                    m for m in _legal_rook_moves(board, wr)
                    if chess.square_rank(m.to_square) == rr and abs(chess.square_file(m.to_square) - rf) == 1
                ]
            else:
                return _make_gap(
                    board, input_state, active_state, "2.3", False,
                    f"Rule 2.3 asserts 'Otherwise the rook is on our king's file', "
                    f"but rook {chess.square_name(wr)} is on neither king {chess.square_name(wk)}'s rank nor file.",
                )
            if not moves:
                return _make_gap(board, input_state, active_state, "2.3", False,
                                 "No legal one-square perpendicular rook move exists.")
            cont = Continuation(
                kind="after_black_2_3_conditional",
                description="Then after Black's move, if valid quarter cage -> phase 3; else -> 2.1",
            )
            return _make_result(board, input_state, active_state, "2.3", False, [(m, cont) for m in moves])

    return _make_gap(board, input_state, active_state, "Phase2", False, "No Phase 2 rule supplied a candidate.")


def _eval_phase3(board: chess.Board, input_state: MethodState, active_state: MethodState, start_rule: str) -> StepResult:
    wk, wr, bk = get_krk_pieces(board)
    assert wr is not None
    wf, wrk = chess.square_file(wk), chess.square_rank(wk)
    rf, rr = chess.square_file(wr), chess.square_rank(wr)
    bf, br = chess.square_file(bk), chess.square_rank(bk)

    cur_cage = get_quarter_cage(board)
    if cur_cage is None or not cur_cage.is_valid:
        return _make_gap(
            board, input_state, active_state, start_rule, False,
            f"Phase 3 requires a valid quarter cage, found {cur_cage}.",
        )

    order = ["3.1", "3.2", "3.3", "3.4"]
    idx = order.index(start_rule)
    shrink_targets: tuple[chess.Square, chess.Square] | None = None

    for rule_id in order[idx:]:
        if rule_id == "3.1":
            best_size: int | None = None
            best_entries: list[tuple[chess.Move, QuarterCage]] = []
            for m in _legal_rook_moves(board, wr):
                if is_guarded_by_king(m.to_square, wk):
                    b2 = board.copy(stack=False)
                    b2.push(m)
                    c2 = get_quarter_cage(b2)
                    if c2 is not None and c2.is_valid and c2.corner == cur_cage.corner and c2.size < cur_cage.size:
                        if best_size is None or c2.size < best_size:
                            best_size = c2.size
                            best_entries = [(m, c2)]
                        elif c2.size == best_size:
                            best_entries.append((m, c2))
            if best_entries:
                moves_and_conts = []
                for m, c2 in best_entries:
                    if c2.is_one_line:
                        cont = Continuation(
                            kind="after_black_proceed_phase",
                            description="Then after any Black move, proceed to phase four",
                            target_phase=4,
                            leaving_phase=3,
                        )
                    else:
                        cont = Continuation(
                            kind="after_black_continue_rule",
                            description="Then after any Black move, continue with 3.1",
                            target_rule="3.1",
                        )
                    moves_and_conts.append((m, cont))
                return _make_result(board, input_state, active_state, "3.1", True, moves_and_conts)

        else:
            if shrink_targets is None:
                shrink_targets = cur_cage.king_shrink_targets()

            if rule_id == "3.2":
                moves = [m for m in _legal_king_moves(board, wk) if m.to_square in shrink_targets]
                if moves:
                    cont = Continuation(
                        kind="after_black_manoeuvre",
                        description="After Black's reply, 3.2 step 2 (shrink with rook)",
                        manoeuvre="3.2",
                        manoeuvre_step=2,
                    )
                    return _make_result(board, input_state, active_state, "3.2.1", True, [(m, cont) for m in moves])

            elif rule_id == "3.3":
                # Condition: WK is at king distance 1 from a shrink target,
                # cannot move onto it because BK attacks it.
                blocked_by_bk = [
                    t for t in shrink_targets
                    if king_distance(wk, t) == 1
                    and king_distance(bk, t) == 1
                    and chess.Move(wk, t) not in board.legal_moves
                ]
                if blocked_by_bk:
                    if wf == rf:
                        target = chess.square(bf, wrk)
                        move = chess.Move(wk, target)
                        valid = (target != wk and move in board.legal_moves and abs(bf - wf) == 1)
                        desc = f"branch 1 (WK on R file -> BK file {chess.square_name(target)})"
                    elif wf == bf:
                        target = chess.square(rf, wrk)
                        move = chess.Move(wk, target)
                        valid = (
                            target != wk
                            and move in board.legal_moves
                            and abs(rf - wf) == 1
                            and is_guarded_by_king(wr, target)
                        )
                        desc = f"branch 2 (kings share file -> R file guarding R {chess.square_name(target)})"
                    elif wrk == rr:
                        target = chess.square(wf, br)
                        move = chess.Move(wk, target)
                        valid = (target != wk and move in board.legal_moves and abs(br - wrk) == 1)
                        desc = f"branch 3 (WK on R rank -> BK rank {chess.square_name(target)})"
                    else:
                        target = chess.square(wf, rr)
                        move = chess.Move(wk, target)
                        valid = (
                            target != wk
                            and move in board.legal_moves
                            and abs(rr - wrk) == 1
                            and is_guarded_by_king(wr, target)
                        )
                        desc = f"branch 4 (else -> R rank guarding R {chess.square_name(target)})"

                    if not valid:
                        return _make_gap(
                            board, input_state, active_state, "3.3", True,
                            f"Condition held (blocked targets {[chess.square_name(t) for t in blocked_by_bk]}), "
                            f"but {desc} is illegal or fails guarding condition.",
                        )
                    cont = Continuation(
                        kind="after_black_continue_rule",
                        description="Then after any Black move, continue with 3.1",
                        target_rule="3.1",
                    )
                    return _make_result(board, input_state, active_state, "3.3", True, [(move, cont)])

            elif rule_id == "3.4":
                # Move WK along its rank onto R's file, or along its file onto R's rank.
                raw_targets = [chess.square(rf, wrk), chess.square(wf, rr)]
                diags: list[str] = []
                moves: list[chess.Move] = []
                seen: set[chess.Move] = set()
                for t in raw_targets:
                    if t == wk:
                        diags.append(f"3.4_NOTE: WK already on target line ({chess.square_name(t)}).")
                        continue
                    m = chess.Move(wk, t)
                    if m in board.legal_moves:
                        if m not in seen:
                            seen.add(m)
                            moves.append(m)
                    else:
                        diags.append(f"3.4_NOTE: geometric candidate {m.uci()} is illegal.")
                if not moves:
                    return _make_gap(board, input_state, active_state, "3.4", False,
                                     "Neither geometric approach square is a legal king move.", diags)
                cont = Continuation(
                    kind="after_black_continue_rule",
                    description="Then after any Black move, continue with 3.1",
                    target_rule="3.1",
                )
                return _make_result(board, input_state, active_state, "3.4", False, [(m, cont) for m in moves], diags)

    return _make_gap(board, input_state, active_state, "Phase3", False, "No Phase 3 rule supplied a candidate.")


def _eval_phase4(board: chess.Board, input_state: MethodState, active_state: MethodState, start_rule: str) -> StepResult:
    wk, wr, bk = get_krk_pieces(board)
    assert wr is not None
    if active_state.rook_lock_sq is None or active_state.king_lock_sq is None or active_state.phase4_branch is None:
        return _make_gap(board, input_state, active_state, start_rule, True,
                         "Phase 4 memory (lock squares / branch) is unset.")

    branch = active_state.phase4_branch
    r_lock = active_state.rook_lock_sq
    k_lock = active_state.king_lock_sq
    wf, wrk = chess.square_file(wk), chess.square_rank(wk)
    rf, rr = chess.square_file(wr), chess.square_rank(wr)
    bf, br = chess.square_file(bk), chess.square_rank(bk)
    klf, klr = chess.square_file(k_lock), chess.square_rank(k_lock)

    order = [f"4.{branch}1", f"4.{branch}2", f"4.{branch}3", f"4.{branch}4"]
    idx = order.index(start_rule)
    loop_rule = f"4.{branch}1"

    for rule_id in order[idx:]:
        if rule_id.endswith("1"):
            if wr != r_lock:
                cur_cage = get_quarter_cage(board)
                if cur_cage is None or not cur_cage.is_valid:
                    return _make_gap(board, input_state, active_state, rule_id, True,
                                     f"No valid quarter cage while checking {rule_id}.")
                best_size: int | None = None
                best_moves: list[chess.Move] = []
                for m in _legal_rook_moves(board, wr):
                    if is_guarded_by_king(m.to_square, wk):
                        b2 = board.copy(stack=False)
                        b2.push(m)
                        c2 = get_quarter_cage(b2)
                        if c2 is not None and c2.is_valid and c2.corner == cur_cage.corner and c2.size < cur_cage.size:
                            if best_size is None or c2.size < best_size:
                                best_size = c2.size
                                best_moves = [m]
                            elif c2.size == best_size:
                                best_moves.append(m)
                if best_moves:
                    cont = Continuation(
                        kind="after_black_continue_rule",
                        description=f"Then after any Black move, continue with {loop_rule}",
                        target_rule=loop_rule,
                        keep_phase4_memory=True,
                    )
                    return _make_result(board, input_state, active_state, rule_id, True, [(m, cont) for m in best_moves])

        elif rule_id.endswith("2"):
            if wr == r_lock:
                move = chess.Move(wk, k_lock)
                if wk != k_lock and move in board.legal_moves:
                    cont = Continuation(
                        kind="after_black_continue_rule",
                        description=f"Then after any Black move, continue with 5.{branch}1",
                        target_rule=f"5.{branch}1",
                        keep_phase4_memory=False,
                        leaving_phase=4,
                    )
                    return _make_result(board, input_state, active_state, rule_id, True, [(move, cont)])

        elif rule_id.endswith("3"):
            if branch == "R":
                cond = (wf == bf and abs(wrk - br) == 2)
                if cond:
                    moves = [
                        m for m in _legal_king_moves(board, wk)
                        if chess.square_file(m.to_square) == rf and is_guarded_by_king(wr, m.to_square)
                    ]
                    if not moves:
                        return _make_gap(board, input_state, active_state, rule_id, True,
                                         "Kings share file with 1 sq between, but no legal WK move onto rook's file guards rook.")
                    cont = Continuation(
                        kind="after_black_continue_rule",
                        description="Then after any Black move, continue with 4.R1",
                        target_rule="4.R1",
                        keep_phase4_memory=True,
                    )
                    return _make_result(board, input_state, active_state, rule_id, True, [(m, cont) for m in moves])
            else:
                cond = (wrk == br and abs(wf - bf) == 2)
                if cond:
                    moves = [
                        m for m in _legal_king_moves(board, wk)
                        if chess.square_rank(m.to_square) == rr and is_guarded_by_king(wr, m.to_square)
                    ]
                    if not moves:
                        return _make_gap(board, input_state, active_state, rule_id, True,
                                         "Kings share rank with 1 sq between, but no legal WK move onto rook's rank guards rook.")
                    cont = Continuation(
                        kind="after_black_continue_rule",
                        description="Then after any Black move, continue with 4.F1",
                        target_rule="4.F1",
                        keep_phase4_memory=True,
                    )
                    return _make_result(board, input_state, active_state, rule_id, True, [(m, cont) for m in moves])

        elif rule_id.endswith("4"):
            cont = Continuation(
                kind="after_black_continue_rule",
                description=f"Then after any Black move, continue with {loop_rule}",
                target_rule=loop_rule,
                keep_phase4_memory=True,
            )
            if branch == "R":
                if wrk == klr:
                    if wf == klf:
                        return _make_gap(
                            board, input_state, active_state, rule_id, True,
                            f"WK already occupies king_cage_lock_square {chess.square_name(k_lock)}; "
                            f"'towards the king cage lock square' is undefined.",
                        )
                    df = 1 if klf > wf else -1
                    move = chess.Move(wk, chess.square(wf + df, wrk))
                    if move not in board.legal_moves:
                        return _make_gap(board, input_state, active_state, rule_id, True,
                                         f"Required move {move.uci()} towards king_lock is illegal.")
                    return _make_result(board, input_state, active_state, rule_id, True, [(move, cont)])
                elif wrk == rr:
                    cur_cage = get_quarter_cage(board)
                    if cur_cage is None or not cur_cage.is_valid:
                        return _make_gap(board, input_state, active_state, rule_id, True,
                                         "No valid quarter cage for 4.R4 diagonal branch.")
                    moves = [
                        m for m in _legal_king_moves(board, wk)
                        if abs(chess.square_file(m.to_square) - wf) == 1
                        and abs(chess.square_rank(m.to_square) - wrk) == 1
                        and is_guarded_by_king(wr, m.to_square)
                        and not cur_cage.contains(m.to_square)
                    ]
                    if not moves:
                        return _make_gap(board, input_state, active_state, rule_id, True,
                                         "No legal diagonal WK move guards rook outside valid quarter cage.")
                    return _make_result(board, input_state, active_state, rule_id, True, [(m, cont) for m in moves])
                else:
                    moves = [
                        m for m in _legal_king_moves(board, wk)
                        if chess.square_file(m.to_square) == wf
                        and abs(chess.square_rank(m.to_square) - wrk) == 1
                        and chess.square_rank(m.to_square) == rr
                    ]
                    if not moves:
                        return _make_gap(board, input_state, active_state, rule_id, True,
                                         "No legal one-square file move lands WK on rook's rank.")
                    return _make_result(board, input_state, active_state, rule_id, True, [(m, cont) for m in moves])
            else:
                if wf == klf:
                    if wrk == klr:
                        return _make_gap(
                            board, input_state, active_state, rule_id, True,
                            f"WK already occupies king_cage_lock_square {chess.square_name(k_lock)}; "
                            f"'towards the king cage lock square' is undefined.",
                        )
                    dr = 1 if klr > wrk else -1
                    move = chess.Move(wk, chess.square(wf, wrk + dr))
                    if move not in board.legal_moves:
                        return _make_gap(board, input_state, active_state, rule_id, True,
                                         f"Required move {move.uci()} towards king_lock is illegal.")
                    return _make_result(board, input_state, active_state, rule_id, True, [(move, cont)])
                elif wf == rf:
                    cur_cage = get_quarter_cage(board)
                    if cur_cage is None or not cur_cage.is_valid:
                        return _make_gap(board, input_state, active_state, rule_id, True,
                                         "No valid quarter cage for 4.F4 diagonal branch.")
                    moves = [
                        m for m in _legal_king_moves(board, wk)
                        if abs(chess.square_file(m.to_square) - wf) == 1
                        and abs(chess.square_rank(m.to_square) - wrk) == 1
                        and is_guarded_by_king(wr, m.to_square)
                        and not cur_cage.contains(m.to_square)
                    ]
                    if not moves:
                        return _make_gap(board, input_state, active_state, rule_id, True,
                                         "No legal diagonal WK move guards rook outside valid quarter cage.")
                    return _make_result(board, input_state, active_state, rule_id, True, [(m, cont) for m in moves])
                else:
                    moves = [
                        m for m in _legal_king_moves(board, wk)
                        if chess.square_rank(m.to_square) == wrk
                        and abs(chess.square_file(m.to_square) - wf) == 1
                        and chess.square_file(m.to_square) == rf
                    ]
                    if not moves:
                        return _make_gap(board, input_state, active_state, rule_id, True,
                                         "No legal one-square rank move lands WK on rook's file.")
                    return _make_result(board, input_state, active_state, rule_id, True, [(m, cont) for m in moves])

    return _make_gap(board, input_state, active_state, f"Phase4.{branch}", True, "No Phase 4 rule supplied a candidate.")


def _eval_phase5(board: chess.Board, input_state: MethodState, active_state: MethodState, start_rule: str) -> StepResult:
    wk, wr, bk = get_krk_pieces(board)
    assert wr is not None
    rf, rr = chess.square_file(wr), chess.square_rank(wr)
    bf, br = chess.square_file(bk), chess.square_rank(bk)
    branch = "R" if ".R" in start_rule else "F"
    cur_cage = get_quarter_cage(board)
    if cur_cage is None:
        return _make_gap(board, input_state, active_state, start_rule, True,
                         "Phase 5 requires a quarter cage to identify the corner.")

    order = [f"5.{branch}1", f"5.{branch}2"]
    idx = order.index(start_rule)

    for rule_id in order[idx:]:
        if rule_id == "5.R1":
            if bk == cur_cage.corner:
                move = chess.Move(wr, chess.square(rf, br))
                if move not in board.legal_moves:
                    return _make_gap(board, input_state, active_state, "5.R1", True,
                                     f"Required mating move {move.uci()} is illegal.")
                return _make_result(
                    board, input_state, active_state, "5.R1", True,
                    [(move, Continuation(kind="expect_mate", description="That is mate."))],
                )
        elif rule_id == "5.R2":
            moves = [
                m for m in _legal_rook_moves(board, wr)
                if chess.square_file(m.to_square) == rf
                and abs(chess.square_rank(m.to_square) - rr) == 1
                and is_guarded_by_king(m.to_square, wk)
            ]
            if not moves:
                return _make_gap(board, input_state, active_state, "5.R2.1", True,
                                 "No legal rook move 1 sq along file to square guarded by WK.")
            cont = Continuation(
                kind="after_black_manoeuvre",
                description="After Black's reply, 5.R2 step 2 (rank mate)",
                manoeuvre="5.R2",
                manoeuvre_step=2,
            )
            return _make_result(board, input_state, active_state, "5.R2.1", True, [(m, cont) for m in moves])
        elif rule_id == "5.F1":
            if bk == cur_cage.corner:
                move = chess.Move(wr, chess.square(bf, rr))
                if move not in board.legal_moves:
                    return _make_gap(board, input_state, active_state, "5.F1", True,
                                     f"Required mating move {move.uci()} is illegal.")
                return _make_result(
                    board, input_state, active_state, "5.F1", True,
                    [(move, Continuation(kind="expect_mate", description="That is mate."))],
                )
        elif rule_id == "5.F2":
            moves = [
                m for m in _legal_rook_moves(board, wr)
                if chess.square_rank(m.to_square) == rr
                and abs(chess.square_file(m.to_square) - rf) == 1
                and is_guarded_by_king(m.to_square, wk)
            ]
            if not moves:
                return _make_gap(board, input_state, active_state, "5.F2.1", True,
                                 "No legal rook move 1 sq along rank to square guarded by WK.")
            cont = Continuation(
                kind="after_black_manoeuvre",
                description="After Black's reply, 5.F2 step 2 (file mate)",
                manoeuvre="5.F2",
                manoeuvre_step=2,
            )
            return _make_result(board, input_state, active_state, "5.F2.1", True, [(m, cont) for m in moves])

    return _make_gap(board, input_state, active_state, f"Phase5.{branch}", True, "No Phase 5 rule supplied a candidate.")


# ---------------------------------------------------------------------------
# Main entry point: evaluate one White turn
# ---------------------------------------------------------------------------

def evaluate_white_turn(board: chess.Board, state: MethodState | None = None) -> StepResult:
    """Evaluate the method literally for White to move from (board, state)."""
    if board.turn != chess.WHITE:
        raise ValueError(f"Expected White to move, got {board.fen()}")
    if not board.is_valid():
        raise ValueError(f"Illegal chess position: {board.fen()}")
    if state is None:
        state = initial_state()

    _, wr, _ = get_krk_pieces(board)
    for color in (chess.WHITE, chess.BLACK):
        for pt in (chess.PAWN, chess.KNIGHT, chess.BISHOP, chess.QUEEN):
            if board.pieces(pt, color):
                raise ValueError(f"Non-KRK piece present in board: {board.fen()}")
    if board.pieces(chess.ROOK, chess.BLACK):
        raise ValueError(f"Black rook present in KRK board: {board.fen()}")
    if wr is None:
        return _make_gap(board, state, state, state.rule or f"Phase{state.phase}", False,
                         "White has no rook.")

    if state.mode == "manoeuvre":
        return _eval_manoeuvre(board, state)

    if state.mode == "continue_rule":
        assert state.rule is not None
        if state.rule.startswith("1."):
            return _eval_phase1(board, state, state, state.rule)
        if state.rule.startswith("2."):
            return _eval_phase2(board, state, state, state.rule)
        if state.rule.startswith("3."):
            return _eval_phase3(board, state, state, state.rule)
        if state.rule.startswith("4."):
            return _eval_phase4(board, state, state, state.rule)
        if state.rule.startswith("5."):
            return _eval_phase5(board, state, state, state.rule)
        return _make_gap(board, state, state, state.rule, False, f"Unknown rule referral {state.rule}.")

    if state.mode == "proceed_phase":
        assert state.phase is not None
        p = state.phase
        while p <= 5:
            if p == 1:
                if not is_connected(board):
                    active = MethodState(mode="proceed_phase", phase=1)
                    return _eval_phase1(board, state, active, "1.1")
                p = 2
            elif p == 2:
                cage = get_quarter_cage(board)
                if cage is None or cage.is_invalid:
                    active = MethodState(mode="proceed_phase", phase=2)
                    return _eval_phase2(board, state, active, "2.1")
                p = 3
            elif p == 3:
                cage = get_quarter_cage(board)
                if cage is None or not cage.is_one_line:
                    active = MethodState(mode="proceed_phase", phase=3)
                    return _eval_phase3(board, state, active, "3.1")
                p = 4
            elif p == 4:
                if not is_target_cage(board):
                    cage = get_quarter_cage(board)
                    if cage is None or not cage.is_one_line:
                        return _make_gap(
                            board, state, MethodState(mode="proceed_phase", phase=4), "Phase4.enter", True,
                            f"Entered Phase 4 without a one-line quarter cage (cage={cage}); lock squares undefined.",
                        )
                    r_lock, k_lock = cage.lock_squares()
                    branch = "R" if cage.is_one_rank else "F"
                    active = MethodState(
                        mode="proceed_phase",
                        phase=4,
                        phase4_branch=branch,
                        rook_lock_sq=r_lock,
                        king_lock_sq=k_lock,
                    )
                    return _eval_phase4(board, state, active, f"4.{branch}1")
                p = 5
            elif p == 5:
                if is_target_cage(board):
                    cage = get_quarter_cage(board)
                    assert cage is not None
                    if cage.is_one_rank:
                        active = MethodState(mode="proceed_phase", phase=5)
                        return _eval_phase5(board, state, active, "5.R1")
                    if cage.is_one_file:
                        active = MethodState(mode="proceed_phase", phase=5)
                        return _eval_phase5(board, state, active, "5.F1")
                    return _make_gap(board, state, MethodState(mode="proceed_phase", phase=5), "Phase5.enter", True,
                                     "Target cage is neither one-rank nor one-file.")
                p = 6
        return _make_gap(board, state, MethodState(mode="proceed_phase", phase=6), "Phase5.skip", False,
                         "Skipped past Phase 5; no phase entry condition held.")

    return _make_gap(board, state, state, state.mode, False, f"Cannot evaluate mode={state.mode}.")


# ---------------------------------------------------------------------------
# Game player (for bounded game traces / CLI)
# ---------------------------------------------------------------------------

@dataclass
class TurnRecord:
    move_number: int
    fen_before_white: str
    state_before_white: str
    active_state: str
    selecting_rule: str
    single_move_claimed: bool
    all_white_candidates: list[str]
    chosen_white_move: str | None
    white_continuation: str | None
    white_mismatches: list[str]
    star_violation: bool
    instruction_gap: str | None
    diagnostics: list[str]
    black_move: str | None = None
    black_policy_note: str | None = None
    post_black_mismatches: list[str] = field(default_factory=list)
    state_after_black: str | None = None


def play_game(
    fen: str,
    white_selector: Callable[[chess.Board, StepResult], CandidateMove],
    black_selector: Callable[[chess.Board], tuple[chess.Move, str]],
    max_white_moves: int = 60,
) -> dict:
    """Play a single bounded game from `fen` using literal method rules."""
    board = chess.Board(fen)
    state = initial_state()
    records: list[TurnRecord] = []
    outcome = "max_moves_reached"

    for move_no in range(1, max_white_moves + 1):
        step = evaluate_white_turn(board, state)
        if step.instruction_gap is not None or not step.candidates:
            records.append(
                TurnRecord(
                    move_number=move_no,
                    fen_before_white=step.fen,
                    state_before_white=step.input_state.summary(),
                    active_state=step.active_state.summary(),
                    selecting_rule=step.selecting_rule,
                    single_move_claimed=step.single_move_claimed,
                    all_white_candidates=[c.move.uci() for c in step.candidates],
                    chosen_white_move=None,
                    white_continuation=None,
                    white_mismatches=[],
                    star_violation=step.star_violation,
                    instruction_gap=step.instruction_gap,
                    diagnostics=list(step.diagnostics),
                )
            )
            outcome = "instruction_gap"
            break

        chosen = white_selector(board, step)
        rec = TurnRecord(
            move_number=move_no,
            fen_before_white=step.fen,
            state_before_white=step.input_state.summary(),
            active_state=step.active_state.summary(),
            selecting_rule=step.selecting_rule,
            single_move_claimed=step.single_move_claimed,
            all_white_candidates=[c.move.uci() for c in step.candidates],
            chosen_white_move=chosen.move.uci(),
            white_continuation=chosen.continuation.description,
            white_mismatches=list(chosen.white_move_mismatches),
            star_violation=step.star_violation,
            instruction_gap=None,
            diagnostics=list(step.diagnostics),
        )
        board.push(chosen.move)

        if chosen.continuation.kind == "expect_mate":
            records.append(rec)
            outcome = "checkmate_prescribed" if board.is_checkmate() else "mate_claim_failed"
            break

        if board.is_game_over() or board.legal_moves.count() == 0:
            records.append(rec)
            if board.is_checkmate():
                outcome = "checkmate_continuation_mismatch"
            elif board.is_stalemate():
                outcome = "stalemate_continuation_mismatch"
            else:
                outcome = "game_over_continuation_mismatch"
            break

        b_move, b_note = black_selector(board)
        rec.black_move = b_move.uci()
        rec.black_policy_note = b_note
        board.push(b_move)

        next_state, post_mm = advance_after_black_reply(board, step.active_state, chosen.continuation)
        rec.post_black_mismatches = list(post_mm)
        rec.state_after_black = next_state.summary()
        records.append(rec)

        if board.is_insufficient_material():
            outcome = "rook_captured_insufficient_material"
            break

        state = next_state

    return {
        "start_fen": fen,
        "final_fen": board.fen(),
        "outcome": outcome,
        "white_moves": len(records),
        "records": records,
    }


# ---------------------------------------------------------------------------
# Simple deterministic Black defence policies (non-tablebase, geometric)
# ---------------------------------------------------------------------------

def black_stay_central_or_delay(board: chess.Board) -> tuple[chess.Move, str]:
    """Choose Black king move maximizing distance from nearest corner, then from White king, then from rook."""
    wk, wr, _ = get_krk_pieces(board)
    legal = list(board.legal_moves)
    # Capture undefended rook immediately if legal!
    if wr is not None:
        for m in legal:
            if m.to_square == wr:
                return m, "captures undefended rook"

    def score(m: chess.Move) -> tuple[int, int, int, str]:
        sq = m.to_square
        dist_nearest_corner = min(king_distance(sq, c) for c in CORNERS)
        dist_edge = min(
            chess.square_file(sq), 7 - chess.square_file(sq),
            chess.square_rank(sq), 7 - chess.square_rank(sq),
        )
        dist_wk = king_distance(sq, wk)
        return (dist_edge, dist_nearest_corner, dist_wk, m.uci())

    best = max(legal, key=score)
    return best, "maximize edge distance, then corner distance, then WK distance"


def black_harass_rook_or_corner(board: chess.Board) -> tuple[chess.Move, str]:
    """Try to attack/capture the rook or step toward a corner/stalemate trap."""
    wk, wr, _ = get_krk_pieces(board)
    legal = list(board.legal_moves)
    if wr is not None:
        for m in legal:
            if m.to_square == wr:
                return m, "captures undefended rook"

    def score(m: chess.Move) -> tuple[int, int, int, str]:
        sq = m.to_square
        dist_r = king_distance(sq, wr) if wr is not None else 8
        dist_corner = min(king_distance(sq, c) for c in CORNERS)
        return (-dist_r, -dist_corner, -king_distance(sq, wk), m.uci())

    best = max(legal, key=score)
    return best, "harass rook (minimize rook distance, then corner distance)"


def white_first_lex(board: chess.Board, step: StepResult) -> CandidateMove:
    return min(step.candidates, key=lambda c: c.move.uci())


def white_last_lex(board: chess.Board, step: StepResult) -> CandidateMove:
    return max(step.candidates, key=lambda c: c.move.uci())


def main() -> None:
    parser = argparse.ArgumentParser(description="Literal KRK quarter-board method evaluator & single-game runner.")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_step = sub.add_parser("step", help="Evaluate all permitted White candidates for a FEN.")
    p_step.add_argument("fen", help="Position FEN (White to move).")

    p_play = sub.add_parser("play", help="Play one game from a starting FEN.")
    p_play.add_argument("fen", help="Starting FEN (White to move).")
    p_play.add_argument("--white", choices=("first", "last"), default="first", help="Tie-break among permitted White moves.")
    p_play.add_argument("--black", choices=("central", "harass"), default="central", help="Black defence policy.")
    p_play.add_argument("--max-moves", type=int, default=60)
    p_play.add_argument("--json", action="store_true")

    args = parser.parse_args()
    if args.cmd == "step":
        board = chess.Board(args.fen)
        res = evaluate_white_turn(board, initial_state())
        out = {
            "fen": res.fen,
            "active_state": res.active_state.summary(),
            "selecting_rule": res.selecting_rule,
            "single_move_claimed": res.single_move_claimed,
            "star_violation": res.star_violation,
            "instruction_gap": res.instruction_gap,
            "candidates": [
                {
                    "move": c.move.uci(),
                    "continuation": c.continuation.description,
                    "white_move_mismatches": list(c.white_move_mismatches),
                }
                for c in res.candidates
            ],
            "diagnostics": list(res.diagnostics),
        }
        print(json.dumps(out, indent=2))
    elif args.cmd == "play":
        w_sel = white_first_lex if args.white == "first" else white_last_lex
        b_sel = black_stay_central_or_delay if args.black == "central" else black_harass_rook_or_corner
        res = play_game(args.fen, w_sel, b_sel, max_white_moves=args.max_moves)
        if args.json:
            res_json = dict(res)
            res_json["records"] = [r.__dict__ for r in res["records"]]
            print(json.dumps(res_json, indent=2))
        else:
            print(f"Start: {res['start_fen']}")
            print(f"Outcome: {res['outcome']} in {res['white_moves']} White moves | Final: {res['final_fen']}")
            for r in res["records"]:
                cands = ",".join(r.all_white_candidates)
                star = "*" if r.single_move_claimed else ""
                print(
                    f"{r.move_number:2d}. [{r.selecting_rule}{star}] W:{r.chosen_white_move} (all=[{cands}]) "
                    f"B:{r.black_move} | state: {r.active_state}"
                )
                if r.instruction_gap:
                    print(f"    GAP: {r.instruction_gap}")
                for m in r.white_mismatches + r.post_black_mismatches:
                    print(f"    MISMATCH: {m}")
                for d in r.diagnostics:
                    print(f"    DIAG: {d}")


if __name__ == "__main__":
    main()
