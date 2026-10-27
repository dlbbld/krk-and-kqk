# Stage 2 Measurement Plan: KQK Half-Board Frozen Implementation

## 1. Frozen First-Stage Inputs and Implementation Hashes

The first-reading stage is frozen in Git commit `c52a48e88e4461609b2728f75158ed02f9b3d063`. All first-stage files remain unmodified:

| File | SHA-256 | Role |
|---|---|---|
| `/work/prompt.md` | `5f8b5d6c30b48cf708a25650747b2b377006f1d240e34a0e3592e494bf414b13` | Review protocol and stage instructions |
| `/work/instructions.md` | `b0b1a7c04471d9d6c1506b3c00ef9e99397f16d672ca369e5ca77bc5cc8a4794` | KQK half-board playing method text |
| `/work/reading.md` | `84976f25f3de715fa9ca10bff8cf614fe0fa762ea49db7270572991652c7e96f` | Frozen first-stage interpretation & uncertainty findings |
| `/work/selector.py` | `f69baca76716a4e1b789ac5fec901433ab6ba5a055955c06f921b081878e5e90` | Frozen independent method selector |

The generic measurement harness (`/work/measurement/harness.py`) imports `/work/selector.py` directly without modifying `/work/selector.py` or overriding any rule interpretation.

---

## 2. Independent Derivation of Legal Starting Positions (`144,508`)

`enumerate_legal_kqk_starts()` in `/work/measurement/harness.py` independently enumerates all ordered triples of distinct squares `(bk, wk, wq)` on the 64-square board with White to move, half-move clock `0`, no castling rights, and no en-passant square:

1. **Ordered triples of distinct squares:** $64 \times 63 \times 62 = 249,984$.
2. **Excluded due to adjacent kings** ($\max(|f_{bk}-f_{wk}|, |r_{bk}-r_{wk}|) \le 1$): $26,040$ triples.
   - 4 corner `bk` squares $\times 3$ adjacent `wk` squares $\times 62 = 744$
   - 24 non-corner edge `bk` squares $\times 5$ adjacent `wk` squares $\times 62 = 7,440$
   - 36 interior `bk` squares $\times 8$ adjacent `wk` squares $\times 62 = 17,856$
   - Total adjacent-king triples: $744 + 7,440 + 17,856 = 26,040$.
3. **Excluded because Black's king is already in check on White's turn** (non-adjacent kings, `board.is_valid() == False`, i.e., `wq` attacks `bk` along a rank, file, or diagonal without `wk` interposed): $79,436$ triples.
4. **Total legal KQK White-to-move starting positions:**
   $$249,984 - 26,040 - 79,436 = 144,508.$$

Every accepted triple is verified with `chess.Board.is_valid()`. Verified output is saved in `/work/measurement/count_starts_output.json`.

---

## 3. Exhaustive Traversal & Verification Design (`/work/measurement/harness.py`)

### 3.1 Universal Quantification Over Permitted White Choices and Legal Black Replies
For each legal starting position $s_0 = (\text{bk}_0, \text{wk}_0, \text{wq}_0)$ with initial method memory `MethodMemory()` (`phase=None, transition="start", next_rule=None, starting_corner=None, play_direction=None`):
- At every White turn, `selector.select_candidates(board, memory)` returns all permitted candidate moves (`res.candidates`), rule evaluation traces (`res.rule_traces`), and diagnostic flags (`instruction_gap`, `single_move_violation`, `continuation_mismatch_detected`).
- **Every** permitted candidate move in `res.candidates` is explored. A starting position succeeds if and only if **every** permitted White candidate move and **every** legal Black reply leads to checkmate within 50 White moves without any failure mode. A failing candidate choice is never masked by a sibling winning candidate choice.
- For every successful starting position $s_0$, $L(s_0)$ is the maximum number of White moves to checkmate across all permitted White choices and all legal Black replies from $s_0$. Both the successful-cohort statistics and all-starts statistics are reported explicitly with their denominators.

