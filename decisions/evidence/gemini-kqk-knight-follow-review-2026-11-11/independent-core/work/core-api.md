# `/review/core.py` API Reference & Uncertainties

## 1. Constants & Table Data
- `CORNERS: tuple[chess.Square, ...] = (chess.A8, chess.H8, chess.A1, chess.H1)`
- `FINISHING_TABLE: tuple[FinishingRow, ...]` (8 rows mapping `(corner, cage_lock_square)` to `(support_mating_square, mating_square)`)
- `CAGE_LOCK_SQUARES_BY_CORNER: dict[chess.Square, tuple[chess.Square, chess.Square]]`
- `FINISHING_ROW_BY_CORNER_AND_LOCK: dict[tuple[chess.Square, chess.Square], FinishingRow]`
- `EDGE_LINES: tuple[EdgeLine, ...]` (`rank_1`, `rank_8`, `file_a`, `file_h`)

## 2. Data Types & Exceptions
- `@dataclass(frozen=True) class FinishingRow(corner, cage_lock_square, support_mating_square, mating_square)`
- `class EdgeLineId(str, Enum)`: `RANK_1`, `RANK_8`, `FILE_A`, `FILE_H`
- `@dataclass(frozen=True) class EdgeLine(line_id: EdgeLineId, squares: frozenset[chess.Square])`
- `class GapKind(str, Enum)`: `INSTRUCTION_GAP`, `CONTINUATION_MISMATCH`, `STAR_UNIQUENESS_VIOLATION`, `AMBIGUOUS_DEFINITION`, `INVALID_POSITION`
- `@dataclass(frozen=True) class GapReport(kind, fen, phase, rule_id, message, quotation=None)`
- `class InstructionGapError(RuntimeError)`: `.report: GapReport`
- `@dataclass(frozen=True) class KQKSquares(white_king, white_queen, black_king)`
- `@dataclass(frozen=True) class QuarterCage(corner, queen_square, min_file, max_file, min_rank, max_rank, squares)`
  - Properties: `width`, `height`, `size`, `is_valid`, `is_invalid`, `is_one_rank`, `is_one_file`, `is_one_line`, `is_final`
- `class ContinuationKind(str, Enum)`: `FINISHED_MATE`, `PROCEED_PHASE`, `CONTINUE_RULE`, `CONDITIONAL_VALID_CAGE_AFTER_BLACK`
- `@dataclass(frozen=True) class Continuation(kind, target_phase=None, target_rule=None, fallback_rule=None, requires_black_move=True, authorizes_mate_termination=False, description="")`
- `class ResumeMode(str, Enum)`: `START`, `PROCEED_PHASE`, `CONTINUE_RULE`, `FINISHED`
- `@dataclass(frozen=True) class MethodState(mode=ResumeMode.START, target_phase=1, target_rule=None, last_rule_id=None)`
  - `MethodState.initial() -> MethodState`
- `@dataclass(frozen=True) class CandidateMove(move, san, uci, phase, rule_id, continuation, post_fen, post_cage, delivers_mate, delivers_stalemate, has_legal_black_reply, continuation_mismatch=None)`
- `@dataclass(frozen=True) class SelectionResult(fen, entered_phase, phase, rule_id, is_star_rule, candidates=(), gaps=(), skipped_to_phase=None, entry_reason="")`
  - Properties: `star_violation -> bool`, `has_continuation_mismatch -> bool`

## 3. Function Signatures

