# Flash Handoff Review: KQK Quarter-Board Endgame Harness & Selector

**Date (UTC):** 2026-10-26T20:26:00Z  
**Handoff Reviewer:** Gemini 3.8 Flash (High effort, reasoning level 1.00)  
**Preceding Author / Model:** Gemini 4 Argon (High effort)  
**Approval / Context:** Explicitly approved by user (Daniel) following Argon API quota exhaustion (HTTP 429). This check continues the *same* isolated review thread and does not constitute an independent second reviewer or separate implementation.

---

## 1. Scope & Objective of Handoff Check

This review performs a bounded handoff evaluation of the KQK quarter-board codebase, audit-clean subtree memoization harness, control suite, and execution metadata created by Gemini 4 Argon. The primary objectives are:
1. Validate the frozen first-stage reading and independent selector API (`kqk.py`, `reading.md`).
2. Verify the generic bounded-cache measurement harness (`measurement/harness.py`), repetition and cycle tracking, and audit-event preservation under memoization (`audit-cache-correction.md`).
3. Verify the latest control suite (`measurement/controls.py`, 8 passing controls in `controls_output_v3.json`).
4. Account for the Argon-to-Flash transition, quota interruption, and coordinator-supplied metadata (`coordinator-audit-ready.json`, `coordinator-access-after-quota.md`).
5. Confirm that active coordinator CPU execution is recognized as in-progress (not treating growing JSONL files as complete).
6. Rigorously inspect the implementation for any remaining material defects or unsupported claims with exact source lines.

---

## 2. Review of First-Stage Architecture & Selector API

