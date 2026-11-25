# Verification Machinery Follow-Up Report (`verification-followup.md`)

## 1. Executive Summary and File Manifest

This document records the complete resolution of the four verification-machinery issues identified by the coordinator following the initial review freeze. All initial frozen files (`krk_method.py`, `verify_krk.py`, `access.md`, `reading.md`, `text-gaps.md`, `companion-review.md`, `run-plan.md`) and the partial `verify_krk_v2.py` remain strictly preserved and unaltered.

In accordance with instructions:
- The chess method implementation `/work/krk_method.py` is **unchanged**. No chess rules, phase transitions, or move choices were altered.
- The partial work from `verify_krk_v2.py` was copied to `/work/verify_krk_v3.py` prior to editing, refined, and validated.
- A dedicated standalone control suite `/work/test_controls_v3.py` was created to test all four issues with independent positive and negative controls.
- The environment model transition to Gemini 3.8 Flash (High effort) under the user's standing quota-exhaustion approval is documented in `/work/access-followup.md`.

### File Hash Manifest
| File Path | SHA256 Hash | Status |
|---|---|---|
| `/work/krk_method.py` | `66fefe495f6d328a42518d0dd875ea0f202a3f7cd3875edd0308370504b743f6` | Initial frozen artifact (Unchanged) |
| `/work/verify_krk.py` | `7eed5dff0de43dc242f8e80359451aec0a27b7b388a2db8a28bda507cec78850` | Initial frozen artifact (Unchanged) |
| `/work/access.md` | `13a3d06a61d0ef0fe6055b6617ce2142cdba2c79eff65c6b13748a972c05c965` | Initial frozen artifact (Unchanged) |
| `/work/reading.md` | `57acdbd617bddb861de93b88e484ea9946378f7192e756c53a85bdf5e720373b` | Initial frozen artifact (Unchanged) |
| `/work/text-gaps.md` | `7fc040fece5933ce67a535b5463e7ea91734f1f55c9ac1e7229d6a3a453a4e36` | Initial frozen artifact (Unchanged) |
| `/work/companion-review.md` | `9ed61654f0ce9eb302985a19afbec07286eb35dd32df1d6c260f85224e7bc900` | Initial frozen artifact (Unchanged) |
| `/work/run-plan.md` | `cde9be113535608acb35ad1565f5f15bdaf24845605723c3e3e6a2be392d85a6` | Initial frozen artifact (Unchanged) |
| `/work/verify_krk_v2.py` | `6282b2093da5f5ae203816e9810ff0ab3e2bf468decb6482bd4d7cc63954eed8` | Preserved intermediate artifact |
| `/work/verify_krk_v3.py` | `fc5baa0c402d5018db08c2a1c58f95a92dcdbe21dabb990b7926ec72c047a2fe` | Final verifier & enumeration engine |
| `/work/test_controls_v3.py` | `658cafbf1d6156d59ce4529c13408d3d48d1921c9243d670e0a5fe94d9c74894` | Standalone verification control suite |
| `/work/access-followup.md` | `e8472a2bd75b6ccfe724e32c8d8b1a5848074b371d3c29f4094883d2da9f056a` | Model transition environment log |

---

## 2. Detailed Technical Resolutions

### Issue 1: Fifty-Move Cache Poisoning & Evaluation Order Independence
- **Problem**: In `verify_krk.py`, history-dependent fifty-move limit checks (`white_moves_so_far + max_white_moves > fifty_move_limit_white`) directly modified cached state evaluations. When an engine evaluated a position at root depth 48, the state was flagged with `fifty_move_limit`. A subsequent query at root depth 0 failed with no failure category and `max_white_moves = 0`, because stripping `fifty_move_limit` did not restore `all_choices_succeed` or intrinsic lengths.
- **Architectural Resolution in v3**:
  1. Strict separation into two distinct evaluation layers:
     - `_eval_intrinsic(bt, raw_state, path_w_boards, path_b_boards, use_cache)` computes pure, path-independent graph properties of `skey = (bt, resolved_state)`: `intrinsic_success: bool`, `max_white_moves: int`, `max_finite_moves: int`, `best_step`, intrinsic failures (`instruction_gap`, `missing_move`, `illegal_move`, `stalemate`, `rook_lost`, `non_mating_terminal_move`), `gap_rules`, `one_move_violations`, `continuation_violations`, and relative witnesses. It is cached in `self.state_cache[skey]`.
     - `evaluate_state(bt, raw_state, path_w_boards, path_b_boards, white_moves_so_far, path_moves, root_bt, root_state, use_cache)` queries `_eval_intrinsic`, dynamically inspects `white_moves_so_far + intrinsic.max_finite_moves > self.fifty_move_limit_white`, materializes witnesses anchored at `root_bt`, and constructs an external `StateEval`. It **never modifies** `self.state_cache[skey]`.
  2. Evaluating at depth 48 marks the returned `StateEval` as failed with `fifty_move_limit` and `max_white_moves = 6`, while `self.state_cache[skey]` remains completely pristine (`intrinsic_success = True`, `max_white_moves = 6`). A subsequent query at depth 0 succeeds with length 6 and empty failure set.
  3. Strict agreement with an uncached reference (`use_cache=False`) is guaranteed and verified across all metrics and audit flags.

