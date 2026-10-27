# Stage 2 Measurement Plan: KQK Half-Board Frozen Implementation (Bounded Between-Start Cache Revision)

## 1. Frozen First-Stage Inputs and Implementation Hashes

The first-reading stage is frozen in Git commit `c52a48e88e4461609b2728f75158ed02f9b3d063`, prior Stage 2 preparation versions are frozen in commits `1113a92` and `bfee5fb`, and the incomplete 41,810-start run artifacts are frozen read-only in commit `66e0e46`. All first-stage files remain unmodified:

| File | SHA-256 | Role |
|---|---|---|
| `/work/prompt.md` | `5f8b5d6c30b48cf708a25650747b2b377006f1d240e34a0e3592e494bf414b13` | Review protocol and stage instructions |
| `/work/instructions.md` | `b0b1a7c04471d9d6c1506b3c00ef9e99397f16d672ca369e5ca77bc5cc8a4794` | KQK half-board playing method text |
| `/work/reading.md` | `84976f25f3de715fa9ca10bff8cf614fe0fa762ea49db7270572991652c7e96f` | Frozen first-stage interpretation & uncertainty findings |
| `/work/selector.py` | `f69baca76716a4e1b789ac5fec901433ab6ba5a055955c06f921b081878e5e90` | Frozen independent method selector |

### Why the `bfee5fb` Run Exhausted Memory at 41,810 Starts & Exact Bounded-Cache Revision
In commit `bfee5fb`, the coordinator's execution reached `41,810` of `144,508` starts before hitting the 5 GiB virtual address-space limit (`MemoryError` at `reachable.update(child_sum.reachable_board_positions)` inside `_get_subtree_summary`; see `/work/incomplete-run.md` and `/work/coordinator-execution-incomplete/full-stderr.log`). At `40,000` starts, `_selector_cache` held `93,394` `SelectionResult` objects and `_subtree_cache` held `~135,000` `SubtreeSummary` objects (each retaining a `Set[BoardPosKey]` of `reachable_board_positions`), consuming ~5 GiB across starts.

This revision makes the **smallest conservative bounded-cache update** in `/work/measurement/harness.py` while keeping `/work/selector.py`, recursive evaluation (`_get_subtree_summary` and `dfs_white`), history/cycle/repetition handling, candidate branching, and rule audits completely unchanged:
1. **Between-Start Cache Eviction Only (`maybe_evict_caches_between_starts`):**
   - `MeasurementEngine` accepts `max_cache_entries: Optional[int] = 15000` (CLI `--max-cache-entries`, default `15000`).
   - **Only between fully evaluated starts** (after `ev = eng.evaluate_start(bk, wk, wq)` and its per-start JSONL row have been completed), if `len(self._subtree_cache) >= self.max_cache_entries` or `len(self._selector_cache) >= self.max_cache_entries`, `maybe_evict_caches_between_starts()` clears `self._subtree_cache` and `self._selector_cache`, increments `self.cache_evictions_count`, and invokes `gc.collect()`.
   - Because `93,394` selector cache entries (~135,000 subtree cache entries) used ~5 GiB, bounding both caches at `15,000` entries between starts caps resident cache memory at roughly **1/7th** of the 5 GiB limit (~600–750 MiB peak RSS).
2. **Exact Distinct-State Counting & Honest Telemetry:**
   - To preserve the exact count of distinct `(bk, wk, wq, mem)` states evaluated across the entire run despite cache evictions, `call_selector` assigns each distinct `MethodMemory` a small integer ID `mem_id` and records the packed 64-bit integer `(mem_id << 18) | (bk << 12) | (wk << 6) | wq` in `self._distinct_selector_state_ids` (~14 MiB total for 200,000 distinct states).
   - The summary reports:
     - `selector_unique_states_evaluated`: `len(eng._distinct_selector_state_ids)` (exact distinct `(bk, wk, wq, mem)` states evaluated across the run, invariant to cache eviction)
     - `selector_cache_miss_evaluations`: `eng.selector_cache_misses` (total calls to `selector_fn`, including recomputations after between-start evictions)
     - `between_start_cache_evictions`: `eng.cache_evictions_count`
     - `max_cache_entries_threshold`: `eng.max_cache_entries`
     - `final_resident_selector_cache_entries`: `len(eng._selector_cache)`
     - `final_resident_subtree_cache_entries`: `len(eng._subtree_cache)`
