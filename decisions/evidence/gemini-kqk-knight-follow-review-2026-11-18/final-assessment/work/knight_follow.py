"""Independent literal implementation of the KQK Knight Follow method.

Implements every definition, phase entry condition, rule condition, candidate
set, and continuation literally from `/work/instructions.md` using only ordinary
`python-chess` move legality and terminal position detection.

Design guarantees:
- Returns ALL legal candidates allowed by the selecting rule's wording (never
  truncating tied choices or filtering by undeclared safety/mate/repetition
  heuristics).
- Treats `(*)` uniqueness marks strictly as testable claims, reporting any
  position where a `(*)` rule yields 0 or >1 candidates.
- Raises/returns a labelled `INSTRUCTION_GAP` diagnostic whenever a rule's
  condition holds with 0 legal candidates, a required lookup/cage is missing,
  or a pass yields no rule—never silently falling through or inventing defaults.
- Checks every candidate move for DEEP RED instruction/continuation mismatches
  (including checkmate or stalemate on rules requiring a Black reply, non-mate
  on 4.2, and post-Black-reply exit-state mismatches), preserving the literal
  candidate rather than suppressing it.

Public API:
- `initial_memory() -> MethodMemory`
- `select_moves(board: chess.Board, memory: MethodMemory | None = None) -> SelectionResult`
- `next_memory_after_black(board_after_black: chess.Board, candidate: MoveCandidate) -> MethodMemory`
- `analyze_position(board: chess.Board) -> PositionGeometry`
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Literal, Optional

import chess

CORNERS: tuple[chess.Square, ...] = (chess.A1, chess.A8, chess.H1, chess.H8)

# Table from instructions.md lines 73-82:
# (quarter_cage_corner, queen_cage_lock_square, support_mating_square, mating_square)
FINISHING_TABLE: tuple[tuple[chess.Square, chess.Square, chess.Square, chess.Square], ...] = (
    (chess.A8, chess.D7, chess.B6, chess.B7),
    (chess.A8, chess.B5, chess.C7, chess.B7),
    (chess.H8, chess.E7, chess.G6, chess.G7),
    (chess.H8, chess.G5, chess.F7, chess.G7),
    (chess.A1, chess.D2, chess.B3, chess.B2),
    (chess.A1, chess.B4, chess.C2, chess.B2),
    (chess.H1, chess.E2, chess.G3, chess.G2),
    (chess.H1, chess.G4, chess.F2, chess.G2),
)

LOCK_SQUARES_BY_CORNER: dict[chess.Square, tuple[chess.Square, chess.Square]] = {
    corner: tuple(row[1] for row in FINISHING_TABLE if row[0] == corner)
    for corner in CORNERS
}

TABLE_BY_CORNER_AND_LOCK: dict[
    tuple[chess.Square, chess.Square], tuple[chess.Square, chess.Square]
] = {
    (corner, lock_sq): (support_sq, mating_sq)
    for corner, lock_sq, support_sq, mating_sq in FINISHING_TABLE
}

UNIQUE_MARKED_RULES: frozenset[str] = frozenset({"3.1", "3.2", "3.3", "3.5", "4.1", "4.2"})

PHASE_RULES: dict[int, tuple[str, ...]] = {
    1: ("1.1", "1.2", "1.3"),
    2: ("2.1",),
    3: ("3.1", "3.2", "3.3", "3.4", "3.5", "3.6"),
    4: ("4.1", "4.2"),
}

RULE_TO_PHASE: dict[str, int] = {
    rule: phase for phase, rules in PHASE_RULES.items() for rule in rules
}


@dataclass(frozen=True, order=True)
class MethodMemory:
    """Remembered control state required between turns by instructions.md.

    - kind='phase', target='1'|'2'|'3'|'4': check phase entry conditions forward.
    - kind='rule', target='1.1'|'3.1'|'4.1': resume at rule without rechecking
      the phase's entry condition.
    - kind='after_black_1.2', target='1.2': post-White marker for Rule 1.2 whose
      concrete successor memory depends on Black's reply (valid quarter cage ->
      proceed to phase 2; otherwise -> continue with 1.1).
    - kind='finished', target='mate': authorized terminal checkmate (1.1, 2.1, 4.2).
    - kind='error_terminal', target=...: game ended where the rule required a
      Black reply (DEEP RED mismatch) or 4.2 failed to mate.
    """

    kind: Literal["phase", "rule", "after_black_1.2", "finished", "error_terminal"]
    target: str

    def label(self) -> str:
        if self.kind == "phase":
            return f"proceed to phase {self.target}"
        if self.kind == "rule":
            return f"continue with {self.target}"
        if self.kind == "after_black_1.2":
            return "after Black's move (1.2: valid cage -> phase 2, else -> 1.1)"
        if self.kind == "finished":
            return f"finished ({self.target})"
        return f"error_terminal ({self.target})"


def initial_memory() -> MethodMemory:
    """Return the initial control state ('Start with the first phase.')."""
    return MethodMemory(kind="phase", target="1")


@dataclass(frozen=True)
class Diagnostic:
    """Structured finding/error attached to a selection result."""

    code: Literal[
        "INSTRUCTION_GAP",
        "DEEP_RED_TERMINAL_MISMATCH",
        "DEEP_RED_NON_MATE_ON_4_2",
        "DEEP_RED_EXIT_STATE_MISMATCH",
        "UNIQUENESS_CLAIM_VIOLATION",
        "NOTE_CLAIM_VIOLATION",
        "INVARIANT_ANOMALY",
    ]
    rule: Optional[str]
    message: str
    move_uci: Optional[str] = None
    black_reply_uci: Optional[str] = None


@dataclass(frozen=True)
class QuarterCage:
    """A rectangular quarter cage block defined by instructions.md lines 29-48."""

    corner: chess.Square
    queen_sq: chess.Square
    min_file: int
    max_file: int
    min_rank: int
    max_rank: int
    size: int
    valid: bool

    def contains(self, sq: chess.Square) -> bool:
        f = chess.square_file(sq)
        r = chess.square_rank(sq)
        return self.min_file <= f <= self.max_file and self.min_rank <= r <= self.max_rank

    @property
    def is_one_rank(self) -> bool:
        return self.valid and (self.max_rank - self.min_rank + 1) == 2

    @property
    def is_one_file(self) -> bool:
        return self.valid and (self.max_file - self.min_file + 1) == 2

    @property
    def is_one_line(self) -> bool:
        return self.is_one_rank or self.is_one_file

    @property
    def is_target_cage(self) -> bool:
        return self.valid and (self.corner, self.queen_sq) in TABLE_BY_CORNER_AND_LOCK


@dataclass(frozen=True)
class PositionGeometry:
    """Computed geometric definitions for a KQK board position."""

    wk: chess.Square
    wq: chess.Square
    bk: chess.Square
    quarter_cages: tuple[QuarterCage, ...]
    knight_distance: bool
    king_free_edge_lines: tuple[str, ...]

    @property
    def quarter_cage(self) -> Optional[QuarterCage]:
        return self.quarter_cages[0] if len(self.quarter_cages) == 1 else None

    @property
    def valid_quarter_cage(self) -> Optional[QuarterCage]:
        qc = self.quarter_cage
        return qc if qc is not None and qc.valid else None

    @property
    def target_cage(self) -> Optional[QuarterCage]:
        qc = self.valid_quarter_cage
        return qc if qc is not None and qc.is_target_cage else None


@dataclass(frozen=True)
class MoveCandidate:
    """A single literal candidate move returned by a selecting rule."""

    move: chess.Move
    uci: str
    san: str
    rule: str
    continuation_spec: str
    successor_memory: MethodMemory
    distinct_post_black_memories: tuple[MethodMemory, ...]
    issues: tuple[Diagnostic, ...]


@dataclass(frozen=True)
class SelectionResult:
    """Complete output of running the literal selector on one White-to-move position."""

    fen: str
    input_memory: MethodMemory
    entered_phase: Optional[int]
    selecting_rule: Optional[str]
    rule_marked_unique: bool
    candidates: tuple[MoveCandidate, ...]
    distinct_successor_memories: tuple[MethodMemory, ...]
    status: Literal["ok", "mismatches_present", "instruction_gap"]
    issues: tuple[Diagnostic, ...]


def extract_kqk_pieces(board: chess.Board) -> tuple[chess.Square, chess.Square, chess.Square]:
    """Validate that `board` is a legal KQK position and return (wk, wq, bk)."""
    if not board.is_valid():
        raise ValueError(f"Illegal chess position: {board.fen()}")
    piece_map = board.piece_map()
    wks = [sq for sq, p in piece_map.items() if p == chess.Piece(chess.KING, chess.WHITE)]
    wqs = [sq for sq, p in piece_map.items() if p == chess.Piece(chess.QUEEN, chess.WHITE)]
    bks = [sq for sq, p in piece_map.items() if p == chess.Piece(chess.KING, chess.BLACK)]
    if len(wks) != 1 or len(wqs) != 1 or len(bks) != 1 or len(piece_map) != 3:
        raise ValueError(f"Position is not KQK (WK+WQ vs BK): {board.fen()}")
    return wks[0], wqs[0], bks[0]


def is_adjacent(sq1: chess.Square, sq2: chess.Square) -> bool:
    """True iff sq1 is next to sq2 (orthogonally or diagonally)."""
    return sq1 != sq2 and max(
        abs(chess.square_file(sq1) - chess.square_file(sq2)),
        abs(chess.square_rank(sq1) - chess.square_rank(sq2)),
    ) == 1


def is_knight_move(sq1: chess.Square, sq2: chess.Square) -> bool:
    """True iff sq1 and sq2 are a knight's move apart."""
    df = abs(chess.square_file(sq1) - chess.square_file(sq2))
    dr = abs(chess.square_rank(sq1) - chess.square_rank(sq2))
    return (df == 1 and dr == 2) or (df == 2 and dr == 1)