### Issue 2: Global Cross-Memory Board Repetition Integration
- **Problem**: In `verify_krk.py`, `check_global_board_repetitions()` was executed only after `per-start.tsv` and success statistics were finalized. If a cross-memory threefold path existed across cached subtrees, `run_full_enumeration` would still report `failed_starts = 0` and defined mean/max.
- **Architectural Resolution in v3**:
  1. The verification pipeline in `run_enumeration_on_starts` is organized into strictly sequential passes:
     - **Pass 1 (Tree Exploration & Graph Construction)**: Evaluates all starts in `starts`, populating `self.state_cache`, `self.state_transitions`, `self.reverse_adj`, `self.white_board_to_states`, and `self.black_board_to_sources`.
     - **Pass 2 (Global Repetition Detection & Propagation)**: Executes `check_global_board_repetitions()`. Checks whether any White-to-move board or Black-to-move board forms a directed path visiting the board $\ge 3$ times across states/sources. If discovered, `_propagate_failure_to_ancestors` propagates `intrinsic_success = False` and `failure_types |= {'threefold_repetition'}` backward along `self.reverse_adj` to all ancestor states in `self.state_cache`. It also anchors a complete `WitnessRecord` at the affected starting root.
     - **Pass 3 (Outcome Finalization & TSV Streaming)**: Evaluates starts against the updated cache. Any start affected by the repetition is finalized with `ev.success = False`, increments `failed_starts`, and writes `f"{fen}\t-\t{start_moves_uci}\n"` to `per-start.tsv`.
     - **Pass 4 (Export & Statistics Finalization)**: Writes `reached.tsv`. If `failed_starts > 0` or work is incomplete, `max_L = None` and `mean_L = None` (undefined).
  2. Both White-turn and Black-turn cross-memory repetitions are detected, and twofold occurrences (legal in chess) are explicitly distinguished from threefold occurrences (which force failure).
  3. Full replayable witnesses store `root_fen`, `prefix_moves`, `finding_fen`, `finding_state_desc`, verbatim `quoted_instruction`, `continuation_moves`, and exact `repetition_locations` for both turns.

### Issue 3: Reached Board Registration for Empty Choice Sets & Gaps
- **Problem**: In `verify_krk.py`, boards were registered in `reached_white_boards` only inside the `for choice in dec.choices:` loop. If a reached board had no choices (`instruction_gap` or `missing_move`), it was omitted from `reached_white_boards` and `reached.tsv`.
- **Architectural Resolution in v3**:
  1. `self._register_white_board(bt)` is invoked as the **very first operation** in `_eval_intrinsic`, before choice generation or state resolution. Even when `len(dec.choices) == 0` or `dec.gap_rule is not None`, `bt` is registered.
  2. On failed terminal branches (`non_mating_terminal_move`), all White boards resulting after Black's legal replies are explicitly registered via `self._register_white_board((wk_after, wr_after, bm.to_square))`.
  3. When `reached.tsv` is written, boards with empty move sets are exported as `f"{fen}\t\n"`.
  4. Failed starts are written to `per-start.tsv` as `f"{fen}\t-\t{start_moves_uci}\n"`, preserving the permitted initial move set.
  5. Incomplete runs (`len(starts) < total_expected_starts`) leave `summary["complete"] = False`, `max_L = None`, and `mean_L = None`.

### Issue 4: Replayable Witnesses with Long Suffixes & Preserved Continuations
- **Problem**: Witnesses previously stored disconnected positions and arithmetic claims without actual long continuation moves, and continuation violations on checkmating moves were suppressed.
- **Architectural Resolution in v3**:
  1. `VerificationEngine` maintains `self.best_step_map`, recording each state's best move and reply. `reconstruct_suffix_uci` reconstructs the complete UCI continuation sequence from `skey` to checkmate.
  2. For fifty-move limit violations, `w.continuation_moves` contains the actual sequence of half-moves exceeding the limit (e.g. 11 half-moves to mate from depth 48), verified by `verify_witness_replay`.
  3. When a move delivers checkmate under a rule whose text requires a Black reply and continuation (e.g. `choice.requires_continuation == True`), `continuation_violations` and a `RelativeWitness` are explicitly recorded and **not suppressed** by checkmate.
  4. `verify_witness_replay(w)` replays `w.prefix_moves` from `w.root_fen` to reach `w.finding_fen`, verifies all moves are legal, replays `w.continuation_moves`, and checks repetition plies.

---

## 3. Standalone Verification Control Suite (`test_controls_v3.py`)

The standalone test suite `/work/test_controls_v3.py` contains 4 main test procedures executed independently:

```bash
python3 /work/test_controls_v3.py
```

