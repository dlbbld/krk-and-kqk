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
3. **Strict Audit-Clean Subtree Memoization (`_clean_subtree_memo`):**
   - A subtree result at `WhiteNodeKey = (wk, wq, bk, mode, target_phase, target_rule, starting_corner)` is inserted into `_clean_subtree_memo` **if and only if**:
     1. `all_succeed == True`: every branch forces checkmate within 50 White moves (`failure_types` and `instruction_gaps` are empty across the entire subtree),
     2. `had_second_occ == False`: no board position + side to move occurred twice anywhere in the subtree, AND
     3. `had_audit_event == False`: zero `one_move_violations` (`*` claim violations) and zero `deep_red_mismatches` (rule-continuation or phase-exit mismatches) occurred at `node_key` or at any descendant node in `node_key`'s subtree (`len(summary.deep_red_mismatches) == dr_len_before and len(summary.one_move_violations) == om_len_before`).
   - A cached `_SubtreeMemo` entry is reused *only* when:
     - no board position in `memo.subtree_boards` overlaps the current path's ancestor `path_counts` (and the current root board has `count == 1`), and
     - `white_moves_played + memo.max_remaining_white_moves <= 50`.
   - As proved in `audit-cache-correction.md` and tested by `control_8`, refusing to cache any subtree with `had_audit_event == True` guarantees that any descendant `*` violation or `DEEP RED` continuation mismatch is never masked by an ancestor cache hit and is preserved identically to uncached traversal.
4. **Separate Auditing of All Required Categories:**
   - **Chess-outcome failures:** `instruction_gap`, `illegal_move`, `stalemate`, `queen_lost`, `threefold_repetition_white_turn`, `threefold_repetition_black_turn`, `fifty_move_limit`.
   - **DEEP RED instruction/continuation mismatches:** Checks both rule-level continuation mismatches (`cand.deep_red_mismatch`) and phase `Exit state` compliance (`check_phase_exit_state`) whenever a phase is left.
   - **One-move (`*`) claim violations:** Records every reached position where a `*`-marked rule (`ZB1, ZB2, ZB3, ZB5, R1, L1, L2, M2`) supplies `0` or `>1` candidates.
   - **Instruction-gap results:** Records every position where `res.is_instruction_gap` is `True` (or `candidates` is empty), naming the rule and witness line.

---

## 3. Bounded Between-Start Cache Eviction and Per-Start Reporting

1. **Conservative Bounded Between-Start Cache Eviction (`DEFAULT_MAX_CACHE_ENTRIES = 20000`):**
   - `ExhaustiveEvaluator` accepts `max_cache_entries: Optional[int] = 20000` (and CLI `--max-cache-entries INT`, `0` for unbounded).
   - Only at the end of `evaluate_start(board, initial_state)`—strictly between completed starting-position evaluations—`_maybe_evict_caches_between_starts()` checks whether `len(self._clean_subtree_memo) >= self.max_cache_entries` or `len(self._selection_cache) >= self.max_cache_entries`. When reached, both dictionaries are cleared and `gc.collect()` is invoked.
   - **Exact Equivalence With and Without Eviction:** Because `_selection_cache` caches pure deterministic `selector_fn(board, state)` outputs and `_clean_subtree_memo` caches only subtrees with `all_succeed == True`, `had_second_occ == False`, and `had_audit_event == False`, reusing a cached subtree or re-evaluating it after a between-start eviction produces the exact same chess outcomes, mating lengths, failure categories, gap/star/continuation flags, and witness events. (As noted in `controls_v6.py`, cached `best_line` step dicts retain the trailing halfmove clock / fullmove counter in `fen_before_white` and `fen_after_black` from the start that first cached that subtree, while `move_offset`, board placement/turn `fen.split()[:4]`, moves, rules, phases, states, and PGN are identical.)

