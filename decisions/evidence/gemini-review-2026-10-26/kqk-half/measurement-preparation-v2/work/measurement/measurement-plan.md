# Stage 2 Measurement Plan: KQK Half-Board Frozen Implementation (Reporting Follow-Up)

## 1. Frozen First-Stage Inputs and Implementation Hashes

The first-reading stage is frozen in Git commit `c52a48e88e4461609b2728f75158ed02f9b3d063`, and the initial Stage 2 preparation is retained in Git commit `1113a92` (with copies preserved under `*_1113a92*`). All first-stage files remain unmodified:

| File | SHA-256 | Role |
|---|---|---|
| `/work/prompt.md` | `5f8b5d6c30b48cf708a25650747b2b377006f1d240e34a0e3592e494bf414b13` | Review protocol and stage instructions |
| `/work/instructions.md` | `b0b1a7c04471d9d6c1506b3c00ef9e99397f16d672ca369e5ca77bc5cc8a4794` | KQK half-board playing method text |
| `/work/reading.md` | `84976f25f3de715fa9ca10bff8cf614fe0fa762ea49db7270572991652c7e96f` | Frozen first-stage interpretation & uncertainty findings |
| `/work/selector.py` | `f69baca76716a4e1b789ac5fec901433ab6ba5a055955c06f921b081878e5e90` | Frozen independent method selector |

### Exact Scope of the Generic Harness Reporting Revision from Commit `1113a92`
In commit `1113a92`, `measurement-plan.md` and `measurement-ready.json` specified `--save-per-start /work/measurement/per_start_results.jsonl` on the intended `full-run` command, but `harness.py`'s `argparse` definition did not yet register `--save-per-start`. This revision makes a **strictly reporting/CLI-only** update in `/work/measurement/harness.py` (lines 860–1115 only; lines 1–859 containing `enumerate_legal_kqk_starts()` and `MeasurementEngine` are byte-for-byte identical to `harness_1113a92.py`):
1. Added `--save-per-start PATH` to both the `smoke` and `full-run` subcommands in `build_arg_parser()` and `save_per_start: Optional[str] = None` in `run_measurement_on_starts()`.
2. Added `build_per_start_record(start_index, ev)` and incremental per-start JSONL writing (`per_start_fh.write(json.dumps(rec) + "\n"); per_start_fh.flush()`) for **every** examined start (both successes and failures), recording:
   - `start_index` (1-based integer index in `starts`)
   - `start_triple` (`[bk, wk, wq]`)
   - `start_fen`
   - `succeeded` (`bool`)
   - `longest_white_moves_L` (`int` when `succeeded` is `true`, `null` when `false`)
   - `failure_categories` (sorted list of failure type strings)
   - `has_instruction_gap`, `instruction_gap_rules`
   - `has_single_move_violation`, `single_move_violation_rules`
   - `has_continuation_mismatch`, `continuation_mismatch_rules`
   - `has_twofold_board_occurrence`, `has_threefold_repetition`, `has_cycle_in_state`
3. Added exact integer length sums and denominators to the summary JSON while keeping all existing aggregate fields and witnesses:
   - `successful_cohort_sum_L` (exact integer sum of `L` across universally successful starts) and `successful_cohort_denominator`
   - `all_starts_sum_L` (exact integer sum of `L` across all starts when `failed_starts_count == 0`, else `null`) and `all_starts_denominator`
   - `failed_start_length_treatment` (explicitly documenting that failed starts have `longest_white_moves_L = null` in per-start JSONL, are excluded from `successful_cohort_*` length statistics, and cause `all_starts_sum_L` / `all_starts_max_L` / `all_starts_mean_L` to be `null` whenever `failed_starts_count > 0`)
   - `per_start_jsonl_path` and `per_start_records_written`
4. **No semantic changes** were made to `/work/selector.py`, `MeasurementEngine`, candidate choices, continuations, path/board history handling, or failure handling.

---

## 2. Independent Derivation of Legal Starting Positions (`144,508`)

`enumerate_legal_kqk_starts()` in `/work/measurement/harness.py` independently enumerates all ordered triples of distinct squares `(bk, wk, wq)` on the 64-square board with White to move, half-move clock `0`, no castling rights, and no en-passant square:

1. **Ordered triples of distinct squares:** $64 \times 63 \times 62 = 249,984$.
2. **Excluded due to adjacent kings** ($\max(|f_{bk}-f_{wk}|, |r_{bk}-r_{wk}|) \le 1$): $26,040$ triples ($4 \times 3 \times 62 + 24 \times 5 \times 62 + 36 \times 8 \times 62$).
3. **Excluded because Black's king is already in check on White's turn** (non-adjacent kings, `board.is_valid() == False`): $79,436$ triples.
4. **Total legal KQK White-to-move starting positions:**
   $$249,984 - 26,040 - 79,436 = 144,508.$$