def is_guarded_by_wk(sq: chess.Square, wk: chess.Square) -> bool:
    return is_adjacent(sq, wk)


def is_attacked_by_bk(sq: chess.Square, bk: chess.Square) -> bool:
    return is_adjacent(sq, bk)


def find_quarter_cages(
    wk: chess.Square, wq: chess.Square, bk: chess.Square
) -> tuple[QuarterCage, ...]:
    """Find all quarter cages according to instructions.md lines 29-39."""
    qf, qr = chess.square_file(wq), chess.square_rank(wq)
    bf, br = chess.square_file(bk), chess.square_rank(bk)
    wf, wr = chess.square_file(wk), chess.square_rank(wk)

    if bf == qf or br == qr:
        return ()

    cages: list[QuarterCage] = []
    for corner in CORNERS:
        cf, cr = chess.square_file(corner), chess.square_rank(corner)
        min_f, max_f = (qf, cf) if qf <= cf else (cf, qf)
        min_r, max_r = (qr, cr) if qr <= cr else (cr, qr)
        bk_in = min_f <= bf <= max_f and min_r <= br <= max_r
        wk_in = min_f <= wf <= max_f and min_r <= wr <= max_r
        if bk_in and not wk_in:
            size = (max_f - min_f + 1) * (max_r - min_r + 1)
            valid = not is_knight_move(wq, corner)
            cages.append(
                QuarterCage(
                    corner=corner,
                    queen_sq=wq,
                    min_file=min_f,
                    max_file=max_f,
                    min_rank=min_r,
                    max_rank=max_r,
                    size=size,
                    valid=valid,
                )
            )
    return tuple(cages)


