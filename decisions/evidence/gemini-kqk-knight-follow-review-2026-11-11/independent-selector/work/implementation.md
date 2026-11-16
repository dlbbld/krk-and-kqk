# `/review/selector.py` Implementation Notes

## Files Read
- `/review/instructions.md`
- `/review/core-api.md`
- `/review/phase_three.py`
- `/review/core.py`

## API Signatures (`/review/selector.py`)

### Phase 4 (`### Phase four: mate`)
- `RULE_4_1_QUOTE: str`
- `RULE_4_2_QUOTE: str`
- `RULE_QUOTES: dict[str, str]`
- `PHASE_4_RULES: tuple[tuple[str, bool, Callable[[chess.Board], tuple[core.CandidateMove, ...]]], ...]`
- `phase4_entry_condition(board: chess.Board) -> bool` (alias `phase_four_entry_condition`)
- `rule_4_1_candidates(board: chess.Board) -> tuple[core.CandidateMove, ...]`
- `rule_4_2_candidates(board: chess.Board) -> tuple[core.CandidateMove, ...]`
- `select_phase4(board: chess.Board, start_rule: str = "4.1", check_entry: bool = True) -> core.SelectionResult` (alias `select_phase_four`)

### Complete Selector (Phases 1–4)
- `select_move(board: chess.Board, state: Optional[core.MethodState] = None) -> core.SelectionResult` (aliases `select`, `select_all_phases`, `select_candidates`, `dispatch_selector`)

### Advancement After Legal Black Replies
- `@dataclass(frozen=True) class BlackReplyTransition(candidate, black_move, black_san, black_uci, post_black_fen, next_state, next_selection=None, gaps=())` (alias `BlackReplyAdvancement`)
- `@dataclass(frozen=True) class CandidateAdvancement(candidate, terminal_state=None, replies=(), gaps=())`
- `@dataclass(frozen=True) class TurnAdvancement(state, selection, candidate_advancements=(), gaps=())` (alias `SelectorAdvancement`)
- `advance_state_after_black_reply(candidate: core.CandidateMove, black_move: chess.Move, post_white_board: Optional[chess.Board] = None) -> tuple[chess.Board, core.MethodState]`
- `advance_after_black_reply(candidate: core.CandidateMove, black_move: chess.Move, post_white_board: Optional[chess.Board] = None, select_next: bool = True) -> BlackReplyTransition`
- `advance_candidate_after_black_replies(candidate: core.CandidateMove, select_next: bool = True) -> CandidateAdvancement`
- `advance_selection_after_black_replies(selection: core.SelectionResult, state: Optional[core.MethodState] = None, select_next: bool = True) -> TurnAdvancement`
- `select_and_advance(board: chess.Board, state: Optional[core.MethodState] = None, select_next: bool = True) -> TurnAdvancement`
