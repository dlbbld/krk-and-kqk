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
3. **Separate Auditing of All Required Categories:**
   - **Chess-outcome failures:** `instruction_gap`, `illegal_move`, `stalemate`, `queen_lost`, `threefold_repetition_white_turn`, `threefold_repetition_black_turn`, `fifty_move_limit`.
   - **DEEP RED instruction/continuation mismatches:** Checks both rule-level continuation mismatches (`cand.deep_red_mismatch`) and phase `Exit state` compliance (`check_phase_exit_state`) whenever a phase is left.
   - **One-move (`*`) claim violations:** Records every reached position where a `*`-marked rule (`ZB1, ZB2, ZB3, ZB5, R1, L1, L2, M2`) supplies `0` or `>1` candidates.
   - **Instruction-gap results:** Records every position where `res.is_instruction_gap` is `True` (or `candidates` is empty), naming the rule and witness line.

---

## 3. Incomplete Run of `bfee5fb` (`83fa8a9`) and Bounded Between-Start Cache Eviction

1. **Incomplete Execution of `bfee5fb` (Documented in `incomplete-run.md`):**
   - Coordinator execution of commit `bfee5fb` (`harness_v4.py`) under a `5 GiB` (`5,368,709,120` bytes) address-space limit completed `17,428` of `144,508` starts (`95.71s`) before raising `MemoryError` at `frozenset(local_boards).union(*child_frozensets)` inside `_dfs_white`.
   - Each cached `_SubtreeMemo` stores `subtree_boards: FrozenSet[BoardPosKey]` and `best_line: List[Dict[str, Any]]` (~45–50 KB per entry). Across 8 `wk` squares (`17,428` starts), unbounded accumulation of `_clean_subtree_memo` and `_selection_cache` reached ~100,000 entries and exhausted the `5 GiB` limit.

2. **Conservative Bounded Between-Start Cache Eviction (`DEFAULT_MAX_CACHE_ENTRIES = 20000`):**
   - `ExhaustiveEvaluator` now accepts `max_cache_entries: Optional[int] = 20000` (and CLI `--max-cache-entries INT`, `0` for unbounded).
   - **Strictly Between Completed Starts:** Recursive evaluation inside `_dfs_white` is untouched. Only at the end of `evaluate_start(board, initial_state)`—after the root `_dfs_white` call has completely returned and `StartEvalSummary` is finalized—`_maybe_evict_caches_between_starts()` checks whether `len(self._clean_subtree_memo) >= self.max_cache_entries` or `len(self._selection_cache) >= self.max_cache_entries`. When reached, both dictionaries are cleared and `gc.collect()` is invoked.
   - **Memory Headroom:** Even worst-case Phase 1 starts add at most ~12,900 entries (~500 MB) during a single `evaluate_start` call. With a between-start threshold of `20,000` entries (~750 MB), peak active entries during any start are bounded below ~33,000 (~1.2–1.4 GiB RSS), keeping address-space usage well below the `5 GiB` limit while retaining full cross-start reuse within each `wk` square (~2,258 starts per `wk` square).
   - **Honest Cache & State Telemetry (`cache_telemetry`):** The summary JSON reports `max_cache_entries_threshold`, `between_start_cache_evictions`, `peak_active_clean_subtree_memo_entries`, `peak_active_selection_cache_entries`, `final_active_clean_subtree_memo_entries`, `final_active_selection_cache_entries`, `cumulative_clean_subtree_memo_inserts_including_post_eviction`, `cumulative_clean_subtree_memo_hits`, `cumulative_selection_cache_inserts_including_post_eviction`, and `cumulative_selection_cache_hits`.