def king_free_edge_lines(wk: chess.Square, bk: chess.Square) -> tuple[str, ...]:
    """Return names of all king-free outer lines (instructions.md lines 89-91)."""
    wf, wr = chess.square_file(wk), chess.square_rank(wk)
    bf, br = chess.square_file(bk), chess.square_rank(bk)
    lines: list[str] = []
    if wr != 0 and br != 0:
        lines.append("rank_1")
    if wr != 7 and br != 7:
        lines.append("rank_8")
    if wf != 0 and bf != 0:
        lines.append("file_a")
    if wf != 7 and bf != 7:
        lines.append("file_h")
    return tuple(lines)


def is_on_king_free_edge_line(sq: chess.Square, kf_lines: tuple[str, ...]) -> bool:
    f, r = chess.square_file(sq), chess.square_rank(sq)
    return (
        ("rank_1" in kf_lines and r == 0)
        or ("rank_8" in kf_lines and r == 7)
        or ("file_a" in kf_lines and f == 0)
        or ("file_h" in kf_lines and f == 7)
    )


def analyze_position(board: chess.Board) -> PositionGeometry:
    """Compute all geometric definitions for a legal KQK position."""
    wk, wq, bk = extract_kqk_pieces(board)
    cages = find_quarter_cages(wk, wq, bk)
    return PositionGeometry(
        wk=wk,
        wq=wq,
        bk=bk,
        quarter_cages=cages,
        knight_distance=is_knight_move(wq, bk),
        king_free_edge_lines=king_free_edge_lines(wk, bk),
    )


def lookup_finishing_squares(
    cage: QuarterCage,
) -> tuple[Optional[tuple[chess.Square, chess.Square]], Optional[str]]:
    """Look up (support_mating_square, mating_square) literally via lines 61-82.

    Returns ((support_sq, mating_sq), None) on unambiguous success, or
    (None, error_message) if the lookup is undefined or ambiguous.
    """
    if not cage.is_target_cage:
        return None, "Cage is not a target cage."
    if cage.is_one_rank and cage.is_one_file:
        return None, "Ambiguous one-line lookup: cage is both one-rank and one-file (2x2)."
    if not cage.is_one_line:
        return None, "Target cage is not a one-line quarter cage; support mating square undefined."

    qf = chess.square_file(cage.queen_sq)
    qr = chess.square_rank(cage.queen_sq)
    matching_locks: list[chess.Square] = []
    for lock_sq in LOCK_SQUARES_BY_CORNER[cage.corner]:
        if cage.is_one_rank and chess.square_rank(lock_sq) == qr:
            matching_locks.append(lock_sq)
        elif cage.is_one_file and chess.square_file(lock_sq) == qf:
            matching_locks.append(lock_sq)

    if len(matching_locks) != 1:
        return None, f"Expected 1 lock square on queen's line, found {len(matching_locks)}."
    lock_sq = matching_locks[0]
    if lock_sq != cage.queen_sq:
        return None, (
            f"One-line lock square {chess.square_name(lock_sq)} does not match "
            f"queen square {chess.square_name(cage.queen_sq)}."
        )
    return TABLE_BY_CORNER_AND_LOCK[(cage.corner, lock_sq)], None


def _queen_legal_moves(board: chess.Board, wq: chess.Square) -> list[chess.Move]:
    return sorted(
        (m for m in board.legal_moves if m.from_square == wq),
        key=lambda m: m.uci(),
    )


def _king_legal_moves(board: chess.Board, wk: chess.Square) -> list[chess.Move]:
    return sorted(
        (m for m in board.legal_moves if m.from_square == wk),
        key=lambda m: m.uci(),
    )


def _post_move_board(board: chess.Board, move: chess.Move) -> chess.Board:
    b = board.copy(stack=False)
    b.push(move)
    return b


def _sign(x: int) -> int:
    return 1 if x > 0 else (-1 if x < 0 else 0)


def _phase2_shrink_candidates(
    board: chess.Board, geom: PositionGeometry, cage: QuarterCage
) -> tuple[list[chess.Move], Optional[int]]:
    """Return all legal queen moves minimizing valid quarter cage size for `cage.corner`.

    Does not filter by `< cage.size` here; returns `(best_moves, min_size)` so
    Phase 2 entry can test `min_size < cage.size` and Rule 2.1 can verify it.
    """
    scored: list[tuple[int, chess.Move]] = []
    for move in _queen_legal_moves(board, geom.wq):
        dst = move.to_square
        if not (is_guarded_by_wk(dst, geom.wk) or not is_attacked_by_bk(dst, geom.bk)):
            continue
        post_cages = find_quarter_cages(geom.wk, dst, geom.bk)
        if len(post_cages) == 1 and post_cages[0].valid and post_cages[0].corner == cage.corner:
            scored.append((post_cages[0].size, move))
    if not scored:
        return [], None
    min_size = min(sz for sz, _ in scored)
    best = [m for sz, m in scored if sz == min_size]
    return best, min_size


def _phase2_strictly_smaller_moves(
    board: chess.Board, geom: PositionGeometry, cage: QuarterCage
) -> list[chess.Move]:
    """Moves satisfying Phase 2's entry condition ('can make a smaller valid quarter cage')."""
    moves: list[chess.Move] = []
    for move in _queen_legal_moves(board, geom.wq):
        dst = move.to_square
        if not (is_guarded_by_wk(dst, geom.wk) or not is_attacked_by_bk(dst, geom.bk)):
            continue
        post_cages = find_quarter_cages(geom.wk, dst, geom.bk)
        if (
            len(post_cages) == 1
            and post_cages[0].valid
            and post_cages[0].corner == cage.corner
            and post_cages[0].size < cage.size
        ):
            moves.append(move)
    return moves