### Geometry & Definitions (`## The words`)
- `get_kqk_squares(board: chess.Board) -> KQKSquares`
- `is_guarded_by_our_king(board: chess.Board, square: chess.Square) -> bool`
- `is_attacked_by_black_king(board: chess.Board, square: chess.Square) -> bool`
- `is_queen_target_safe_or_guarded(board: chess.Board, square: chess.Square) -> bool`
- `is_corner(square: chess.Square) -> bool`
- `is_free_corner(board: chess.Board, square: chess.Square) -> bool`
- `get_free_corners(board: chess.Board) -> tuple[chess.Square, ...]`
- `is_knight_distance(sq1: chess.Square, sq2: chess.Square) -> bool`
- `is_queen_at_knight_distance(board: chess.Board) -> bool`
- `is_on_edge_rank(square: chess.Square) -> bool`
- `is_on_edge_file(square: chess.Square) -> bool`
- `is_empty_edge_line(board: chess.Board, edge_line: EdgeLine) -> bool`
- `get_empty_edge_lines(board: chess.Board) -> tuple[EdgeLine, ...]`
- `is_on_empty_edge_line(board: chess.Board, square: chess.Square) -> bool`
- `get_empty_edge_line_squares(board: chess.Board) -> frozenset[chess.Square]`
- `rectangular_block(sq1: chess.Square, sq2: chess.Square) -> frozenset[chess.Square]`
- `get_quarter_cage_for_corner(board: chess.Board, corner: chess.Square) -> Optional[QuarterCage]`
- `get_quarter_cages(board: chess.Board) -> tuple[QuarterCage, ...]`
- `get_quarter_cage(board: chess.Board) -> Optional[QuarterCage]`
- `get_valid_quarter_cage(board: chess.Board) -> Optional[QuarterCage]`
- `get_final_cage(board: chess.Board) -> Optional[QuarterCage]`
- `has_quarter_cage(board: chess.Board) -> bool`
- `has_valid_quarter_cage(board: chess.Board) -> bool`
- `has_invalid_quarter_cage(board: chess.Board) -> bool`
- `has_final_cage(board: chess.Board) -> bool`
- `get_one_line_cage_lock_squares(cage: QuarterCage) -> tuple[chess.Square, ...]`
- `get_finishing_row_for_one_line_cage(cage: QuarterCage, fen: str = "") -> FinishingRow`
- `get_finishing_row_for_final_cage(cage: QuarterCage, fen: str = "") -> FinishingRow`

### Continuations & Phase 1–2 Selectors
- `resolve_continuation_after_black_move(continuation: Continuation, board_after_black: chess.Board, selecting_rule_id: Optional[str] = None) -> MethodState`
- `phase1_entry_condition(board: chess.Board) -> bool`
- `rule_1_1_candidates(board: chess.Board) -> tuple[CandidateMove, ...]`
- `rule_1_2_candidates(board: chess.Board) -> tuple[CandidateMove, ...]`
- `rule_1_3_candidates(board: chess.Board) -> tuple[CandidateMove, ...]`
- `select_phase1(board: chess.Board, start_rule: str = "1.1", check_entry: bool = True) -> SelectionResult`
- `phase2_entry_condition(board: chess.Board) -> bool`
- `rule_2_1_candidates(board: chess.Board) -> tuple[CandidateMove, ...]`
- `select_phase2(board: chess.Board, start_rule: str = "2.1", check_entry: bool = True) -> SelectionResult`
- `select_phases_one_and_two(board: chess.Board, state: Optional[MethodState] = None) -> SelectionResult`

## 4. Recorded Uncertainties & Gap Markers
1. **King-guard asymmetry in `1.2`**: Rules `1.1` and `2.1` permit queen moves to *"a square guarded by our king or a square not attacked by the black king/Black"*, whereas `1.2` requires *"a square not attacked by the black king"*. `rule_1_2_candidates` implements the literal text without adding a king-guard exception.
2. **Missing termination clauses in `1.2` and `1.3` (DEEP RED check)**: Only `1.1` and `2.1` state *"if this move produces mate, we are finished"*. Any candidate move in `1.2` or `1.3` that leaves Black with no legal move (mate or stalemate), or any move in `1.1` or `2.1` that leaves stalemate, is preserved and flagged on `CandidateMove.continuation_mismatch` (`GapKind.CONTINUATION_MISMATCH`).
3. **$2\times 2$ one-line quarter cage overlap**: A $2\times 2$ valid quarter cage has both `height == 2` (`is_one_rank`) and `width == 2` (`is_one_file`), yielding two cage lock squares in `get_one_line_cage_lock_squares`; `get_finishing_row_for_one_line_cage` raises `InstructionGapError` (`GapKind.AMBIGUOUS_DEFINITION`) if queried on a $2\times 2$ cage, whereas `get_finishing_row_for_final_cage` is always unambiguous ($2\times 4$ or $4\times 2$).
4. **Rule exhaustion**: If Phase 1 or Phase 2 is entered (or continued into via `continue with`) and no rule supplies a candidate, `select_phase1` / `select_phase2` returns a `GapReport` (`GapKind.INSTRUCTION_GAP`) rather than inventing a fallback.