3. **Why Results Are Identical With and Without Between-Start Eviction (Plus Transparent Disclosures):**
   - **Exact Equivalence of Outcomes, Lengths, Failures, Gaps, and Repetition Indicators:**
     - `_selection_cache` caches `selector_fn(board, state)`, which is a pure deterministic function of `WhiteNodeKey`.
     - `_clean_subtree_memo` caches a subtree only when `all_succeed = True` (zero failures and zero instruction gaps in the subtree) and `had_second_occ = False` (no repeated board inside the subtree), and is reused only when `memo.subtree_boards` is disjoint from the caller's ancestor `path_counts` and `white_moves_played + memo.max_remaining_white_moves <= 50`. Under those invariants, re-evaluating a subtree from scratch after a between-start cache eviction cannot trigger a 2nd/3rd board occurrence or 50-move limit and deterministically computes the exact same `success`, `longest_mating_moves`, `failure_types`, `instruction_gaps`, `second_occurrence_seen`, and `build_per_start_record` JSONL output.
   - **Transparent Disclosure 1 (`longest_line_trace` step FEN move counters):**
     - When a cached `best_line` is reused across starts that reach the same `WhiteNodeKey` at different ply depths, `evaluate_start` re-indexes `move_offset = 1..L`, while the raw `fen_before_white` and `fen_after_black` strings inside cached `best_line` steps retain the trailing halfmove clock and fullmove number from the start that first cached that subtree (discovered and preserved in `controls_v6.py` / `controls_v6_failed.log`). The board placement and active turn (`fen.split()[:4]`), moves (`white_uci`, `white_san`, `black_uci`, `black_san`), rules, phases, states, and formatted PGN (`format_line_as_pgn`) are 100% identical.
   - **Transparent Disclosure 2 (`_SubtreeMemo` local vs. descendant audit event list):**
     - Because `_dfs_white` was kept unchanged per instructions, `_SubtreeMemo` stores `local_deep_red_events` and `local_one_move_events` recorded at `node_key` itself rather than aggregating events from deeper descendants of a winning subtree. If a winning cached subtree ever contained a `*` violation or `DEEP RED` mismatch at a strictly deeper descendant node (none occurred in the `17,428` starts of `83fa8a9` or in the smoke/control sets), a cache hit at the ancestor would replay only the ancestor's local audit events whereas a fresh traversal after cache eviction would re-traverse the descendant.

---

## 4. Control Suite (`/work/measurement/controls.py`) and Preserved Revisions

`controls.py` tests the harness on 7 synthetic and real controls (`controls_output_v2.json`, `all_controls_passed = true`):
- `control_1_universal_success` through `control_6_deep_red_one_move_and_gap`: Verify universal success, failing tied choice, 2nd occurrence continuation to mate, 3rd occurrence on White's turn, 3rd occurrence on Black's turn, DEEP RED / `*` violation / instruction gap, and per-start JSONL records.
- `control_7_bounded_cache_eviction_equivalence`: Evaluates a 5-start sample (`ZA1`, `ZB2->ZB5`, and `valid_starts[:3]`) under `ExhaustiveEvaluator(max_cache_entries=500)` (forcing 3 between-start evictions), `ExhaustiveEvaluator(max_cache_entries=None)` (0 evictions), and preserved `harness_v4.ExhaustiveEvaluator()`, verifying that all per-start JSONL records, PGN lines, move/rule/phase steps, and integer length sums are identical.
- In addition, `smoke_limit_25_v5_per_start.jsonl` (`--limit 25 --max-cache-entries 5500`, triggering between-start eviction) was verified via `cmp` to be byte-for-byte identical to `smoke_limit_25_v4_per_start.jsonl`.

### Preserved Intermediate Versions
All intermediate versions and logs are preserved in `/work/measurement/` (and `/work/`):
- `harness_v1.py`, `harness_v2.py`, `harness_v3.py`, `harness_v4.py` (`bfee5fb`).
- `controls_v1.py` (`controls_v1_failed.log`), `controls_v2.py`, `controls_v3.py`, `controls_v4.py` (`controls_output_v1.json`), `controls_v5.py` (`controls_output.json`), `controls_v6.py` (`controls_v6_failed.log`), `controls_v7.py`, and `controls_output_v2.json`.
- `measurement-plan_v1.md`, `measurement-plan_v2.md`, `measurement-ready_v1.json`, `measurement-ready_v2.json`.
- `smoke_limit_25.json`..`smoke_limit_25_v5.json` and `smoke_limit_25_v4_per_start.jsonl`, `smoke_limit_25_v5_per_start.jsonl`.
- Frozen incomplete coordinator run (`83fa8a9`): `/work/coordinator-execution-incomplete/`, `/work/measurement/full_per_start.jsonl`, `/work/measurement/full_run.stdout.log`, and `/work/measurement/incomplete-run.md` (`/work/incomplete-run.md`).

---

## 5. Intended Commands for Control Verification and Full-Domain Execution

- **Control Suite Command:**
  ```bash
  python3 /work/measurement/controls.py
  ```
- **Limited Smoke Test Command (with Forced Eviction & Per-Start JSONL):**
  ```bash
  python3 /work/measurement/harness.py --limit 25 --max-cache-entries 5500 --save-per-start /work/measurement/smoke_limit_25_v5_per_start.jsonl --output-json /work/measurement/smoke_limit_25_v5.json
  ```
- **Intended Full-Domain Exhaustive Measurement Command (using NEW output filenames so partial evidence is preserved):**
  ```bash
  python3 /work/measurement/harness.py --full --progress-every 10000 --max-cache-entries 20000 --save-per-start /work/measurement/full_per_start_bounded.jsonl --output-json /work/measurement/full_results_bounded.json > /work/measurement/full_run_bounded.stdout.log 2>&1
  ```