def _check_black_replies(
    board_after_white: chess.Board,
    rule: str,
    move_uci: str,
    base_memory: MethodMemory,
    pre_cage: Optional[QuarterCage],
    check_exit_state: Optional[Literal["phase1", "phase2", "phase3"]] = None,
) -> tuple[tuple[MethodMemory, ...], list[Diagnostic]]:
    """Inspect all legal Black replies to compute concrete successor memories & exit checks."""
    issues: list[Diagnostic] = []
    black_moves = sorted(board_after_white.legal_moves, key=lambda m: m.uci())
    if not black_moves:
        term_kind = "checkmate" if board_after_white.is_checkmate() else "stalemate"
        issues.append(
            Diagnostic(
                code="DEEP_RED_TERMINAL_MISMATCH",
                rule=rule,
                move_uci=move_uci,
                message=(
                    f"Rule {rule} specifies a continuation after Black's move, "
                    f"but White's literal candidate {move_uci} immediately ends the "
                    f"game in {term_kind} with no legal Black reply."
                ),
            )
        )
        return (MethodMemory("error_terminal", f"{rule}:{term_kind}"),), issues

    post_memories: set[MethodMemory] = set()
    for bmove in black_moves:
        b_after = _post_move_board(board_after_white, bmove)
        # Check if Black captured White's queen (breaks KQK invariant).
        if len(b_after.pieces(chess.QUEEN, chess.WHITE)) != 1:
            issues.append(
                Diagnostic(
                    code="DEEP_RED_EXIT_STATE_MISMATCH",
                    rule=rule,
                    move_uci=move_uci,
                    black_reply_uci=bmove.uci(),
                    message=(
                        f"After {rule} move {move_uci}, Black reply {bmove.uci()} "
                        f"captures White's queen (leaving K vs K)."
                    ),
                )
            )
            post_memories.add(MethodMemory("error_terminal", f"{rule}:queen_captured"))
            continue

        b_geom = analyze_position(b_after)
        if len(b_geom.quarter_cages) > 1:
            issues.append(
                Diagnostic(
                    code="INVARIANT_ANOMALY",
                    rule=rule,
                    move_uci=move_uci,
                    black_reply_uci=bmove.uci(),
                    message=f"Multiple quarter cages found after Black reply {bmove.uci()}.",
                )
            )

        if base_memory.kind == "after_black_1.2":
            if b_geom.valid_quarter_cage is not None:
                post_memories.add(MethodMemory("phase", "2"))
            else:
                post_memories.add(MethodMemory("rule", "1.1"))
        else:
            post_memories.add(base_memory)

        # Verify phase exit state when this White move exits a phase.
        if check_exit_state == "phase1":
            if b_geom.valid_quarter_cage is None:
                issues.append(
                    Diagnostic(
                        code="DEEP_RED_EXIT_STATE_MISMATCH",
                        rule=rule,
                        move_uci=move_uci,
                        black_reply_uci=bmove.uci(),
                        message=(
                            f"Phase 1 exit state ('a valid quarter cage, or checkmate') "
                            f"not fulfilled after {move_uci} {bmove.uci()}."
                        ),
                    )
                )
        elif check_exit_state == "phase2":
            vc = b_geom.valid_quarter_cage
            if vc is None or pre_cage is None or vc.size >= pre_cage.size:
                issues.append(
                    Diagnostic(
                        code="DEEP_RED_EXIT_STATE_MISMATCH",
                        rule=rule,
                        move_uci=move_uci,
                        black_reply_uci=bmove.uci(),
                        message=(
                            f"Phase 2 exit state ('a smaller valid quarter cage, or checkmate') "
                            f"not fulfilled after {move_uci} {bmove.uci()}."
                        ),
                    )
                )
        elif check_exit_state == "phase3":
            if b_geom.target_cage is None:
                issues.append(
                    Diagnostic(
                        code="DEEP_RED_EXIT_STATE_MISMATCH",
                        rule=rule,
                        move_uci=move_uci,
                        black_reply_uci=bmove.uci(),
                        message=(
                            f"Phase 3 exit state ('the target cage') not fulfilled "
                            f"after {move_uci} {bmove.uci()} before continuing with 4.1."
                        ),
                    )
                )

    return tuple(sorted(post_memories)), issues


