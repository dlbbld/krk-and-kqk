# KQK Quarter-Board Selector — API & CLI Run Guide (`/work/kqk.py`)

## 1. Command-Line Usage

### A. Inspect a Position and Method Memory (JSON Output)
Returns the active phase, selecting rule, all permitted candidate moves (including tied moves), rule-by-rule diagnostics distinguishing `condition_false` from `condition_true_no_move`, single-move (`*`) claim checks, DEEP RED continuation mismatch flags, and for every candidate move the exact next `MethodState` after each legal Black reply:

```bash
# Initial start of method (checks phase entry conditions in order from ZERO_A):
python3 /work/kqk.py inspect "k2K4/2Q5/8/8/8/8/8/8 w - - 0 1"

# Continuing at a specific named rule (without rechecking phase entry conditions):
python3 /work/kqk.py inspect "k7/8/2Q5/8/8/8/8/7K w - - 2 2" --mode continue_rule --target-rule R1

# Proceeding to a phase (checking entry condition of target phase and skipping forward if false):
python3 /work/kqk.py inspect "8/8/4k3/8/1Q6/8/8/7K w - - 2 2" --mode proceed_phase --target-phase THREE

# Passing a full MethodState JSON object directly:
python3 /work/kqk.py inspect "1k1K4/8/2Q5/8/8/8/8/8 w - - 2 2" \
  --state-json '{"mode":"continue_rule","target_phase":null,"target_rule":"ZB3","starting_corner":"a8"}'
```

### B. Play Out a Game Trace (JSON Output)
```bash
python3 /work/kqk.py play "8/8/8/3k4/8/8/1Q6/7K w - - 0 1" --white-choice first --black-policy first
```

---

## 2. Python API for Generic Drivers

Import `/work/kqk.py` directly:

```python
import chess
import kqk

board = chess.Board("1k6/8/8/3Q4/8/8/8/7K w - - 0 1")
state = kqk.MethodState(mode="initial")

# 1. Select all permitted candidate moves for White:
result: kqk.SelectionResult = kqk.select_candidates(board, state=state, raise_on_gap=False)
# Set raise_on_gap=True to raise kqk.InstructionGapError on any instruction gap.

print(result.active_phase, result.selecting_rule)
for cand in result.candidates:
    print(cand.uci, cand.san, cand.continuation_description)

# 2. Advance MethodState after a chosen candidate and Black's legal reply:
chosen = result.candidates[0]
board.push(chess.Move.from_uci(chosen.uci))
if not board.is_game_over():
    black_move = next(iter(board.legal_moves))
    board.push(black_move)
next_state: kqk.MethodState = kqk.advance_after_black_move(board, chosen)
```

### Key Types in `kqk.py`
- `MethodState(mode, target_phase, target_rule, starting_corner)`:
  - `mode`: `"initial"` | `"proceed_phase"` | `"continue_rule"` | `"terminated"`
  - `target_phase`: `"ZERO_A"` | `"ZERO_B"` | `"ONE"` | `"TWO"` | `"THREE"` | `"FOUR"` | `"FIVE"` | `None`
  - `target_rule`: `"ZA1"` | `"ZB1"`..`"ZB5"` | `"B1"`..`"B4"` | `"A1"` | `"R1"`..`"R4"` | `"L1"`..`"L3"` | `"M1"`..`"M2"` | `None`
  - `starting_corner`: `"a8"` | `"h8"` | `"a1"` | `"h1"` | `None` (remembered in Phase zero B)
- `SelectionResult`: exposes `active_phase`, `selecting_rule`, `single_move_claimed`, `single_move_violation`, `is_instruction_gap`, `gap_type`, `gap_reason`, `candidates` (`List[CandidateMove]`), `diagnostics` (`List[RuleDiagnostic]`), and `cage_info`.
- `RuleDiagnostic.status`: `"condition_false"` vs. `"condition_true_no_move"` vs. `"supplied_candidates"`.