Every accepted triple is verified with `chess.Board.is_valid()`. Verified output is saved in `/work/measurement/count_starts_output.json`.

---

## 3. Exhaustive Traversal & Verification Design (`/work/measurement/harness.py`)

### 3.1 Universal Quantification Over Permitted White Choices and Legal Black Replies
For each legal starting position $s_0 = (\text{bk}_0, \text{wk}_0, \text{wq}_0)$ with initial method memory `MethodMemory()` (`phase=None, transition="start", next_rule=None, starting_corner=None, play_direction=None`):
- At every White turn, `selector.select_candidates(board, memory)` returns all permitted candidate moves (`res.candidates`), rule evaluation traces (`res.rule_traces`), and diagnostic flags (`instruction_gap`, `single_move_violation`, `continuation_mismatch_detected`).
- **Every** permitted candidate move in `res.candidates` is explored. A starting position succeeds if and only if **every** permitted White candidate move and **every** legal Black reply leads to checkmate within 50 White moves without any failure mode. A failing candidate choice is never masked by a sibling winning candidate choice.
- For every successful starting position $s_0$, $L(s_0)$ is the maximum number of White moves to checkmate across all permitted White choices and all legal Black replies from $s_0$.

### 3.2 Failure Modes vs. Method-Text Compliance Categories
1. **Chess / Method Traversal Failures** (cause `succeeded = False` for the starting position):
   - `instruction_gap`: `res.instruction_gap` is `True` or `res.candidates` is empty (`0` legal candidate moves).
   - `illegal_candidate`: selector returned a move not in `board.legal_moves`.
   - `stalemate`: White's move or Black's reply produces stalemate.
   - `queen_lost`: Black's legal reply captures White's queen.
   - `insufficient_material_or_other_draw`: any other non-checkmate game termination.
   - `threefold_repetition`: any board position `(bk, wk, wq, turn)` occurs for the **3rd time** along the game path (checked on **both** White's turn and Black's turn, across identical or distinct `MethodMemory` states).
   - `cycle_in_state`: an exact `(bk, wk, wq, WHITE, effective_memory)` state recurs on the active game path.
   - `fifty_move_limit`: 50 White moves (100 plies) are completed without checkmate.
2. **2-Fold Board Occurrence Tracking (Informational, Not a Failure by Itself):**
   - `twofold_board_occurrence`: recorded whenever any board position `(bk, wk, wq, turn)` occurs a **2nd time** along a line (on White's turn or Black's turn), even if the line subsequently checkmates without a 3rd occurrence.
3. **Method-Text Compliance Audits (Tracked Separately from Chess Checkmate):**
   - **DEEP RED Continuation Mismatch (`continuation_mismatch`):** a selected rule specifies a non-terminal continuation without authorizing checkmate at that step, but White's move immediately delivers checkmate.
   - **Starred `(*)` Single-Move Claim Violation (`single_move_violation`):**
     - `single_move_violation_multiple_moves`: a starred rule (`ZA1`, `ZA2`, `ZB1`–`ZB4`, `ZB6`, `FR2`–`FR6`, `FF2`–`FF6`) selects `> 1` legal candidate moves.
     - `single_move_violation_zero_moves`: a starred rule's condition holds (`status == "true_condition_no_legal_move"`) when reached, supplying `0` legal candidate moves.
   - **Instruction Gaps (`instruction_gap`):** tracked overall and by rule/phase label.

### 3.3 Clean-Subtree Fast Path and Exact Path-History Fallback
`MeasurementEngine` caches `(bk, wk, wq, effective_memory)` selector evaluations and `SubtreeSummary` records (bounded by `depth < max_white_moves`). A `SubtreeSummary` is reused at a node **only if** `sub.clean_success` is `True` (every branch mates within 50 moves with zero internal 2-fold board repetitions, zero failures, zero gaps, zero `(*)` violations, and zero continuation mismatches), `white_moves_done + sub.max_white_moves <= 50`, and `sub.reachable_board_positions` is completely **disjoint** from the current ancestor path's `board_counts.keys()`. Otherwise, `dfs_white` traces the exact path step-by-step with full `board_counts` and `board_occ_memories` on both White's and Black's turns.

---

## 4. Synthetic Controls (`/work/measurement/controls.py`)

