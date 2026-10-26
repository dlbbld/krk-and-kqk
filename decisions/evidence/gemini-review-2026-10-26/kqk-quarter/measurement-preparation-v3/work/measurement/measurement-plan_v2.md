# Exhaustive Measurement Plan (`measurement/measurement-plan.md`)

## 1. Independent Derivation of Legal KQK Starting Positions

A KQK starting position has three distinct pieces (`White King`, `White Queen`, `Black King`) on the 64 squares of the board, with White to move, half-move clock `0`, no castling rights (`-`), and no en-passant square (`-`):

1. **Ordered triples of distinct squares:**
   $$64 \times 63 \times 62 = 249,984 \text{ configurations.}$$
2. **Invalid because the two kings are adjacent ($\text{king\_distance}(WK, BK) = 1$):**
   - $4$ corner squares for $WK \times 3$ adjacent squares for $BK \times 62$ remaining squares for $WQ = 744$
   - $24$ non-corner edge squares for $WK \times 5$ adjacent squares for $BK \times 62$ squares for $WQ = 7,440$
   - $36$ interior squares for $WK \times 8$ adjacent squares for $BK \times 62$ squares for $WQ = 17,856$
   - Total adjacent-king triples: $744 + 7,440 + 17,856 = 26,040$.
   - Remaining non-adjacent-king triples: $249,984 - 26,040 = 223,944$.
3. **Invalid because Black's king (not to move) is already in check from White's queen (`STATUS_OPPOSITE_CHECK = 1024`), with kings non-adjacent:**
   - Verified by `harness.enumerate_legal_kqk_starts()` using `chess.Board.status() == chess.STATUS_VALID`: $79,436$ configurations have non-adjacent kings where $WQ$ attacks $BK$ (not blocked by $WK$).
4. **Total Legal KQK Starting Positions (White to move):**
   $$249,984 - 26,040 - 79,436 = \mathbf{144,508}.$$

---

## 2. Harness Architecture (`/work/measurement/harness.py`)

`harness.py` imports the frozen first-stage selector `/work/kqk.py` (`SHA-256: 7f7f286cb952ab01a69b775c1a7e7ec393bc059ec9193e11710a8bfef562a42c`) without modification and evaluates starting positions via `ExhaustiveEvaluator`:

1. **Full Multi-Branch Exploration:**
   - At every White node `(board, MethodState)`, calls `kqk.select_candidates(board, state, raise_on_gap=False)` and explores **every** returned candidate move (preserving all ties and all moves returned by `*`-marked rules).
   - After each legal White move that does not end the game, explores **every** legal Black reply (`board.legal_moves`) and updates `MethodState` via `kqk.advance_after_black_move(board_after_black, cand)`.
2. **Exact Board-History Repetition Tracking on Both Turns:**
   - Tracks a multiset `path_counts[BoardPosKey]` along the active game path, where `BoardPosKey = (wk_sq, wq_sq, bk_sq, turn)` is recorded on **both** Black's turn (immediately after White's move) and White's turn (immediately after Black's reply).
   - **2nd Occurrence vs. 3rd Occurrence:** A second occurrence (`count == 2`) sets `second_occurrence_seen = True` and **continues play**. Only a third occurrence (`count >= 3`) on either White's turn (`threefold_repetition_white_turn`) or Black's turn (`threefold_repetition_black_turn`) is flagged as a claimable threefold repetition draw failure.
   - **Safe Subtree Memoization:** A subtree result at `WhiteNodeKey = (wk, wq, bk, mode, target_phase, target_rule, starting_corner)` is reused from `_clean_subtree_memo` *only* when:
     - the subtree succeeded on all branches without any internal second board occurrence (`all_succeed and not had_second_occ`),
     - no board position in `memo.subtree_boards` overlaps the current path's ancestor `path_counts` (and the current root board has `count == 1`), and
     - `white_moves_played + memo.max_remaining_white_moves <= 50`.
     Whenever any ancestor board could overlap (such as in a 2nd occurrence across distinct `MethodState`s), the evaluator automatically bypasses `_clean_subtree_memo` and performs full path-history DFS with `path_counts`.