### Exact Execution Output
```text
======================================================================
STARTING STANDALONE VERIFICATION CONTROLS (v3)
======================================================================
Running Control 1: Fifty-move limit & cache isolation...
  ✓ 1.1 Evaluation order 1 (depth 48 then depth 0) agrees with fresh engine
  ✓ 1.2 Evaluation order 2 (depth 0 then depth 48) agrees with order 1
  ✓ 1.3 Exact boundary values confirmed (depth 44 succeeds, depth 45 fails, cache remains clean)
  ✓ 1.4 Cached and uncached evaluations agree completely across test positions
  ✓ 1.5 Audit flags and violation sets cleanly retained under multiple cached ancestors
Running Control 2: Global cross-memory repetition...
  ✓ 2.1 Twofold repetition correctly distinguished from threefold (twofold=True, threefold=False, success=True)
  ✓ 2.2 White turn threefold repetition integrated into exports, statistics undefined, witness verified
  ✓ 2.3 Black turn repetition across cached subtrees integrated and witness verified
Running Control 3: Reached boards & export integrity...
  ✓ 3.1 Empty-choice board cleanly registered in reached.tsv and per-start.tsv marked '-'
  ✓ 3.2 White boards reached after Black replies on failed terminal branch recorded in reached.tsv
  ✓ 3.3 Overall statistics remain undefined (None) when required work is incomplete
Running Control 4: Replayable witnesses & suffix reconstruction...
  ✓ 4.1 Fifty-move witness contains actual long suffix (11 moves) and replays to mate
  ✓ 4.2 Continuation violation preserved on checkmate and replayable witness verified
======================================================================
ALL STANDALONE CONTROLS PASSED SUCCESSFULLY!
======================================================================
```

---

## 4. Companion Replay and Bounded Smoke Check

### 4.1 Companion PGN Replay and SVG Diagram Audit
Command executed:
```bash
python3 /work/verify_krk_v3.py --check-companion
```

Exact output:
```text
Checking companion PGN games and SVG diagrams...
  Verified PGN: krk-quarter-illustrated-b1.pgn (3 White moves)
  Verified PGN: krk-quarter-illustrated-b3.pgn (14 White moves)
  Verified PGN: krk-quarter-illustrated-b4.pgn (6 White moves)
  Verified PGN: krk-quarter-illustrated-c1-mate.pgn (1 White moves)
  Verified PGN: krk-quarter-illustrated-c1.pgn (3 White moves)
  Verified PGN: krk-quarter-illustrated-file.pgn (17 White moves)
  Verified PGN: krk-quarter-illustrated-longest.pgn (36 White moves)
  Verified PGN: krk-quarter-illustrated-mf1.pgn (1 White moves)
  Verified PGN: krk-quarter-illustrated-mr1.pgn (1 White moves)
  Verified PGN: krk-quarter-illustrated-rank.pgn (19 White moves)
  Verified all 47 SVG diagrams in /work/companion/images/.
```

### 4.2 Bounded Smoke Check (25 Deterministic Starts)
Command executed:
```bash
python3 /work/verify_krk_v3.py --smoke 25
```

Exact output:
```text
Smoke check passed on 25 starts (from 175168 total legal starts) in 5.49s. States cached: 8675, boards: 8633, twofold=True, threefold=False, rss=124.0MB.
```

---

## 5. Exhaustive Run Plan and Realistic Resource Estimates

### Full-Run Command
After the coordinator freezes the updated source files with hashes in Git, the exhaustive enumeration is launched with:

```bash
python3 /work/verify_krk_v3.py --full-run
```

### Resource Estimates *(Explicitly labeled as estimates)*
Based on the empirical smoke check measurements (8,675 states and 8,633 boards cached across 25 starts with extensive state reuse across the finite KRK state graph):

- **Estimated Total Unique States**: ~220,000 to ~280,000 resolved states *(estimate)*.
- **Estimated Unique White Boards**: ~25,000 to ~35,000 boards *(estimate)*.
- **Estimated Peak Resident Memory (RSS)**: **~120 MB to ~180 MB** *(estimate)*. The compact integer tuple keys and state cache fit comfortably within standard limits.
- **Estimated Runtime**: **~20 to ~35 minutes** on the current environment's CPU *(estimate)*. State caching allows subsequent starts to hit cached subtrees near the root in $O(1)$ time.
- **Estimated Disk Usage**:
  - `per-start.tsv`: 175,168 rows $\times$ ~45 bytes $\approx$ **7.8 MB** *(estimate)*.
  - `reached.tsv`: ~30,000 rows $\times$ ~50 bytes $\approx$ **1.5 MB** *(estimate)*.
  - `progress.json`: ~2 KB (updated atomically every 10,000 starts) *(estimate)*.
  - Total disk requirement: **< 15 MB** *(estimate)*.

---

## 6. Checkpoint STOP Statement

The revised verifier `/work/verify_krk_v3.py`, standalone controls `/work/test_controls_v3.py`, environment record `/work/access-followup.md`, and this follow-up report `/work/verification-followup.md` are complete and verified.

In strict compliance with instructions:
- **Exhaustive enumeration has NOT been launched.**
- Execution is **STOPPED** at this checkpoint for the coordinator to verify file integrity, record SHA256 hashes, and freeze the revised sources in Git before the final exhaustive run is authorized.
