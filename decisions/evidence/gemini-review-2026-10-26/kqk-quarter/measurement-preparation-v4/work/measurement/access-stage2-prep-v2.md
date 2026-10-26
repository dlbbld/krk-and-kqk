# Stage 2 Measurement Preparation Follow-Up: Access & Provenance Addendum (`access-stage2-prep-v2.md`)

**Date (UTC):** 2026-10-26T19:40:57Z
**Stage:** Stage 2 Preparation Follow-Up (`full_run_started=false`)
**Prior Preparation Commit:** `1113a92` (following Stage 1 commit `c52a48e88e4461609b2728f75158ed02f9b3d063`)

---

## 1. Model, Effort & Isolation Status

- **Model / Effort:** `Gemini 4 Argon` at `HIGH` effort (`1.00`). No other model (`Flash`, `Flash-Lite`, `Pro`, or any subagent) was invoked.
- **Isolation:**
  - All Stage 1 files in `/work/` remain frozen and read-only (`prompt.md`, `instructions.md`, `reading.md`, `kqk.py`, `games.md`, `usability.md`, `access.md`, `first-stage-errata.md`, `games-supplement.md`, `access-supplement.md`).
  - No author code, tests, external repositories, prior reviews, or exhaustive measurement results were mounted or accessed.
  - No Internet searches (`search_web`) or subagent delegations (`invoke_subagent`) were used.

---

## 2. Exact Reporting-Only Revision Relative to Commit `1113a92`

1. **Preservation of Prior Preparation Files:**
   - Before making any edits, the exact files from commit `1113a92` were preserved under distinct names:
     - `/work/measurement/harness_v3.py` (`268ea4adb428ecc04155949322dd64813e6a556dae145e66e6d4abad633e355a`)
     - `/work/measurement/controls_v4.py` (`ff0713c253d3e32551d30e6de52456eda2b8552aff0d9ae6c1b34c49cd902f19`)
     - `/work/measurement/controls_output_v1.json` (`2681fac493cd7b21ed46f16ab306cfb1a5d23e59b109d21fb2a9437950eeca8c`)
     - `/work/measurement/measurement-plan_v1.md` (`da9184da6de06e5be4e28fd4530b8331e75716dd896a77a968ed059db28a3ab6`)
     - `/work/measurement/measurement-ready_v1.json` and `/work/measurement-ready_v1.json` (`3c49af1a182db45b32d4e3b4567a4270731d0acfdb04ac7f305735fa2ba170ff`)
     - `/work/measurement/access-stage2-prep.md` (`e530dc5c4917a76b9ef215e2e2ca5ba4e2c1a8993aac25f30eb763d873bbbe1a`)

2. **What Changed in `/work/measurement/harness.py` (`71042fa813eb8fa758e34834c38d60072f18b4e419d48fe6534ea6985815839d`):**
   - Verified via `diff -u /work/measurement/harness_v3.py /work/measurement/harness.py` that lines 1–734 (`enumerate_legal_kqk_starts`, `check_phase_exit_state`, `StartEvalSummary`, `_SubtreeMemo`, `ExhaustiveEvaluator`, and `_dfs_white`) are **100% byte-for-byte unchanged**.
   - Added `build_per_start_record(start_index: int, s_res: StartEvalSummary) -> Dict[str, Any]` and `--save-per-start PATH` in `main()`, writing and flushing one JSONL record per evaluated start (`start_index`, `start_fen`, `success`, `longest_white_moves`, `failure_categories`, `has_instruction_gap`, `instruction_gap_rules`, `has_star_violation`, `star_violation_rules`, `has_continuation_mismatch`, `continuation_mismatch_rules`, `second_board_occurrence_seen`, `threefold_repetition_seen`).
   - Added `all_start_denominator`, `successful_cohort_total_longest_sum` (exact integer sum of `longest_white_moves` over universally successful starts), `failed_start_length_treatment`, `per_start_jsonl_path`, and `per_start_records_written` to the summary JSON while keeping all existing aggregate fields and witnesses unchanged.
   - **Disclosure on `_clean_subtree_memo` and per-start flags:** Because `_clean_subtree_memo` only caches subtrees that universally succeed with no internal second occurrence (`all_succeed and not had_second_occ`) and is only reused when disjoint from ancestor boards and within 50 moves, `success`, `longest_white_moves`, `failure_categories`, `has_instruction_gap`, `second_board_occurrence_seen`, and `threefold_repetition_seen` are always exact for every start. On a `_clean_subtree_memo` cache hit, `memo.deep_red_events` and `memo.one_move_events` replay the root node's events (`local_deep_red_events`, `local_one_move_events`) stored in `_SubtreeMemo` by `harness_v3.py`, which was kept untouched to avoid any change to `_dfs_white`.

3. **What Changed in `/work/measurement/controls.py` (`85dd2d5be5d01810ef0cf1a5cf456025ec2941a335829178e1d2281a453c7397`):**
   - Added assertions verifying `harness.build_per_start_record(...)` across all 6 controls (universal success, failing tied choice, 2nd occurrence continuation to mate, 3rd occurrence on White's turn, 3rd occurrence on Black's turn, and DEEP RED / `*` violation / instruction gap).
   - Verified passing in `/work/measurement/controls_output.json` (`f2bbf99dd5c4dec40504332fe1ba426379da1ffc279689df6431a709c5355a1c`).

4. **Limited Smoke Verification (`--limit 25`):**
   - Ran `python3 /work/measurement/harness.py --limit 25 --save-per-start /work/measurement/smoke_limit_25_v4_per_start.jsonl --output-json /work/measurement/smoke_limit_25_v4.json`.
   - Verified 25 valid JSONL rows (`start_index = 1..25`), `successful_cohort_total_longest_sum = 548`, `successful_cohort_denominator = 25`, `successful_cohort_mean_L = 21.92`.

---

## 3. Provider / CLI Stream Status Disclosure

- Earlier turns experienced CLI/provider stream interruptions (`"The stream was interrupted"`, CLI result status `ERROR` despite exit code `0`) and server-restart `<SYSTEM_MESSAGE>` notices (most recently at `2026-10-26T19:35:47Z`). All files and intermediate artifacts are preserved intact on disk.

---

## 4. Full-Run Status

- **`full_run_started`:** `false`
- No full-domain traversal (`144,508` legal positions) or background full run has been started.