### 3.2 Failure Modes vs. Method-Text Compliance Categories
1. **Chess / Method Traversal Failures** (cause `succeeded = False` for the starting position):
   - `instruction_gap`: `res.instruction_gap` is `True` or `res.candidates` is empty (`0` legal candidate moves).
   - `illegal_candidate`: selector returned a move not in `board.legal_moves`.
   - `stalemate`: White's move or Black's reply produces stalemate.
   - `queen_lost`: Black's legal reply captures White's queen (`len(board.pieces(chess.QUEEN, chess.WHITE)) == 0`).
   - `insufficient_material_or_other_draw`: any other non-checkmate game termination.
   - `threefold_repetition`: any board position `(bk, wk, wq, turn)` occurs for the **3rd time** along the game path (checked on **both** White's turn and Black's turn, across identical or distinct `MethodMemory` states).
   - `cycle_in_state`: an exact `(bk, wk, wq, WHITE, effective_memory)` state recurs on the active game path.
   - `fifty_move_limit`: 50 White moves (100 plies) are completed without checkmate.
2. **2-Fold Board Occurrence Tracking (Informational, Not a Failure by Itself):**
   - `twofold_board_occurrence`: recorded whenever any board position `(bk, wk, wq, turn)` occurs a **2nd time** along a line (on White's turn or Black's turn), even if the line subsequently checkmates without a 3rd occurrence.
3. **Method-Text Compliance Audits (Tracked Separately from Chess Checkmate):**
   - **DEEP RED Continuation Mismatch (`continuation_mismatch`):** a selected rule specifies a non-terminal continuation (e.g., `"Then after any Black move, continue with ..."` or `"proceed to phase two"`) without authorizing checkmate at that step, but White's move immediately delivers checkmate.
   - **Starred `(*)` Single-Move Claim Violation (`single_move_violation`):**
     - `single_move_violation_multiple_moves`: a starred rule (`ZA1`, `ZA2`, `ZB1`–`ZB4`, `ZB6`, `FR2`–`FR6`, `FF2`–`FF6`) selects `> 1` legal candidate moves.
     - `single_move_violation_zero_moves`: a starred rule's condition holds (`status == "true_condition_no_legal_move"`) when reached, supplying `0` legal candidate moves.
   - **Instruction Gaps (`instruction_gap`):** tracked overall and by rule/phase label.

### 3.3 Clean-Subtree Fast Path and Exact Path-History Fallback
Because the same `(bk, wk, wq, effective_memory)` post-start state is reached from many starting positions, `MeasurementEngine` caches:
1. `selector.select_candidates(board, effective_memory)` results keyed by `(bk, wk, wq, effective_memory)`.
2. A `SubtreeSummary` for `(bk, wk, wq, effective_memory)` (bounded by `depth < max_white_moves`), which is marked `clean_success = True` **if and only if**:
   - Every branch in the subtree ends in checkmate within `max_white_moves` with zero failures, zero instruction gaps, zero `(*)` violations, zero DEEP RED continuation mismatches, and **zero internal 2-fold board repetitions** (`w_pos` and `b_pos` are disjoint from all descendant `reachable_board_positions`).
   - During `evaluate_start`, a `SubtreeSummary` is reused at a node **only if** `sub.clean_success` is `True`, `white_moves_done + sub.max_white_moves <= 50`, and `sub.reachable_board_positions` is completely **disjoint** from the current ancestor path's `board_counts.keys()`.
   - Whenever any ancestor board position could repeat inside the subtree, or any anomaly/repetition/mismatch/violation exists inside the subtree, `dfs_white` traces the exact path step-by-step with full `board_counts` and `board_occ_memories` on both White's and Black's turns.

---

## 4. Synthetic Controls (`/work/measurement/controls.py`)

Eight synthetic controls were executed via `python3 /work/measurement/controls.py` (output saved in `/work/measurement/controls_output.json`; earlier iterations preserved in `/work/measurement/controls_v1.py`, `/work/measurement/controls_v1_error.txt`, `/work/measurement/controls_v2.py`, `/work/measurement/controls_v2_output.json`, and `/work/measurement/harness_v1.py`):

