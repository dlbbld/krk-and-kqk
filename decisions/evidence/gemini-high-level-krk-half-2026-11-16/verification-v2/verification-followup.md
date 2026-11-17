# Measurement-Quality Follow-Up Audit (`verification-followup.md`)

## 1. Preservation of Frozen Artifacts
All initial checkpoint files—including `/work/krk_method.py`, `/work/run_enumeration.py`, `/work/verify_examples_and_companion.py`, `/work/access.md`, `/work/reading.md`, `/work/text-gaps.md`, `/work/companion-review.md`, and `/work/run-plan.md`—as well as all supplied project inputs (`/work/prompt.md`, `/work/method.md`, `/work/companion/`, `/work/chess/`) have been kept unchanged.

No error was found in `/work/krk_method.py` against our frozen reading of `/work/method.md`. The audited measurement and verification engine is provided in `/work/run_enumeration_v2.py`, accompanied by the standalone executable control suite in `/work/test_verification_controls.py`.

---

## 2. Diagnosis and Resolution of the 7 Verification Concerns

### Concern 1: Explicit Move Legality, Missing Moves, and Non-Masking of Sibling Failures
- **Diagnosis in `run_enumeration.py`:**
  1. `run_enumeration.py` (lines 214–224) assumed every `SelectedMove` returned by `get_permitted_moves` was legal and directly encoded `(wk, wr, bk)` from `mv.from_square` and `mv.to_square` without checking `mv in board.legal_moves`.
  2. In `run_enumeration.py` (lines 278–279), a state returning zero moves without an `InstructionGap` was conflated into `"instruction_gap"` rather than distinguished as `"missing_move"`.
  3. **Critical sibling-masking bug in `run_enumeration.py` (lines 325–355 and 364–388):** In the topological evaluation loop, `if w_fail_reasons[w_key]: w_longest[w_key] = None; else: ...` skipped iterating over outgoing edges whenever a node already had an immediate failure reason (such as an immediate `"stalemate"` or `"illegal_move"` on one choice). Consequently, if Choice A failed immediately with `"stalemate"` while Choice B failed on Black's reply with `"loss_of_rook"`, the child failure reason `"loss_of_rook"` was never propagated via `w_fail_reasons[w_key].update(b_fail_reasons[b_key])`! The same `if/else` skip existed for Black states (`if b_fail_reasons[b_key]:`).
- **Resolution in `run_enumeration_v2.py`:**
  1. Every `SelectedMove` is explicitly checked against `legal_moves_set = set(board.legal_moves)` and `mv.from_square in (wk, wr)`. Any illegal move produces a `WhiteEdge(is_illegal=True)` and records `"illegal_move"` on the state.
  2. Empty `res.moves` without `res.gaps` is recorded as `"missing_move"`, distinct from `"instruction_gap"`.
  3. During topological propagation on both White and Black states, all outgoing edges are unconditionally inspected so that every failure reason across all sibling choices and child branches is unioned into `w_fail_reasons` / `b_fail_reasons` and propagated to all ancestor starts.

### Concern 2: Both-Turn Board Repetition (Twofold vs. Threefold), Cycles, DAG Pruning Validation, and Fifty-Move Requirement
- **Diagnosis in `run_enumeration.py`:**
  1. `_check_board_repetitions` returned only a global boolean after `successful_starts` and `w_longest` had already been finalized, so threefold repetitions did not fail affected starts or set `L(s) = -` in `per-start.tsv`.
  2. `_check_board_repetitions` used hardcoded phase/pointer ordering rules (`state_can_precede_w` / `state_can_precede_b`) and only inspected `multi_w_3` / `multi_b_3`, leaving `has_twofold` uncomputed on boards with 2 states and providing no unpruned reference mode.
  3. `run_enumeration.py` did not check whether `L(s) > 50` (`halfmove_clock >= 100` from a zero-clock start).