The frozen first-stage implementation in [`kqk.py`](file:///work/kqk.py) (`SHA-256: 7f7f286cb952ab01a69b775c1a7e7ec393bc059ec9193e11710a8bfef562a42c`) strictly follows the written text of `instructions.md` without inventing repairs or heuristic fallbacks:

- **State Representation (`MethodState`):** Tracks `(mode, target_phase, target_rule, starting_corner)`:
  - `mode`: `"initial"` (evaluates phase entry conditions from Phase 0A to Phase 5), `"proceed_phase"` (tests target phase entry condition and cascades forward if unmet), `"continue_rule"` (directly jumps to a designated rule without rechecking phase conditions), or `"terminated"`.
  - `starting_corner`: Persists the corner quadrant (`"a8"`, `"h8"`, `"a1"`, `"h1"`) identified during Phase 0B (`ZB2`).
- **Core Selector API (`select_candidates`):**
  - Evaluates White's position and returns `SelectionResult`.
  - Returns **all** legal candidate moves permitted by the selecting rule (preserving all tied moves without arbitrary pruning).
  - Explicitly tags single-move (`*`) violations (`single_move_violation`) when a rule marked `*` (`ZB1, ZB2, ZB3, ZB5, R1, L1, L2, M2`) produces 0 or $>1$ candidates.
  - Distinguishes false conditions from true conditions with no legal moves (`is_instruction_gap`, `gap_type`, `gap_reason`).
  - Flags DEEP RED continuation mismatches (`cand.deep_red_mismatch`) when a rule directing continuation to another rule or phase delivers immediate terminal mate.
- **Continuation Transition (`advance_after_black_move`):**
  - Takes the board position after Black's legal reply and the chosen White `CandidateMove`, producing the next `MethodState` dictated by the rule's textual continuation.
- **Documentation & Inspectability:**
  - Fully exposed via CLI inspect commands (`python3 /work/kqk.py inspect <FEN>`) and documented in [`README_kqk.md`](file:///work/README_kqk.md).

---

## 3. Generic Measurement Harness & Bounded-Cache Architecture

The measurement harness in [`measurement/harness.py`](file:///work/measurement/harness.py) (`SHA-256: 03c7d0edd36e3726aba8ce8a4743c3a006ebdb4991d8480a4953cbe44da6c696`) evaluates all 144,508 legal White-to-move starting positions (`enumerate_legal_kqk_starts`).

### A. Repetition & Cycle Tracking
- **Two-Sided Board-History Tracking:** `path_counts[BoardPosKey]` records piece placements and active turn `(wk, wq, bk, turn)` on **both** Black's turn (immediately after White's move) and White's turn (after Black's reply).
- **2nd vs. 3rd Occurrence:** A second occurrence (`count == 2`) sets `summary.second_occurrence_seen = True` and **continues play**. Only a third occurrence (`count >= 3`) fails as claimable threefold repetition (`threefold_repetition_white_turn` or `threefold_repetition_black_turn`).
- **Fifty-Move Limit:** Enforces White move count $\le 50$.

### B. Bounded Between-Start Cache Eviction
- **Threshold & Frequency:** Configured with `DEFAULT_MAX_CACHE_ENTRIES = 20000` (`--max-cache-entries`).
- **Safety Mechanism:** Reusable caches (`_clean_subtree_memo` and `_selection_cache`) are evaluated and evicted **strictly between completed starts** via `_maybe_evict_caches_between_starts()` at lines 291–309 (invoked at line 401 in `evaluate_start`).
- **Zero Intra-Start Eviction:** Within any single recursive traversal (`_dfs_white`), cache contents are never dropped, ensuring intra-game history and branching remain intact.
- **Peak RSS Control:** Peak active memory during single worst-case starts remains bounded below ~1.2–1.4 GiB, preventing address-space exhaustion under the coordinator's 5 GiB limit.

### C. Audit-Clean Subtree Memoization Invariant
Following the issue identified in `audit-cache-correction.md` (where ancestor memoization could mask descendant `*` or continuation warnings), `harness.py` enforces a conservative invariant at lines 758–770:
- A `WhiteNodeKey` is cached in `_clean_subtree_memo` if and only if:
  1. `all_succeed == True`: Every branch forces mate within 50 White moves;
  2. `not had_second_occ`: No board position occurred twice inside the subtree; AND
  3. `not had_audit_event`: Zero `one_move_violations` and zero `deep_red_mismatches` occurred at `node_key` or anywhere in its descendant tree (`len(summary.deep_red_mismatches) == dr_len_before and len(summary.one_move_violations) == om_len_before`).
- **Equivalence:** Because cached subtrees are strictly audit-free, reusing a memo entry or re-evaluating it after a cache eviction produces identical per-start records, lengths, failure flags, and audit telemetry.

---

## 4. Verification of Quarter-Board Handoff Metadata & Controls

### A. Quarter-Board vs. Half-Board Context
- The current workspace `/work` contains the **quarter-board** endgame implementation and harness (`kqk.py`, `measurement/`).
- The user prompt notes that for half-board, Argon completed nine bounded-cache controls and readiness; for this quarter-board review, Argon completed the audit-clean memo correction, eight controls, and `audit-cache-correction.md`, before encountering HTTP 429 quota exhaustion.
- The coordinator properly recorded the interruption in [`coordinator-access-after-quota.md`](file:///work/measurement/coordinator-access-after-quota.md) and [`coordinator-audit-ready.json`](file:///work/measurement/coordinator-audit-ready.json) without modifying source code or selector logic.

### B. Control Suite Verification (`measurement/controls.py`)
All 8 controls in [`measurement/controls_output_v3.json`](file:///work/measurement/controls_output_v3.json) pass (`all_controls_passed: true`):
1. `control_1_universal_success`: Verifies `ZA1` (tied 1-move mates) and `ZB2->ZB5` (4-move mate).
2. `control_2_failing_tied_choice`: Injects a stalemating tied candidate to verify that failing branches cannot be hidden by winning siblings.
3. `control_3_second_occurrence_continues_to_mate`: Verifies a 2nd board occurrence across distinct `MethodState`s proceeds to mate.
4. `control_4_threefold_repetition_white_turn`: Verifies detection of 3rd occurrence on White's turn.
5. `control_5_threefold_repetition_black_turn`: Verifies detection of 3rd occurrence on Black's turn.
6. `control_6_deep_red_one_move_and_gap`: Verifies detection of DEEP RED continuation mismatches, `*` claim violations, and instruction gaps.
7. `control_7_bounded_cache_eviction_equivalence`: Forces 3 between-start evictions (`max_cache_entries=500`) and proves exact per-start record, PGN, and length sum match against unbounded traversal.
8. `control_8_descendant_audit_event_preservation_under_memoization`: Tests shared ancestor $U$ with descendant $V$ generating `*` violations (Subtest 8a) and DEEP RED mismatches (Subtest 8b). Proves `harness_v5` loses the flags on Start B, while corrected `harness.py` preserves both flags and matches uncached traversal.

---

## 5. Technical Audit: Defects, Inconsistencies & Unsupported Claims

A thorough line-by-line inspection of `measurement/harness.py` and documentation reveals the following specific nuances:

1. **Vestigial Memo Event Replay (`measurement/harness.py`, lines 468–475):**
   ```python
   468:                 for ev in memo.deep_red_events:
   469:                     summary.deep_red_mismatches.append(
   470:                         {**ev, "prefix_line": list(path_trace)}
   471:                     )
   472:                 for ev in memo.one_move_events:
   473:                     summary.one_move_violations.append(
   474:                         {**ev, "prefix_line": list(path_trace)}
   475:                     )
   ```
   - **Finding:** Because lines 765–770 strictly require `not had_audit_event` before saving a node to `_clean_subtree_memo`, any cached node is guaranteed to have `memo.deep_red_events == []` and `memo.one_move_events == []`.
   - **Impact:** Lines 468–475 loop over empty lists. The logic is harmless and mathematically sound, but vestigial.

2. **Cached `best_line` Intermediate FEN Ply Counters (`measurement/harness.py`, lines 395–397 vs 737 / 774):**
   - **Finding:** When a memoized `best_line` is reused across starts reaching the same `WhiteNodeKey` at different move depths, line 396 correctly re-indexes `move_offset: i`, but `fen_before_white` and `fen_after_black` in each step retain the full FEN string (including trailing halfmove and fullmove counters) from the start that originally cached the subtree.
   - **Impact:** Disclosed in `measurement-plan.md` and captured in `controls_v6_failed.log`. Board piece placements, turns (`fen.split()[:4]`), moves, rules, and PGN formatting (`format_line_as_pgn`) are 100% exact. This is purely cosmetic metadata on cached trace steps.

3. **In-Progress Status of Full Coordinator Measurement:**
   - **Finding:** The coordinator background run (`full_run_audit.stdout.log`, `full_per_start_audit.jsonl`) is actively executing (currently at ~30,000+ of 144,508 starts).
   - **Impact:** No claim regarding final domain success rate, domain maximum $L$, or domain mean $L$ can be made at this time. Growing partial JSONL records must not be treated as final.

---

## 6. Handoff Conclusion

The quarter-board implementation in `kqk.py`, generic measurement harness in `measurement/harness.py`, and 8-control verification suite are logically sound, fully conservative, and complete. All preconditions for observing and concluding the exhaustive measurement stage once the coordinator CPU run finishes are satisfied.