1. `control_1_universal_success`: Verifies a 1-move checkmate (`Qb7#`) is recorded as `succeeded=True, longest_mating_moves=1`.
2. `control_2_failing_choice_not_masked`: Selector returns two tied candidates (`Qb7#` checkmate and `Qc7` stalemate). Verifies `succeeded=False` and `failure_types=["stalemate"]` (winning choice does not mask failing choice).
3. `control_3_twofold_white_distinct_states_not_threefold`: Forces `BK` between `a8` and `a7` (`WK=c7`, `Q` moving `g6 -> f6 -> g6`) so the starting board `k7/2K5/6Q1/8/8/8/8/8 w - - 0 1` occurs a **2nd time** on White's turn with a **different** `MethodMemory` (`next_rule="FR1"` vs. `"start"`), and then mates on Move 3 (`Qa6#`). Verifies `succeeded=True`, `longest_mating_moves=3`, `has_twofold_board_occurrence=True`, and `failure_types=[]`.
4. `control_4_threefold_across_distinct_method_states`: Advances `MethodMemory.next_rule` on every move (`None -> B1 -> B2 -> B3 -> B4 -> ...`) while oscillating `Q` between `g6` and `f6`. Verifies that claimable 3-fold board repetition is detected on the 3rd board occurrence (`failure_types=["threefold_repetition"]`, `succeeded=False`) even though `(board, turn, memory)` never repeats (`"cycle_in_state"` is absent).
5. `control_4b_black_turn_threefold_first`: Starts at `k7/2K5/7Q/8/8/8/8/8 w - - 0 1` and plays `Qh6-f6`, then oscillates `Qf6-g6-f6` with distinct `MethodMemory` states so the **Black-to-move** board `k7/2K5/5Q2/8/8/8/8/8 b - - 1 1` reaches its **3rd occurrence on Black's turn** (ply 9) before any White-to-move position has occurred 3 times. Verifies `succeeded=False`, `"threefold_repetition"` in `failure_types`, and ` b ` in `threefold_event_fen`.
6. `control_5_state_cycle`: Repeats the exact `(board, turn, MethodMemory)` state and continues to the 3rd board occurrence. Verifies both `"cycle_in_state"` and `"threefold_repetition"` are recorded in `failure_types`.
7. `control_6_deep_red_continuation_mismatch`: Selector plays `Qb7#` under rule `B3` (`"Then after any Black move, continue with B1."`, `explicitly_authorizes_mate_here=False`). Verifies `chess_succeeded=True` while `has_continuation_mismatch=True` and `"B3"` is recorded in `continuation_mismatch_rules`.
8. `control_7_starred_violations_and_instruction_gap`: Tests a starred rule (`ZB4`) returning 2 candidates on Move 1 followed by a starred rule (`ZB6`) with `status="true_condition_no_legal_move"` and `instruction_gap=True` on Move 2. Verifies `has_single_move_violation=True` (`["ZB4", "ZB6"]`), `has_instruction_gap=True`, and `succeeded=False`.

---

## 5. Limited 6-Position Smoke Test (`/work/measurement/smoke_output.json`)

The explicitly limited smoke test (`python3 /work/measurement/harness.py smoke --output-json /work/measurement/smoke_output.json`) evaluated the 5 valid first-stage starting positions plus 1 additional corner start (`6` positions total, `is_full_domain=False`):
- All `6` starting positions succeeded under every permitted candidate choice and legal Black reply (`max_L = 45`, `mean_L = 19.5`, `elapsed_seconds = 5.4238`).
- No full-domain traversal has been started (`full_run_started = false`).

---

## 6. Intended Commands for Control, Smoke, and Full Run

- **Synthetic Controls Command:**
  ```bash
  python3 /work/measurement/controls.py
  ```
- **Legal Starting Position Count Command:**
  ```bash
  python3 /work/measurement/harness.py count-starts
  ```
- **Limited 6-Position Smoke Test Command:**
  ```bash
  python3 /work/measurement/harness.py smoke --output-json /work/measurement/smoke_output.json
  ```
- **Full-Domain Exhaustive Measurement Command (to be executed ONLY when instructed in the next stage):**
  ```bash
  python3 /work/measurement/harness.py full-run --output-json /work/measurement/full_run_summary.json --save-per-start /work/measurement/per_start_results.jsonl
  ```