3. **Separate Auditing of All Required Categories:**
   - **Chess-outcome failures:** `instruction_gap`, `illegal_move`, `stalemate`, `queen_lost`, `threefold_repetition_white_turn`, `threefold_repetition_black_turn`, `fifty_move_limit`.
   - **DEEP RED instruction/continuation mismatches:** Checks both rule-level continuation mismatches (`cand.deep_red_mismatch`, e.g., if a rule with `"Then after any Black move, continue/proceed..."` terminates the game immediately) and phase `Exit state` compliance (`check_phase_exit_state`) whenever a phase is left.
   - **One-move (`*`) claim violations:** Records every reached position where a `*`-marked rule (`ZB1, ZB2, ZB3, ZB5, R1, L1, L2, M2`) supplies `0` or `>1` candidates.
   - **Instruction-gap results:** Records every position where `res.is_instruction_gap` is `True` (or `candidates` is empty), naming the rule and witness line.

---

## 3. Reporting-Only Follow-Up Revision (`--save-per-start` & Exact Integer Sums)

Relative to commit `1113a92` (preserved as `/work/measurement/harness_v3.py`), `/work/measurement/harness.py` makes **zero changes** to `/work/kqk.py` or to `ExhaustiveEvaluator` / `_dfs_white` (lines 1–734 of `harness.py` are byte-for-byte identical to `harness_v3.py`). Only the CLI/reporting layer (`build_per_start_record` and `main()`) was extended:

1. **Incremental Per-Start JSONL Output (`--save-per-start PATH`):**
   - Opens `PATH` in line-buffered write mode (`buffering=1`) and writes + flushes one JSONL record per evaluated start in the deterministic `enumerate_legal_kqk_starts()` order (`start_index = 1..144508`).
   - Each JSONL record (`build_per_start_record(start_index, s_res)`) contains:
     - `start_index` (`int`, 1-based index in `enumerate_legal_kqk_starts()`)
     - `start_fen` (`str`, starting FEN)
     - `success` (`bool`, `true` iff every permitted White candidate choice and legal Black reply forces checkmate within 50 White moves)
     - `longest_white_moves` (`int | null`, longest mating line in White moves when `success` is `true`, else `null`)
     - `failure_categories` (`List[str]`, sorted list of failure categories encountered from this start; `[]` when `success` is `true`)
     - `has_instruction_gap` (`bool`) and `instruction_gap_rules` (`List[str]`)
     - `has_star_violation` (`bool`) and `star_violation_rules` (`List[str]`)
     - `has_continuation_mismatch` (`bool`) and `continuation_mismatch_rules` (`List[str]`)
     - `second_board_occurrence_seen` (`bool`, `true` iff any board position + side to move occurred a 2nd time along an explored path from this start)
     - `threefold_repetition_seen` (`bool`, `true` iff a claimable 3rd board occurrence occurred on White's or Black's turn)
   - **Interaction with `_clean_subtree_memo` (No Traversal Semantic Change):**
     - Because `_clean_subtree_memo` only caches subtrees that universally succeed with no internal second occurrence (`all_succeed and not had_second_occ`) and is only reused when disjoint from `path_counts` and within 50 moves, `success`, `longest_white_moves`, `failure_categories`, `has_instruction_gap`, `second_board_occurrence_seen`, and `threefold_repetition_seen` are always exact for every start.
     - On a `_clean_subtree_memo` cache hit, `memo.deep_red_events` and `memo.one_move_events` replay the root node's events (`local_deep_red_events`, `local_one_move_events`) stored in `_SubtreeMemo` by `harness_v3.py` (left untouched so that traversal and memoization semantics remain 100% identical to `1113a92`).

2. **Exact Integer Length Sum, Denominators, and Failed-Start Treatment in Summary JSON:**
   - Retains all existing aggregate metrics and witnesses in `--output-json`, and adds:
     - `all_start_denominator`: total legal starting positions examined ($144,508$ on a full run).
     - `successful_cohort_total_longest_sum`: exact integer sum $\sum_{s \in S_{\text{succ}}} L(s)$ of `longest_white_moves` over all universally successful starts.
     - `successful_cohort_denominator`: exact integer count $|S_{\text{succ}}|$ of universally successful starts (`starts_that_mate_under_every_choice_and_reply`).
     - `failed_start_length_treatment`: explicit definition that failed starts have `longest_white_moves = null` in per-start JSONL and are excluded from `successful_cohort_total_longest_sum` and `successful_cohort_denominator`; when `failed_starts_count > 0` (or on a partial smoke run), `all_start_max_L` and `all_start_mean_L` are reported as `null` alongside the successful-cohort metrics.
     - `per_start_jsonl_path` and `per_start_records_written`.

