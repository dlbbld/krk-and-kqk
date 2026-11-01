# KRK Half-Board Method Selector: API Specification

**Module:** `selector.py`  
**Dependencies:** `chess` (standard `python-chess` mechanics library, version 1.11.2)  
**Author:** Independent Reviewer Implementation  
**Specification Basis:** `instructions.md` and frozen `reading.md`

---

## 1. Overview and Core Design Principles

The `selector.py` module is an independent, literal implementation of the KRK Half-Board ending playing instructions. It implements:
- Literal evaluation of all supplied conditions and definitions.
- Strict ordered scanning of rules within the current phase.
- Exact generation of complete candidate sets, including ties and multi-branch choices (e.g., Rule 1.1 minimal depth union, initial Phase 2 direction selection when both cages exist).
- Strict non-invention: Missing rules (such as `2.R0` and `2.F0`), undefined conditions (such as the King approach square when depth > 1), or deadlocks raise or return an explicit `InstructionGapError` naming the rule. No fallback, heuristic, engine search, or automatic transition is invented.

---

## 2. Data Structures and Memory Model

### 2.1 `MethodState`
```python
@dataclass(frozen=True)
class MethodState:
    phase: int                               # Current active phase: 1 or 2
    direction: Optional[str] = None          # "rank" or "file" (Phase 2 memory)
    next_rule: Optional[str] = None          # First rule to scan in phase (e.g. "1.1", "2.R1")
    proceed_to_phase: Optional[int] = None   # Pending phase transition after Black's reply
```

#### Memory Semantics:
1. **`phase`**: Either `1` or `2`. Phases go forward only. Once left or skipped, a phase is never re-entered.
2. **`direction`**: Set upon the first move in Phase 2 (`"rank"` or `"file"`). Per instructions line 153 (`"Keep the chosen rank or file play"`), this value is permanently retained across all subsequent turns in Phase 2.
3. **`next_rule`**: When an instruction continuation names a rule (e.g., `"- Then after any Black move, continue with 1.1"` or `"- Then after any Black move, continue with 2.R1"`), `next_rule` is set to that rule string. On the subsequent turn, rule evaluation starts directly at that rule without rechecking phase entry conditions or preceding rules in the phase.
4. **`proceed_to_phase`**: When an instruction specifies a phase transition (e.g., Rule 1.1: `"Then after any Black move, proceed to phase two"`), the transition is marked pending. After Black's reply, the entry condition for Phase 2 (`"there is a half cage"`) is validated.

---

### 2.2 `Candidate`
```python
@dataclass(frozen=True)
class Candidate:
    move: chess.Move                         # Legal chess move
    rule: str                                # Selecting rule (e.g., "1.1", "2.R1", "2.R4")
    next_state: MethodState                  # Remembered state for subsequent turn
    is_terminal: bool = False                # True if move is checkmate (e.g., 2.R4 on rank 1/8)
    comment: str = ""                        # Optional diagnostic annotation
```

Every permitted move returned by the selector is packaged into a `Candidate` instance explicitly tagged with the rule that generated it and the resulting continuation state.

---

### 2.3 `CandidateResult`
```python
@dataclass
class CandidateResult:
    candidates: List[Candidate] = field(default_factory=list)
    selected_rule: Optional[str] = None
    gap: Optional[str] = None
```
Used by `get_candidates()` to provide a safe, non-exception container for batch analysis.

---

### 2.4 `InstructionGapError`
```python
class InstructionGapError(Exception):
    def __init__(self, rule: str, message: str, fen: str = ""):
        super().__init__(f"Instruction Gap in rule {rule}: {message} [FEN: {fen}]")
        self.rule = rule
        self.message = message
        self.fen = fen
```
Raised by `select_candidates()` whenever:
- A required rule is missing from the specification (e.g., promised `2.R0` / `2.F0`).
- A geometric term is undefined in the current position (e.g., King approach square when depth > 1).
- A phase's rules are exhausted without supplying any candidate move.
- A required phase entry condition fails after a phase transition instruction.

---

## 3. Public Entry Points

### 3.1 `initialize_state(board: chess.Board) -> MethodState`
Determines the initial phase according to the instructions:
- Checks Phase 1 entry condition: `"there is no half cage"`. If satisfied, returns `MethodState(phase=1, next_rule="1.0")`.
- If a half cage already exists, Phase 1 is skipped, and Phase 2 entry condition (`"there is a half cage"`) is checked. Returns `MethodState(phase=2, direction=None, next_rule=None)`.

### 3.2 `select_candidates(board: chess.Board, state: Optional[MethodState] = None) -> List[Candidate]`
The primary candidate generation function.
- **Parameters:**
  - `board`: A `chess.Board` with White to move.
  - `state`: The current `MethodState`. If `None`, calls `initialize_state(board)`.
- **Returns:** A `list` of all `Candidate` objects permitted by the selecting rule.
  - If a rule allows a choice (e.g., 1.1 or Phase 2 direction selection when both cages exist), all tied/permitted moves are returned.
  - If marked `(*)`, exactly one candidate is expected.
- **Exceptions:** Raises `InstructionGapError` if any specification gap or undefined condition is encountered.

### 3.3 `get_candidates(board: chess.Board, state: Optional[MethodState] = None) -> CandidateResult`
Safe wrapper around `select_candidates()`. Returns a `CandidateResult` object with `gap` populated instead of raising an unhandled exception.

### 3.4 `advance_after_move(board_before: chess.Board, candidate: Candidate, black_move: Optional[chess.Move] = None) -> MethodState`
Calculates the updated `MethodState` after White makes `candidate.move` and Black plays `black_move`.
- Handles pending phase transitions (e.g., verifying half cage existence upon entering Phase 2 after Black's reply to 1.1).
- Preserves persistent Phase 2 `direction`.
- Preserves terminal states.

---

## 4. Geometric & Helper Functions

The module provides standalone, pure-functional geometric definitions strictly implementing lines 10–60 of `instructions.md`:
- `is_rank_cage(board) -> bool`
- `rank_cage_depth(board) -> Optional[int]`
- `is_file_cage(board) -> bool`
- `file_cage_depth(board) -> Optional[int]`
- `has_half_cage(board) -> bool`
- `is_empty_edge_line(board, line_type, index) -> bool`
- `is_rook_on_empty_edge_line(board) -> bool`
- `king_approach_square(board, direction) -> Optional[chess.Square]`
- `step_king_towards(wk_sq, target_sq) -> chess.Square`
- `farthest_edge_file(f_b) -> int`
- `farthest_edge_rank(r_b) -> int`