- **Resolution in `run_enumeration_v2.py`:**
  1. `_audit_board_repetitions` audits actual board history on **both White's turns and Black's turns**, distinguishing **twofold repetition** (`u_1 ->+ u_2`, same board and side to move occurring twice) from **threefold repetition** (`u_1 ->+ u_2 ->+ u_3` or a directed cycle, same board and side to move occurring three times).
  2. Instead of phase-specific pruning heuristics, `run_enumeration_v2.py` computes two **domain-independent, mathematically exact DAG invariants** during the bottom-up topological pass over the acyclic subgraph:
     - `reach_mask_w` / `reach_mask_b`: exact bitmask of `MethodState`s reachable in $\ge 1$ plies from each state.
     - `max_plies_w` / `max_plies_b`: exact maximum number of plies to a terminal leaf from each state (every directed edge in the DAG strictly decreases `max_plies` by at least 1, so a path of $\ge k$ plies from $x$ to $y$ exists only if $\text{max\_plies}[x] \ge \text{max\_plies}[y] + k$).
  3. `run_enumeration_v2.py` also supports `--no-dag-pruning` (`use_dag_pruning=False`), which runs a completely unpruned BFS reference across all multi-state boards. Control 3 validates that `use_dag_pruning=True` and `use_dag_pruning=False` produce identical twofold and threefold repetition sets and witnesses across cyclic graphs, acyclic White-turn and Black-turn repetition graphs, and real 50-start KRK subgraphs.
  4. Any start that can reach a threefold repetition (or a cycle) has `"threefold_repetition"` (and `"non_terminating_cycle"` if cyclic) propagated to its failure reasons and `L(s)` set to `None` (`-` in `per-start.tsv`).
  5. Any start with a mating line exceeding `max_white_moves` (default `50`, where `halfmove_clock` reaches `100` before checkmate) is failed with `"fifty_move_exceeded"` (tracked via `w_any_mating_max_l` so it is never masked even if another branch from the same start fails for a different reason).

### Concern 3: All-Start vs. Successful-Cohort Statistics and Continuation-Compliance Separation
- **Diagnosis in `run_enumeration.py`:**
  - `run_enumeration.py` averaged `L(s)` over `successful_starts` while labelling the `measurement.md` table rows simply as `Maximum L(s)` and `Mean L(s)`.
- **Resolution in `run_enumeration_v2.py`:**
  1. `all_starts_max_l` and `all_starts_mean_l` are defined **only** when `successful_starts == num_starts_examined` and `complete == True`. Whenever any start fails, `measurement.md` explicitly reports `Undefined across all starts (K failed)` and reports the successful-cohort figures (`cohort_max_l`, `cohort_mean_l`) with an explicit `(successful cohort n=...: max=..., mean=...)` label. If the run is incomplete, both cells are left empty as required by `prompt.md`.
  2. `AnalysisResult` and `measurement.md` also compute and report a separate **strict continuation-text compliance cohort** (`strict_continuation_successful_starts`, `strict_continuation_cohort_max_l`, `strict_continuation_cohort_mean_l`) that excludes any start capable of reaching a move that ends the game under a rule whose text requires a Black reply and a continuation.

### Concern 4: Distinct Continuation Endings, Affected-Start Accounting, and True Reachable Prefix Witnesses
- **Diagnosis in `run_enumeration.py`:**
  1. Line 226 placed both `is_cm` (checkmate) and `is_sm` (stalemate) into `continuation_mates`.
  2. Witness generation in `_write_measurement_md` lacked witnesses for failures, gaps, and one-move violations, lacked affected-start counts for rule-level findings, and printed `1. {sm.move.uci()}:{sm.rule}` as if every witness occurred at move 1.