def _build_candidate(
    board: chess.Board,
    move: chess.Move,
    rule: str,
    pre_cage: Optional[QuarterCage],
) -> MoveCandidate:
    """Evaluate a single literal candidate move's continuation and diagnostics."""
    uci = move.uci()
    san = board.san(move)
    b_after = _post_move_board(board, move)
    post_geom = analyze_position(b_after)
    issues: list[Diagnostic] = []

    if len(post_geom.quarter_cages) > 1:
        issues.append(
            Diagnostic(
                code="INVARIANT_ANOMALY",
                rule=rule,
                move_uci=uci,
                message=f"Multiple quarter cages immediately after White move {uci}.",
            )
        )

    if rule == "1.1":
        if b_after.is_checkmate():
            mem = MethodMemory("finished", "mate")
            return MoveCandidate(
                move, uci, san, rule, "finished (mate)", mem, (mem,), tuple(issues)
            )
        base = MethodMemory("phase", "2")
        post_mems, rep_issues = _check_black_replies(
            b_after, rule, uci, base, pre_cage, check_exit_state="phase1"
        )
        issues.extend(rep_issues)
        eff_mem = post_mems[0] if any(m.kind == "error_terminal" for m in post_mems) else base
        return MoveCandidate(
            move,
            uci,
            san,
            rule,
            "otherwise, after any Black move, proceed to phase two",
            eff_mem,
            post_mems,
            tuple(issues),
        )

    if rule == "1.2":
        base = MethodMemory("after_black_1.2", "1.2")
        post_mems, rep_issues = _check_black_replies(b_after, rule, uci, base, pre_cage)
        issues.extend(rep_issues)
        eff_mem = post_mems[0] if len(post_mems) == 1 and post_mems[0].kind == "error_terminal" else base
        return MoveCandidate(
            move,
            uci,
            san,
            rule,
            "after Black's move, if valid quarter cage -> proceed to phase two; else -> continue with 1.1",
            eff_mem,
            post_mems,
            tuple(issues),
        )

    if rule == "1.3":
        base = MethodMemory("rule", "1.1")
        post_mems, rep_issues = _check_black_replies(b_after, rule, uci, base, pre_cage)
        issues.extend(rep_issues)
        eff_mem = post_mems[0] if any(m.kind == "error_terminal" for m in post_mems) else base
        return MoveCandidate(
            move, uci, san, rule, "after any Black move, continue with 1.1", eff_mem, post_mems, tuple(issues)
        )

    if rule == "2.1":
        if b_after.is_checkmate():
            mem = MethodMemory("finished", "mate")
            return MoveCandidate(
                move, uci, san, rule, "finished (mate)", mem, (mem,), tuple(issues)
            )
        base = MethodMemory("phase", "3")
        post_mems, rep_issues = _check_black_replies(
            b_after, rule, uci, base, pre_cage, check_exit_state="phase2"
        )
        issues.extend(rep_issues)
        eff_mem = post_mems[0] if any(m.kind == "error_terminal" for m in post_mems) else base
        return MoveCandidate(
            move,
            uci,
            san,
            rule,
            "otherwise, after any Black move, proceed to phase three",
            eff_mem,
            post_mems,
            tuple(issues),
        )

    if rule == "3.1":
        if post_geom.target_cage is None:
            issues.append(
                Diagnostic(
                    code="NOTE_CLAIM_VIOLATION",
                    rule=rule,
                    move_uci=uci,
                    message=(
                        f"Rule 3.1 Note claims this move creates the target cage, "
                        f"but no target cage exists immediately after {uci}."
                    ),
                )
            )
        base = MethodMemory("rule", "4.1")
        post_mems, rep_issues = _check_black_replies(
            b_after, rule, uci, base, pre_cage, check_exit_state="phase3"
        )
        issues.extend(rep_issues)
        eff_mem = post_mems[0] if any(m.kind == "error_terminal" for m in post_mems) else base
        return MoveCandidate(
            move, uci, san, rule, "after any Black move, continue with 4.1", eff_mem, post_mems, tuple(issues)
        )

    if rule in ("3.2", "3.3", "3.6"):
        base = MethodMemory("rule", "3.1")
        post_mems, rep_issues = _check_black_replies(b_after, rule, uci, base, pre_cage)
        issues.extend(rep_issues)
        eff_mem = post_mems[0] if any(m.kind == "error_terminal" for m in post_mems) else base
        return MoveCandidate(
            move, uci, san, rule, "after any Black move, continue with 3.1", eff_mem, post_mems, tuple(issues)
        )

    if rule in ("3.4", "3.5"):
        if post_geom.target_cage is not None:
            base = MethodMemory("rule", "4.1")
            spec = "target cage after White's move -> after any Black move, continue with 4.1"
            exit_chk: Optional[Literal["phase3"]] = "phase3"
        else:
            base = MethodMemory("rule", "3.1")
            spec = "otherwise, after any Black move, continue with 3.1"
            exit_chk = None
        post_mems, rep_issues = _check_black_replies(
            b_after, rule, uci, base, pre_cage, check_exit_state=exit_chk
        )
        issues.extend(rep_issues)
        eff_mem = post_mems[0] if any(m.kind == "error_terminal" for m in post_mems) else base
        return MoveCandidate(move, uci, san, rule, spec, eff_mem, post_mems, tuple(issues))

    if rule == "4.1":
        base = MethodMemory("rule", "4.1")
        post_mems, rep_issues = _check_black_replies(b_after, rule, uci, base, pre_cage)
        issues.extend(rep_issues)
        eff_mem = post_mems[0] if any(m.kind == "error_terminal" for m in post_mems) else base
        return MoveCandidate(
            move, uci, san, rule, "after any Black move, continue with 4.1", eff_mem, post_mems, tuple(issues)
        )

    if rule == "4.2":
        if b_after.is_checkmate():
            mem = MethodMemory("finished", "mate")
            return MoveCandidate(
                move, uci, san, rule, "This is mate.", mem, (mem,), tuple(issues)
            )
        issues.append(
            Diagnostic(
                code="DEEP_RED_NON_MATE_ON_4_2",
                rule=rule,
                move_uci=uci,
                message=(
                    f"Rule 4.2 states 'Move the queen to the mating square. This is mate.' "
                    f"but {uci} does NOT deliver checkmate."
                ),
            )
        )
        mem = MethodMemory("error_terminal", "4.2:not_mate")
        return MoveCandidate(move, uci, san, rule, "This is mate. [VIOLATED]", mem, (mem,), tuple(issues))

    raise AssertionError(f"Unexpected rule id: {rule}")


def _make_gap_result(
    board: chess.Board,
    memory: MethodMemory,
    phase: Optional[int],
    rule: Optional[str],
    issues: list[Diagnostic],
) -> SelectionResult:
    return SelectionResult(
        fen=board.fen(),
        input_memory=memory,
        entered_phase=phase,
        selecting_rule=rule,
        rule_marked_unique=(rule in UNIQUE_MARKED_RULES if rule is not None else False),
        candidates=(),
        distinct_successor_memories=(),
        status="instruction_gap",
        issues=tuple(issues),
    )