Nine synthetic controls were executed via `python3 /work/measurement/controls.py` (output saved in `/work/measurement/controls_output.json` and `/work/measurement/controls_per_start_sample.jsonl`; all prior iterations remain preserved in `controls_1113a92.py`, `controls_output_1113a92.json`, `controls_v1.py`, `controls_v1_error.txt`, `controls_v2.py`, `controls_v2_output.json`, `harness_1113a92.py`, and `harness_v1.py`):

1. `control_1_universal_success`: Verifies a 1-move checkmate (`Qb7#`) is recorded as `succeeded=True, longest_mating_moves=1`.
2. `control_2_failing_choice_not_masked`: Selector returns two tied candidates (`Qb7#` checkmate and `Qc7` stalemate). Verifies `succeeded=False` and `failure_types=["stalemate"]`.
3. `control_3_twofold_white_distinct_states_not_threefold`: Forces `BK` between `a8` and `a7` (`WK=c7`, `Q` moving `g6 -> f6 -> g6`) so the starting board occurs a **2nd time** on White's turn with a **different** `MethodMemory`, and then mates on Move 3 (`Qa6#`). Verifies `succeeded=True`, `longest_mating_moves=3`, `has_twofold_board_occurrence=True`, and `failure_types=[]`.
4. `control_4_threefold_across_distinct_method_states`: Advances `MethodMemory.next_rule` on every move while oscillating `Q` between `g6` and `f6`. Verifies claimable 3-fold board repetition is detected on the 3rd board occurrence (`failure_types=["threefold_repetition"]`, `succeeded=False`) without `cycle_in_state`.
5. `control_4b_black_turn_threefold_first`: Reaches a 3rd occurrence of a **Black-to-move** board (`k7/2K5/5Q2/8/8/8/8/8 b - - 1 1`) at ply 9 before any White-to-move position has occurred 3 times. Verifies `succeeded=False`, `"threefold_repetition"` in `failure_types`, and ` b ` in `threefold_event_fen`.
6. `control_5_state_cycle`: Repeats the exact `(board, turn, MethodMemory)` state and continues to the 3rd board occurrence. Verifies both `"cycle_in_state"` and `"threefold_repetition"` are recorded.
7. `control_6_deep_red_continuation_mismatch`: Plays `Qb7#` under rule `B3` (`explicitly_authorizes_mate_here=False`). Verifies `chess_succeeded=True`, `has_continuation_mismatch=True`, and `"B3"` in `continuation_mismatch_rules`.
8. `control_7_starred_violations_and_instruction_gap`: Tests a starred rule (`ZB4`) returning 2 candidates followed by a starred rule (`ZB6`) with `status="true_condition_no_legal_move"` and `instruction_gap=True`. Verifies `has_single_move_violation=True` (`["ZB4", "ZB6"]`), `has_instruction_gap=True`, and `succeeded=False`.
9. `control_8_per_start_jsonl_and_summary_sums`: Tests `build_arg_parser().parse_args(["full-run", "--output-json", "/work/measurement/full_run_summary.json", "--save-per-start", "/work/measurement/per_start_results.jsonl"])` and runs `run_measurement_on_starts(..., save_per_start=...)` on a mixed 2-start batch (1 success with `L=1` and 1 stalemate failure). Verifies the 2-row JSONL output (`controls_per_start_sample.jsonl`), `successful_cohort_denominator=1`, `successful_cohort_sum_L=1`, `all_starts_denominator=2`, `all_starts_sum_L=None`, and `per_start_records_written=2`.

---

## 5. Limited 6-Position Smoke Test (`/work/measurement/smoke_output.json` & `/work/measurement/smoke_per_start.jsonl`)

The explicitly limited smoke test (`python3 /work/measurement/harness.py smoke --output-json /work/measurement/smoke_output.json --save-per-start /work/measurement/smoke_per_start.jsonl`) evaluated `6` starting positions (`is_full_domain=False`):
- All `6` starting positions succeeded (`successful_cohort_denominator = 6`, `successful_cohort_sum_L = 117`, `successful_cohort_max_L = 45`, `successful_cohort_mean_L = 19.5`, `per_start_records_written = 6`).
- All `6` JSONL rows in `/work/measurement/smoke_per_start.jsonl` were verified.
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
  python3 /work/measurement/harness.py smoke --output-json /work/measurement/smoke_output.json --save-per-start /work/measurement/smoke_per_start.jsonl
  ```
- **Full-Domain Exhaustive Measurement Command (to be executed ONLY when instructed in the next stage):**
  ```bash
  python3 /work/measurement/harness.py full-run --output-json /work/measurement/full_run_summary.json --save-per-start /work/measurement/per_start_results.jsonl
  ```