- **Resolution in `run_enumeration_v2.py`:**
  1. Terminal checkmates under continuation-requiring rules (`cont_checkmates_by_rule`) and terminal stalemates under continuation-requiring rules (`cont_stalemates_by_rule`) are stored, counted, and reported in separate collections.
  2. During BFS exploration, `parent_w` and `parent_b` record the incoming transition from the parent state. `_reconstruct_prefix_to_w` and `_reconstruct_prefix_to_b` reconstruct the exact move-by-move game prefix from the move-1 starting position (`pointer=START`) to the witness state at move $k$, computing the exact `witness_move_number = k` and `halfmove_clock` for the witness FEN.
  3. `_backward_reachable_starts` computes the exact set of affected starting positions for every failure type, instruction-gap rule, one-move `(*)` violation rule, continuation-checkmate rule, continuation-stalemate rule, twofold repetition, and threefold repetition.
  4. **Important correction to pre-enumeration manual observation in `text-gaps.md` discovered by Control 2B-1:**
     In our initial pre-checkpoint reading (`text-gaps.md` Section 2.2), we manually traced `7k/8/6K1/8/8/8/7R/8 w - - 0 1` (`Kg6, Rh2, kh8` -> `1. Rh7+` under `1.1`) and `7k/8/6K1/8/8/8/8/6R1 w - - 0 1` (`Kg6, Rg1, kh8` -> `1. Rh1+` under `1.3`) as checkmates on move 1. When tested in Control 2B-1 with `run_enumeration_v2.py`, `python-chess` showed that in both positions Black has the legal escape move `1... Kg8` (`g8` is 2 squares from `Kg6`), so neither move is checkmate! Moreover, a geometric proof confirms that no Phase 1 rule (`1.1`–`1.4`) can ever deliver checkmate in any legal KRK position (because `1.1` requires at least one separating line between the kings, leaving `|wk - bk| >= 2` along that axis so `bk` always has an adjacent escape square along the edge; and for a corner move in `1.2`–`1.4` such as `Ra8#` against `kh8` to be mate, White's king must stand on `g6` or `h6` to cover `g7` and `h7`, in which case `a7` is always an unobstructed separating rank so `1.1` selects `Ra7` before `1.2`–`1.4` can be reached). We will update `text-gaps.md` after the post-freeze run to reflect this verified result.

### Concern 5: Dynamic Starting-Count Derivation and `reached.tsv` Completeness for Empty Move Sets
- **Diagnosis in `run_enumeration.py`:**
  1. `_write_measurement_md` embedded hardcoded strings (`249,984`, `26,040`, `48,776`) in the report text.
  2. When writing `reached.tsv` (line 471), `if pairs:` skipped any reached White board whose permitted move set was empty.
- **Resolution in `run_enumeration_v2.py`:**
  1. `enumerate_legal_starts_with_stats()` dynamically counts every quantity during the $64 \times 64 \times 64$ enumeration loop (`total_distinct_triples`, `bk_corner_squares`, `bk_edge_non_corner_squares`, `bk_interior_squares`, `adj_king_pairs_corner`, `adj_king_pairs_edge`, `adj_king_pairs_interior`, `excluded_adjacent_kings`, `non_adjacent_triples`, `excluded_black_in_check`, and `legal_starts_count`), asserts exact additive conservation, and populates the `measurement.md` derivation directly from those live counters.
  2. `reached_white_boards` records every `pos_id` visited with White to move (whether or not `res.moves` is empty), and `write_outputs` writes a line `f"{fen}\t{' '.join(tokens)}\n"` for every `pos_id in reached_white_boards`.

### Concern 6: Incremental Progress, Atomic Output Retention, and Resource Estimation
- **Resolution in `run_enumeration_v2.py`:**
  1. Logs timestamped progress every `25,000` White states (or every `5.0` seconds) and atomically updates `/work/enumeration-progress.json` across phases (`IN_PROGRESS_START_ENUM`, `IN_PROGRESS_BFS`, `IN_PROGRESS_TOPO`, `IN_PROGRESS_REPETITION`, `WRITING_OUTPUTS`, `COMPLETE` / `INCOMPLETE_SAVED`).
  2. Uses `_atomic_write_text` (writing to `<file>.tmp`, flushing + `os.fsync`, and `os.replace`) for all outputs. If a run is incomplete (`--max-states` or `--time-limit-sec`), TSV files are written to `.partial` filenames and `measurement.md` explicitly records `Exhaustive run complete? | No (...)` with empty `Maximum L(s)` and `Mean L(s)`.
  3. **Resource Estimate & Full-Run Command:**
     - Based on bounded profiling (`50` starts explored `3,120` White states and `4,361` Black states in `0.55s`), the full `175,168`-start enumeration will reach approximately `300,000–450,000` White states and `350,000–500,000` Black states.
     - **Estimated wall-clock time:** `45–90 seconds` on a single CPU core.
     - **Estimated peak memory (RSS):** `~180–260 MB`.
     - **Reproducible full-run command:**
       ```bash
       python3 /work/run_enumeration_v2.py --full
       ```

### Concern 7: Standalone Positive and Negative Controls (`/work/test_verification_controls.py`)
We created `/work/test_verification_controls.py` with 5 control suites covering 12 positive and negative controls:
- **Control 1 (`test_control_1_failures_legality_and_caching`):**
  - *1A:* Illegal move (`d6d7`) injected alongside a legal mating move (`a7a8#`) $\rightarrow$ start fails with `illegal_move`, `L(s) = -`, all-start stats undefined.
  - *1B:* Immediate stalemate (`b2b7`) + delayed rook loss (`b2b8` followed by `a8b8`) + checkmate (`b2a2#`) from the same start $\rightarrow$ both `stalemate` and `loss_of_rook` are recorded without masking.
  - *1C:* Direct vs. cached `black_board_cache` paths reaching the same Black position `(Ka1, Rb3, kc4)` under different `MethodState`s (`2.R1` and `2.F1`) $\rightarrow$ both starts fail with `loss_of_rook`.
  - *1D:* Injected `InstructionGap` (and empty move set) at move 2 after `1. a2a3:2.R4 c3b4` $\rightarrow$ backward propagation marks the move-1 start as affected, the witness records `witness_move_number = 2` with prefix `1. a2a3:2.R4 c3b4`, and `reached.tsv` includes the move-2 board with an empty move column (`FEN\t\n`).
- **Control 2 (`test_control_2_one_move_and_continuation_audits`):**
  - *2A:* Injected 2-move violation on `(*)` rule `2.R3` at move 2 $\rightarrow$ recorded in `one_move_states_by_rule["2.R3"]` with move-1 prefix witness and affected-start count.
  - *2B-1 (Positive):* Real KRK starts `Kg6, Rh2, kh8` (`1.1`) and `Kg6, Rg1, kh8` (`1.3`) $\rightarrow$ verified as non-terminal checks (`1... Kg8` legal), 0 continuation endings.
  - *2B-2 (Negative):* Injected checkmate under rule `1.3` and injected stalemate under rule `1.2` $\rightarrow$ recorded in separate `cont_checkmates_by_rule["1.3"]` and `cont_stalemates_by_rule["1.2"]` collections; `strict_continuation_successful_starts` excludes the `1.3` continuation-checkmate start.
- **Control 3 (`test_control_3_repetitions_cycles_and_pruning_validation`):**
  - *3A:* Direct rook-shuttling cycle (`a7 <-> b7`) $\rightarrow$ caught by both cycle detection and threefold repetition in both pruned and unpruned modes; start fails.
  - *3B-1:* Acyclic twofold-only board repetition (`START -> 1.1 -> PHASE_2_ENTER`) that then mates $\rightarrow$ `has_twofold=True`, `has_threefold=False`, start succeeds; pruned and unpruned modes match.
  - *3B-2:* Acyclic White-turn threefold board repetition across 3 distinct `MethodState`s (`START -> 1.1 -> PHASE_2_ENTER -> 2.R1 -> 2.R5_POST_CHECK`) in a pure DAG (0 cycles) $\rightarrow$ `has_threefold=True`, start fails with `threefold_repetition` (`L = -`); pruned and unpruned modes match.
  - *3B-3:* Acyclic Black-turn-only threefold board repetition across 3 distinct `MethodState`s (`1.1 -> 2.R1 -> 2.F1`) where all 5 White boards along the path are distinct $\rightarrow$ caught on Black's turn (`threefold_repetition:black_turn`), start fails; pruned and unpruned modes match.
  - *3C:* 50-start real KRK subgraph $\rightarrow$ `use_dag_pruning=True` and `use_dag_pruning=False` produce identical `twofold_affected_starts`, `threefold_affected_starts`, and `start_l_values`.
- **Control 4 (`test_control_4_fifty_move_boundary`):**
  - Exact boundary test on Game 9 start (`L = 6`): `max_white_moves = 6` succeeds (`L = 6`), while `max_white_moves = 5` fails with `fifty_move_exceeded` (`L = -`) and records the 6-move witness line.
- **Control 5 (`test_control_5_undefined_stats_incomplete_run_and_dynamic_counts`):**
  - *5A:* Mixed cohort (1 success + 1 failure) $\rightarrow$ `all_starts_max_l` and `all_starts_mean_l` are `None` (`Undefined across all starts (1 failed)` in `measurement.md`), while successful-cohort stats are reported separately.
  - *5B:* Incomplete run (`max_states=3`) $\rightarrow$ `measurement.md` leaves `Maximum L(s)` and `Mean L(s)` empty, marks `Exhaustive run complete? | No (...)`, and writes `.partial` TSV files.
  - *5C:* Dynamic start enumeration verifies `249,984 - 26,040 - 48,776 = 175,168` from the live loop counters.