def _finalize_rule_result(
    board: chess.Board,
    memory: MethodMemory,
    phase: int,
    rule: str,
    moves: list[chess.Move],
    pre_cage: Optional[QuarterCage],
    prior_issues: list[Diagnostic],
) -> SelectionResult:
    issues = list(prior_issues)
    unique_marked = rule in UNIQUE_MARKED_RULES
    if unique_marked and len(moves) != 1:
        issues.append(
            Diagnostic(
                code="UNIQUENESS_CLAIM_VIOLATION",
                rule=rule,
                message=(
                    f"Rule {rule} is marked (*) ('allows exactly one move when it applies'), "
                    f"but literal wording yields {len(moves)} legal move(s): "
                    f"{[m.uci() for m in moves]}."
                ),
            )
        )
    if not moves:
        issues.append(
            Diagnostic(
                code="INSTRUCTION_GAP",
                rule=rule,
                message=(
                    f"Rule {rule} applied (condition held or unconditional), "
                    f"but supplied 0 legal moves."
                ),
            )
        )
        return _make_gap_result(board, memory, phase, rule, issues)

    candidates = tuple(_build_candidate(board, m, rule, pre_cage) for m in moves)
    all_issues = list(issues)
    distinct_mems: set[MethodMemory] = set()
    for c in candidates:
        all_issues.extend(c.issues)
        distinct_mems.update(c.distinct_post_black_memories)

    status: Literal["ok", "mismatches_present", "instruction_gap"] = (
        "mismatches_present" if all_issues else "ok"
    )
    return SelectionResult(
        fen=board.fen(),
        input_memory=memory,
        entered_phase=phase,
        selecting_rule=rule,
        rule_marked_unique=unique_marked,
        candidates=candidates,
        distinct_successor_memories=tuple(sorted(distinct_mems)),
        status=status,
        issues=tuple(all_issues),
    )