2. **Incremental Per-Start JSONL (`--save-per-start PATH`) and Summary JSON (`--output-json PATH`):**
   - Writes and flushes one JSONL record per evaluated start (`start_index`, `start_fen`, `success`, `longest_white_moves`, `failure_categories`, `has_instruction_gap`, `instruction_gap_rules`, `has_star_violation`, `star_violation_rules`, `has_continuation_mismatch`, `continuation_mismatch_rules`, `second_board_occurrence_seen`, `threefold_repetition_seen`).
   - Retains `all_start_denominator`, `successful_cohort_total_longest_sum`, `successful_cohort_denominator`, `failed_start_length_treatment`, `cache_telemetry`, and all aggregate counts and witnesses in the summary JSON.

---

## 4. Control Suite (`/work/measurement/controls.py`) and Preserved Revisions

`controls.py` tests the harness on 8 controls (`controls_output_v3.json`, `all_controls_passed = true`):
- `control_1_universal_success` through `control_6_deep_red_one_move_and_gap`: Verify universal success, failing tied choice, 2nd occurrence continuation to mate, 3rd occurrence on White's turn, 3rd occurrence on Black's turn, DEEP RED / `*` violation / instruction gap, and per-start JSONL records.
- `control_7_bounded_cache_eviction_equivalence`: Forces 3 between-start cache evictions (`max_cache_entries=500`) across 5 starts and verifies exact agreement with the unbounded engine (`max_cache_entries=None`) and `harness_v4`.
- `control_8_descendant_audit_event_preservation_under_memoization`: Evaluates two distinct legal starts (`Start A` and `Start B`) sharing a winning `Ancestor U` whose deeper `Descendant V` triggers a starred-rule (`*`) violation (`Subtest 8a`) or a `DEEP RED` continuation mismatch (`Subtest 8b`). Verifies that old `harness_v5` loses both flags on `Start B` (`False`), whereas corrected `harness` refuses to cache `Ancestor U` and preserves both flags on `Start B` (`True`), matching uncached traversal of `Start B`.

### Preserved Intermediate Versions
All intermediate versions and logs are preserved in `/work/measurement/` (and `/work/`):
- `harness_v1.py`..`harness_v5.py`.
- `controls_v1.py` (`controls_v1_failed.log`), `controls_v2.py`..`controls_v5.py`, `controls_v6.py` (`controls_v6_failed.log`), `controls_v7.py`, `controls_v8.py`, `controls_v9.py` (`controls_v9_failed.log`), `controls_v10.py` (`controls_v10_failed.log`), `controls_v11.py` (`controls_v11_failed.log`), `controls_v12.py` (`controls_v12_failed.log`), `controls_v13.py` (`controls_v13_failed.log`), and `controls_output.json`, `controls_output_v1.json`, `controls_output_v2.json`, `controls_output_v3.json`.
- `measurement-plan_v1.md`..`measurement-plan_v3.md`, `measurement-ready_v1.json`..`measurement-ready_v3.json`.
- `smoke_limit_25.json`..`smoke_limit_25_v6.json` and `smoke_limit_25_v4_per_start.jsonl`..`smoke_limit_25_v6_per_start.jsonl`.
- `incomplete-run.md` and `audit-cache-correction.md`.

---

## 5. Intended Commands for Control Verification and Full-Domain Execution

- **Control Suite Command:**
  ```bash
  python3 /work/measurement/controls.py
  ```
- **Limited Smoke Test Command (with Forced Eviction & Per-Start JSONL):**
  ```bash
  python3 /work/measurement/harness.py --limit 25 --max-cache-entries 5500 --save-per-start /work/measurement/smoke_limit_25_v6_per_start.jsonl --output-json /work/measurement/smoke_limit_25_v6.json
  ```
- **Intended Full-Domain Exhaustive Measurement Command (using NEW output filenames):**
  ```bash
  python3 /work/measurement/harness.py --full --progress-every 10000 --max-cache-entries 20000 --save-per-start /work/measurement/full_per_start_audit_bounded.jsonl --output-json /work/measurement/full_results_audit_bounded.json > /work/measurement/full_run_audit_bounded.stdout.log 2>&1
  ```