3. **Why Results Are Mathematically Identical With and Without Between-Start Eviction:**
   - `selector.select_candidates(board, mem)` is a pure deterministic function of `(bk, wk, wq, mem)`.
   - Inside `evaluate_start(bk, wk, wq)`, no eviction ever occurs.
   - `_get_subtree_summary(bk, wk, wq, eff_mem, depth)` is a pure deterministic function of `(bk, wk, wq, eff_mem)` for all clean subtrees within `max_white_moves`. Moreover, a `SubtreeSummary` fast path is used in `evaluate_start` and `dfs_white` **if and only if** `sub.clean_success` is `True` (every branch in the subtree mates within 50 moves with zero internal 2-fold/3-fold repetitions, zero cycles, zero failures, zero instruction gaps, zero `(*)` violations, and zero continuation mismatches) and `sub.reachable_board_positions` is disjoint from the ancestor path's `board_counts`. Such a clean subtree produces zero witnesses in `dfs_white` and returns the exact same `(max_white_moves, longest_tail_uci, longest_tail_san_rules)` whether taken from `_subtree_cache` or recomputed after an eviction.
4. **New Output Filenames Protecting Frozen Partial Evidence:**
   - Because `/work/measurement/per_start_results.jsonl`, `/work/measurement/controls_output.json`, `/work/measurement/smoke_output.json`, and `/work/measurement/smoke_per_start.jsonl` from commit `66e0e46` are preserved read-only, the intended full-run command writes to new filenames `/work/measurement/full_run_summary_v2.json` and `/work/measurement/per_start_results_v2.jsonl`, and the updated control/smoke checks write to `/work/measurement/controls_output_cache_prep.json`, `/work/measurement/smoke_output_cache_prep.json`, and `/work/measurement/smoke_per_start_cache_prep.jsonl`.

---

## 2. Independent Derivation of Legal Starting Positions (`144,508`)

`enumerate_legal_kqk_starts()` in `/work/measurement/harness.py` independently enumerates all ordered triples of distinct squares `(bk, wk, wq)` on the 64-square board with White to move, half-move clock `0`, no castling rights, and no en-passant square:

1. **Ordered triples of distinct squares:** $64 \times 63 \times 62 = 249,984$.
2. **Excluded due to adjacent kings** ($\max(|f_{bk}-f_{wk}|, |r_{bk}-r_{wk}|) \le 1$): $26,040$ triples ($4 \times 3 \times 62 + 24 \times 5 \times 62 + 36 \times 8 \times 62$).
3. **Excluded because Black's king is already in check on White's turn** (non-adjacent kings, `board.is_valid() == False`): $79,436$ triples.
4. **Total legal KQK White-to-move starting positions:**
   $$249,984 - 26,040 - 79,436 = 144,508.$$

---

## 3. Synthetic Controls (`/work/measurement/controls.py`)

Ten synthetic controls (`9` controls in `results` dictionary: `control_1` through `control_9`, including `control_4b`) were executed via `python3 /work/measurement/controls.py` (output saved in `/work/measurement/controls_output_cache_prep.json`):