def select_moves(
    board: chess.Board, memory: Optional[MethodMemory] = None
) -> SelectionResult:
    """Select ALL literal candidate moves for White according to `instructions.md`.

    Parameters
    ----------
    board:
        Legal KQK position with White to move (`board.turn == chess.WHITE`).
    memory:
        Current method memory (`initial_memory()` if omitted).

    Returns
    -------
    SelectionResult
        Contains selecting rule, all literal candidates, distinct successor
        memories, and any `INSTRUCTION_GAP`, `UNIQUENESS_CLAIM_VIOLATION`, or
        `DEEP_RED_*` diagnostics.
    """
    if memory is None:
        memory = initial_memory()
    if board.turn != chess.WHITE:
        raise ValueError(f"Expected White to move, got Black to move: {board.fen()}")

    geom = analyze_position(board)
    prior_issues: list[Diagnostic] = []

    if len(geom.quarter_cages) > 1:
        prior_issues.append(
            Diagnostic(
                code="INSTRUCTION_GAP",
                rule=None,
                message=(
                    f"Position has {len(geom.quarter_cages)} simultaneous quarter cages; "
                    f"definite-article references in instructions.md are ambiguous."
                ),
            )
        )
        return _make_gap_result(board, memory, None, None, prior_issues)

    # Determine starting phase and rule index from memory.
    if memory.kind == "phase":
        start_phase = int(memory.target)
        entered_phase: Optional[int] = None
        for p in range(start_phase, 5):
            if p == 1:
                if geom.quarter_cage is None or not geom.quarter_cage.valid:
                    entered_phase = 1
                    break
            elif p == 2:
                vc = geom.valid_quarter_cage
                if vc is not None and len(_phase2_strictly_smaller_moves(board, geom, vc)) > 0:
                    entered_phase = 2
                    break
            elif p == 3:
                if geom.target_cage is None:
                    entered_phase = 3
                    break
            elif p == 4:
                if geom.target_cage is not None:
                    entered_phase = 4
                    break
        if entered_phase is None:
            prior_issues.append(
                Diagnostic(
                    code="INSTRUCTION_GAP",
                    rule=None,
                    message=(
                        f"Proceeded from phase {start_phase} through phase 4, "
                        f"but no phase entry condition held."
                    ),
                )
            )
            return _make_gap_result(board, memory, None, None, prior_issues)
        rules_to_check = PHASE_RULES[entered_phase]
    elif memory.kind == "rule":
        target_rule = memory.target
        if target_rule not in RULE_TO_PHASE:
            raise ValueError(f"Unknown rule target in memory: {memory}")
        entered_phase = RULE_TO_PHASE[target_rule]
        phase_rule_list = PHASE_RULES[entered_phase]
        start_idx = phase_rule_list.index(target_rule)
        rules_to_check = phase_rule_list[start_idx:]
    else:
        raise ValueError(f"Cannot select White moves from memory state: {memory}")

    # Evaluate rules in order within `entered_phase`.
    for rule in rules_to_check:
        if rule == "1.1":
            if geom.valid_quarter_cage is not None:
                prior_issues.append(
                    Diagnostic(
                        code="INVARIANT_ANOMALY",
                        rule="1.1",
                        message=(
                            "Rule 1.1 reached when a valid quarter cage already exists "
                            "(via rule referral bypassing Phase 1 entry)."
                        ),
                    )
                )
            moves: list[chess.Move] = []
            for m in _queen_legal_moves(board, geom.wq):
                dst = m.to_square
                if not (is_guarded_by_wk(dst, geom.wk) or not is_attacked_by_bk(dst, geom.bk)):
                    continue
                post_cages = find_quarter_cages(geom.wk, dst, geom.bk)
                if len(post_cages) == 1 and post_cages[0].valid:
                    moves.append(m)
            if moves:
                return _finalize_rule_result(
                    board, memory, entered_phase, "1.1", moves, geom.valid_quarter_cage, prior_issues
                )
            # Existence condition in 1.1 is false -> continue to 1.2.
            continue

        if rule == "1.2":
            cond = (geom.wq not in CORNERS) and (
                not is_on_king_free_edge_line(geom.wq, geom.king_free_edge_lines)
            )
            if not cond:
                continue
            moves = [
                m
                for m in _queen_legal_moves(board, geom.wq)
                if is_on_king_free_edge_line(m.to_square, geom.king_free_edge_lines)
                and not is_attacked_by_bk(m.to_square, geom.bk)
            ]
            # Condition held -> finalize (reports INSTRUCTION_GAP if 0 moves; never silently falls through).
            return _finalize_rule_result(
                board, memory, entered_phase, "1.2", moves, geom.valid_quarter_cage, prior_issues
            )

        if rule == "1.3":
            moves = [
                m
                for m in _queen_legal_moves(board, geom.wq)
                if (m.to_square in CORNERS and board.piece_at(m.to_square) is None)
                and not is_attacked_by_bk(m.to_square, geom.bk)
            ]
            return _finalize_rule_result(
                board, memory, entered_phase, "1.3", moves, geom.valid_quarter_cage, prior_issues
            )

        if rule == "2.1":
            vc = geom.valid_quarter_cage
            if vc is None:
                prior_issues.append(
                    Diagnostic(
                        code="INSTRUCTION_GAP",
                        rule="2.1",
                        message="Rule 2.1 reached without an existing valid quarter cage.",
                    )
                )
                return _make_gap_result(board, memory, entered_phase, "2.1", prior_issues)
            moves, min_size = _phase2_shrink_candidates(board, geom, vc)
            if min_size is not None and min_size >= vc.size:
                prior_issues.append(
                    Diagnostic(
                        code="INSTRUCTION_GAP",
                        rule="2.1",
                        message=(
                            f"Rule 2.1 minimum valid quarter cage size ({min_size}) is not "
                            f"strictly smaller than current cage size ({vc.size})."
                        ),
                    )
                )
                return _make_gap_result(board, memory, entered_phase, "2.1", prior_issues)
            return _finalize_rule_result(
                board, memory, entered_phase, "2.1", moves, vc, prior_issues
            )

        if rule == "3.1":
            if geom.bk not in CORNERS:
                continue
            locks = LOCK_SQUARES_BY_CORNER[geom.bk]
            moves = [
                m for m in _queen_legal_moves(board, geom.wq) if m.to_square in locks
            ]
            return _finalize_rule_result(
                board, memory, entered_phase, "3.1", moves, geom.valid_quarter_cage, prior_issues
            )

        if rule == "3.2":
            if not (chess.square_rank(geom.wq) in (0, 7) and geom.knight_distance):
                continue
            qf = chess.square_file(geom.wq)
            moves = [
                m
                for m in _queen_legal_moves(board, geom.wq)
                if chess.square_file(m.to_square) == qf and is_knight_move(m.to_square, geom.bk)
            ]
            return _finalize_rule_result(
                board, memory, entered_phase, "3.2", moves, geom.valid_quarter_cage, prior_issues
            )

        if rule == "3.3":
            if not (chess.square_file(geom.wq) in (0, 7) and geom.knight_distance):
                continue
            qr = chess.square_rank(geom.wq)
            moves = [
                m
                for m in _queen_legal_moves(board, geom.wq)
                if chess.square_rank(m.to_square) == qr and is_knight_move(m.to_square, geom.bk)
            ]
            return _finalize_rule_result(
                board, memory, entered_phase, "3.3", moves, geom.valid_quarter_cage, prior_issues
            )

        if rule == "3.4":
            vc = geom.valid_quarter_cage
            if vc is None:
                prior_issues.append(
                    Diagnostic(
                        code="INSTRUCTION_GAP",
                        rule="3.4",
                        message=(
                            "Rule 3.4 requires 'keeping a valid quarter cage with the same "
                            "quarter cage corner', but no valid quarter cage exists."
                        ),
                    )
                )
                return _make_gap_result(board, memory, entered_phase, "3.4", prior_issues)
            if geom.knight_distance:
                continue
            moves = []
            for m in _queen_legal_moves(board, geom.wq):
                dst = m.to_square
                if not is_knight_move(dst, geom.bk):
                    continue
                post_cages = find_quarter_cages(geom.wk, dst, geom.bk)
                if len(post_cages) == 1 and post_cages[0].valid and post_cages[0].corner == vc.corner:
                    moves.append(m)
            if moves:
                return _finalize_rule_result(
                    board, memory, entered_phase, "3.4", moves, vc, prior_issues
                )
            continue

        if rule == "3.5":
            vc = geom.valid_quarter_cage
            if vc is None:
                prior_issues.append(
                    Diagnostic(
                        code="INSTRUCTION_GAP",
                        rule="3.5",
                        message=(
                            "Rule 3.5 requires 'keeping a valid quarter cage with the same "
                            "quarter cage corner', but no valid quarter cage exists."
                        ),
                    )
                )
                return _make_gap_result(board, memory, entered_phase, "3.5", prior_issues)
            if not geom.knight_distance:
                continue
            moves = []
            for m in _queen_legal_moves(board, geom.wq):
                dst = m.to_square
                if dst == geom.wq or not is_knight_move(dst, geom.bk):
                    continue
                post_cages = find_quarter_cages(geom.wk, dst, geom.bk)
                if len(post_cages) == 1 and post_cages[0].valid and post_cages[0].corner == vc.corner:
                    moves.append(m)
            if moves:
                return _finalize_rule_result(
                    board, memory, entered_phase, "3.5", moves, vc, prior_issues
                )
            continue

        if rule == "3.6":
            vc = geom.valid_quarter_cage
            if vc is None:
                prior_issues.append(
                    Diagnostic(
                        code="INSTRUCTION_GAP",
                        rule="3.6",
                        message=(
                            "Rule 3.6 requires moving our king 'outside the valid quarter cage', "
                            "but no valid quarter cage exists."
                        ),
                    )
                )
                return _make_gap_result(board, memory, entered_phase, "3.6", prior_issues)
            moves = [
                m for m in _king_legal_moves(board, geom.wk) if not vc.contains(m.to_square)
            ]
            return _finalize_rule_result(
                board, memory, entered_phase, "3.6", moves, vc, prior_issues
            )

        if rule == "4.1":
            tc = geom.target_cage
            if tc is None:
                prior_issues.append(
                    Diagnostic(
                        code="INSTRUCTION_GAP",
                        rule="4.1",
                        message=(
                            "Phase 4 preamble / Rule 4.1 requires the target cage, "
                            "but no target cage is present."
                        ),
                    )
                )
                return _make_gap_result(board, memory, entered_phase, "4.1", prior_issues)
            squares, err = lookup_finishing_squares(tc)
            if err is not None or squares is None:
                prior_issues.append(
                    Diagnostic(
                        code="INSTRUCTION_GAP",
                        rule="4.1",
                        message=f"Finishing square lookup failed: {err}",
                    )
                )
                return _make_gap_result(board, memory, entered_phase, "4.1", prior_issues)
            support_sq, _ = squares
            if geom.wk == support_sq:
                continue

            wf, wr = chess.square_file(geom.wk), chess.square_rank(geom.wk)
            sf, sr = chess.square_file(support_sq), chess.square_rank(support_sq)
            df, dr = _sign(sf - wf), _sign(sr - wr)
            legal_king_by_dst = {m.to_square: m for m in _king_legal_moves(board, geom.wk)}
            moves = []
            if wf == sf or wr == sr:
                target_sq = chess.square(wf + df, wr + dr)
                if not tc.contains(target_sq) and target_sq in legal_king_by_dst:
                    moves.append(legal_king_by_dst[target_sq])
            else:
                diag_sq = chess.square(wf + df, wr + dr)
                if not tc.contains(diag_sq):
                    if diag_sq in legal_king_by_dst:
                        moves.append(legal_king_by_dst[diag_sq])
                else:
                    # Fallback: straight step towards support_sq along rank or file,
                    # staying outside the valid quarter cage. Return ALL qualifying legal moves.
                    for cand_sq in (chess.square(wf + df, wr), chess.square(wf, wr + dr)):
                        if not tc.contains(cand_sq) and cand_sq in legal_king_by_dst:
                            moves.append(legal_king_by_dst[cand_sq])
            moves.sort(key=lambda m: m.uci())
            return _finalize_rule_result(
                board, memory, entered_phase, "4.1", moves, tc, prior_issues
            )

        if rule == "4.2":
            tc = geom.target_cage
            if tc is None:
                prior_issues.append(
                    Diagnostic(
                        code="INSTRUCTION_GAP",
                        rule="4.2",
                        message=(
                            "Phase 4 preamble / Rule 4.2 requires the target cage, "
                            "but no target cage is present."
                        ),
                    )
                )
                return _make_gap_result(board, memory, entered_phase, "4.2", prior_issues)
            squares, err = lookup_finishing_squares(tc)
            if err is not None or squares is None:
                prior_issues.append(
                    Diagnostic(
                        code="INSTRUCTION_GAP",
                        rule="4.2",
                        message=f"Finishing square lookup failed: {err}",
                    )
                )
                return _make_gap_result(board, memory, entered_phase, "4.2", prior_issues)
            _, mating_sq = squares
            moves = [
                m for m in _queen_legal_moves(board, geom.wq) if m.to_square == mating_sq
            ]
            return _finalize_rule_result(
                board, memory, entered_phase, "4.2", moves, tc, prior_issues
            )

    prior_issues.append(
        Diagnostic(
            code="INSTRUCTION_GAP",
            rule=None,
            message=f"Exhausted rules {rules_to_check} in phase {entered_phase} with no candidate.",
        )
    )
    return _make_gap_result(board, memory, entered_phase, None, prior_issues)