---

## 4. Control Suite (`/work/measurement/controls.py`) and Preserved Revisions

`controls.py` tests the harness and `build_per_start_record` on 6 synthetic/controlled scenarios (`controls_output.json`, `all_controls_passed = true`):
- `control_1_universal_success`: Verifies `ZA1` (tied mates in 1) and `ZB2->ZB5` (4-move mate) and their per-start JSONL records (`longest_white_moves = 1, 4`).
- `control_2_failing_tied_choice`: Injects a stalemating tied move (`Qb6`) alongside a winning move (`Qc6+`) to verify that a failing branch is never hidden by a winning branch (`success = false`, `longest_white_moves = null`, `failure_categories = ["stalemate"]`, `has_continuation_mismatch = true`).
- `control_3_second_occurrence_continues_to_mate`: Forces a 2nd board occurrence on both White's turn and Black's turn across distinct `MethodState`s (`STEP_1`..`STEP_4`) before delivering mate on move 5, verifying `second_board_occurrence_seen = true`, `threefold_repetition_seen = false`, and `success = true`.
- `control_4_threefold_repetition_white_turn`: Forces a 3rd occurrence on White's turn across distinct `MethodState`s, verifying `threefold_repetition_white_turn` and `threefold_repetition_seen = true`.
- `control_5_threefold_repetition_black_turn`: Forces a 3rd occurrence on Black's turn while every White-to-move position has occurred at most twice, verifying `threefold_repetition_black_turn` and `threefold_repetition_seen = true`.
- `control_6_deep_red_one_move_and_gap`: Injects synthetic `DEEP RED` continuation mismatches, `*` single-move violations, and `instruction_gap` results to verify separate counting and per-start JSONL flags (`has_star_violation`, `has_continuation_mismatch`, `has_instruction_gap`).

### Preserved Intermediate Versions During Harness Preparation
All intermediate versions and outputs created during preparation are preserved in `/work/measurement/` (and `/work/`):
- `controls_v1.py` and `controls_v1_failed.log`: Initial draft of `control_3` where `4. Qa4` (`e4a4`) was not mate because `Kb6` was unattacked.
- `controls_v2.py`: Second draft of `control_3` (`4. Qb7`) before confining Black's king to `{a8, a7}` with `Qb5`.
- `controls_v3.py`: Third draft of `controls.py` before confining Black's king in `control_4` and `control_5` with `Qb5`.
- `controls_v4.py` and `controls_output_v1.json`: Commit `1113a92` version of `controls.py` and its output before adding `build_per_start_record` assertions.
- `harness_v1.py`, `harness_v2.py`, and `harness_v3.py` (commit `1113a92` version of `harness.py`).
- `measurement-plan_v1.md`, `measurement-ready_v1.json` (in both `/work/measurement/` and `/work/`).
- Smoke test outputs `smoke_limit_25.json` (`smoke_limit_25.stdout.log`), `smoke_limit_25_v2.json` (`smoke_limit_25_v2.stdout.log`), `smoke_limit_25_v3.json` (`smoke_limit_25_v3.stdout.log`), and `smoke_limit_25_v4.json` (`smoke_limit_25_v4.stdout.log`, `smoke_limit_25_v4_per_start.jsonl`).

---

## 5. Intended Commands for Control Verification and Full-Domain Execution

- **Control Suite Command:**
  ```bash
  python3 /work/measurement/controls.py
  ```
- **Limited Smoke Test Command (with Per-Start JSONL):**
  ```bash
  python3 /work/measurement/harness.py --limit 25 --save-per-start /work/measurement/smoke_limit_25_v4_per_start.jsonl --output-json /work/measurement/smoke_limit_25_v4.json
  ```
- **Intended Full-Domain Exhaustive Measurement Command (not yet started):**
  ```bash
  python3 /work/measurement/harness.py --full --progress-every 10000 --save-per-start /work/measurement/full_per_start.jsonl --output-json /work/measurement/full_results.json > /work/measurement/full_run.stdout.log 2>&1
  ```