1. `control_1_universal_success`: Verifies a 1-move checkmate (`Qb7#`) is recorded as `succeeded=True, longest_mating_moves=1`.
2. `control_2_failing_choice_not_masked`: Selector returns two tied candidates (`Qb7#` checkmate and `Qc7` stalemate). Verifies `succeeded=False` and `failure_types=["stalemate"]`.
3. `control_3_twofold_white_distinct_states_not_threefold`: Forces `BK` between `a8` and `a7` (`WK=c7`, `Q` moving `g6 -> f6 -> g6`) so the starting board occurs a **2nd time** on White's turn with a **different** `MethodMemory`, and then mates on Move 3 (`Qa6#`). Verifies `succeeded=True`, `longest_mating_moves=3`, `has_twofold_board_occurrence=True`, and `failure_types=[]`.
4. `control_4_threefold_across_distinct_method_states`: Advances `MethodMemory.next_rule` on every move while oscillating `Q` between `g6` and `f6`. Verifies claimable 3-fold board repetition is detected on the 3rd board occurrence (`failure_types=["threefold_repetition"]`, `succeeded=False`) without `cycle_in_state`.
5. `control_4b_black_turn_threefold_first`: Reaches a 3rd occurrence of a **Black-to-move** board (`k7/2K5/5Q2/8/8/8/8/8 b - - 1 1`) at ply 9 before any White-to-move position has occurred 3 times. Verifies `succeeded=False`, `"threefold_repetition"` in `failure_types`, and ` b ` in `threefold_event_fen`.
6. `control_5_state_cycle`: Repeats the exact `(board, turn, MethodMemory)` state and continues to the 3rd board occurrence. Verifies both `"cycle_in_state"` and `"threefold_repetition"` are recorded.
7. `control_6_deep_red_continuation_mismatch`: Plays `Qb7#` under rule `B3` (`explicitly_authorizes_mate_here=False`). Verifies `chess_succeeded=True`, `has_continuation_mismatch=True`, and `"B3"` in `continuation_mismatch_rules`.
8. `control_7_starred_violations_and_instruction_gap`: Tests a starred rule (`ZB4`) returning 2 candidates followed by a starred rule (`ZB6`) with `status="true_condition_no_legal_move"` and `instruction_gap=True`. Verifies `has_single_move_violation=True` (`["ZB4", "ZB6"]`), `has_instruction_gap=True`, and `succeeded=False`.
9. `control_8_per_start_jsonl_and_summary_sums`: Tests CLI parsing of `full-run --output-json /work/measurement/full_run_summary_v2.json --save-per-start /work/measurement/per_start_results_v2.jsonl` and verifies mixed-batch JSONL rows and exact integer sums (`successful_cohort_sum_L`, `successful_cohort_denominator`, `all_starts_sum_L`, `all_starts_denominator`).
10. `control_9_bounded_cache_eviction_equivalence`: Compares an unbounded engine (`max_cache_entries=None`, `0` evictions) against a bounded engine (`max_cache_entries=5`, forcing `4` between-start evictions across 6 real KQK starts, plus `max_cache_entries=1` forcing `4` evictions on a 4-start synthetic mixed failure batch). Verifies that all per-start JSONL rows, all semantic summary statistics, `selector_unique_states_evaluated` (`847 == 847`), and all witnesses are **100% identical** between the unbounded and evicted runs.

---

## 4. Limited 6-Position Smoke Test With Forced Evictions (`/work/measurement/smoke_output_cache_prep.json`)

Running `python3 /work/measurement/harness.py smoke --output-json /work/measurement/smoke_output_cache_prep.json --save-per-start /work/measurement/smoke_per_start_cache_prep.jsonl --max-cache-entries 500` forced `3` between-start cache evictions across the 6 smoke starts:
- `smoke_per_start_cache_prep.jsonl` is **byte-for-byte identical** (`diff -u` empty) to the unbounded `smoke_per_start.jsonl` from `bfee5fb`.
- `selector_unique_states_evaluated = 9616`, `successful_cohort_sum_L = 117`, `successful_cohort_denominator = 6`, `successful_cohort_max_L = 45`, `successful_cohort_mean_L = 19.5` are **identical** to the unbounded smoke run.
- No full-domain traversal has been started (`full_run_started = false`).

---

## 5. Intended Commands for Control, Smoke, and Full Run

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
  python3 /work/measurement/harness.py smoke --output-json /work/measurement/smoke_output_cache_prep.json --save-per-start /work/measurement/smoke_per_start_cache_prep.jsonl --max-cache-entries 500
  ```
- **Full-Domain Exhaustive Measurement Command (to be executed ONLY when instructed in the next stage):**
  ```bash
  python3 /work/measurement/harness.py full-run --output-json /work/measurement/full_run_summary_v2.json --save-per-start /work/measurement/per_start_results_v2.jsonl --max-cache-entries 15000
  ```