def next_memory_after_black(
    board_after_black: chess.Board, candidate: MoveCandidate
) -> MethodMemory:
    """Resolve the exact successor `MethodMemory` after Black's concrete reply."""
    mem = candidate.successor_memory
    if mem.kind != "after_black_1.2":
        return mem
    if len(board_after_black.pieces(chess.QUEEN, chess.WHITE)) != 1:
        return MethodMemory("error_terminal", "1.2:queen_captured")
    geom = analyze_position(board_after_black)
    if geom.valid_quarter_cage is not None:
        return MethodMemory("phase", "2")
    return MethodMemory("rule", "1.1")


def _parse_memory_arg(spec: str) -> MethodMemory:
    if spec.startswith("phase:"):
        return MethodMemory("phase", spec.split(":", 1)[1])
    if spec.startswith("rule:"):
        return MethodMemory("rule", spec.split(":", 1)[1])
    raise ValueError(f"Expected 'phase:<1-4>' or 'rule:<id>', got {spec!r}")


if __name__ == "__main__":
    import argparse
    import sys

    parser = argparse.ArgumentParser(
        description="Run the literal KQK Knight Follow selector on a single FEN."
    )
    parser.add_argument("fen", help="FEN string (White to move, KQ vs K).")
    parser.add_argument(
        "--memory",
        default="phase:1",
        help="Input method memory: 'phase:1'..'phase:4' or 'rule:1.1'..'rule:4.2' (default: phase:1).",
    )
    args = parser.parse_args()
    b = chess.Board(args.fen)
    res = select_moves(b, _parse_memory_arg(args.memory))
    print(f"FEN: {res.fen}")
    print(f"Input memory: {res.input_memory.label()}")
    print(f"Entered phase: {res.entered_phase} | Selecting rule: {res.selecting_rule}"
          f"{' (*)' if res.rule_marked_unique else ''} | Status: {res.status}")
    print(f"Candidates ({len(res.candidates)}):")
    for c in res.candidates:
        mems = ", ".join(m.label() for m in c.distinct_post_black_memories)
        flag = f" [ISSUES: {len(c.issues)}]" if c.issues else ""
        print(f"  {c.san:<6} ({c.uci}) -> {c.continuation_spec} | next: [{mems}]{flag}")
    print(
        "Distinct successor memories: "
        + ", ".join(m.label() for m in res.distinct_successor_memories)
    )
    if res.issues:
        print("Issues:")
        for iss in res.issues:
            loc = f" move={iss.move_uci}" if iss.move_uci else ""
            rep = f" reply={iss.black_reply_uci}" if iss.black_reply_uci else ""
            print(f"  [{iss.code}] rule={iss.rule}{loc}{rep}: {iss.message}")
        sys.exit(2)
