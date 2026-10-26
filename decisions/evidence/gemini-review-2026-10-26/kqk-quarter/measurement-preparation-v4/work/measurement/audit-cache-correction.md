# Subtree Memoization Audit-Preservation Correction (`audit-cache-correction.md`)

**Date (UTC):** 2026-10-26T20:12:39Z
**Target:** `/work/measurement/harness.py` (preserving prior version as `/work/measurement/harness_v5.py`)

---

## 1. Issue Identified in Prior Subtree Memoization (`harness_v1.py`..`harness_v5.py`)

In `harness_v5.py` (and earlier harness revisions), `ExhaustiveEvaluator._dfs_white` cached a White node `node_key = (wk, wq, bk, mode, target_phase, target_rule, starting_corner)` in `_clean_subtree_memo` whenever:
- `all_succeed == True` (all branches forced checkmate within 50 White moves without chess-outcome failures or instruction gaps), and
- `not had_second_occ` (no board position + side to move occurred twice inside the subtree).

However, `_SubtreeMemo` stored only `local_deep_red_events` and `local_one_move_events` recorded at `node_key` itself, not audit events generated at deeper descendant nodes within `node_key`'s subtree. Consequently, if a winning ancestor node $U$ had no local audit event at $U$, but a deeper descendant $V$ in $U$'s subtree triggered a starred-rule (`*`) violation (`one_move_violations`) or a `DEEP RED` continuation/exit-state mismatch (`deep_red_mismatches`), $U$ was still cached in `_clean_subtree_memo` with empty `one_move_events = []` and `deep_red_events = []`. Any subsequent starting position that reused the memoized entry at $U$ would skip traversing $V$ and lose the `has_star_violation` or `has_continuation_mismatch` audit flag for that start.

---

## 2. Exact Correction and `_clean_subtree_memo` Invariant

Without changing `/work/kqk.py` or any candidate selection, move priority, continuation, board-history/repetition, or 50-move evaluation rule, `ExhaustiveEvaluator._dfs_white` in `/work/measurement/harness.py` now enforces the strict **audit-clean subtree invariant**:

### Exact Invariant for `_clean_subtree_memo`
A node `node_key` is inserted into `_clean_subtree_memo` if and only if its entire game subtree satisfies all three conditions:
1. **`all_succeed == True`:** Every permitted candidate choice and every legal Black reply forces checkmate within 50 White moves (`failure_types` and `instruction_gaps` are empty across the entire subtree).
2. **`had_second_occ == False`:** No board position + side to move `(wk, wq, bk, turn)` occurs a second time anywhere in the subtree.
3. **`had_audit_event == False`:** Zero `one_move_violations` (`*` single-move claim violations) and zero `deep_red_mismatches` (rule-continuation or phase-exit mismatches) occur at `node_key` or at any descendant node in `node_key`'s subtree:
   ```python
   dr_len_before = len(summary.deep_red_mismatches)
   om_len_before = len(summary.one_move_violations)
   ...
   had_audit_event = (
       len(summary.deep_red_mismatches) > dr_len_before
       or len(summary.one_move_violations) > om_len_before
   )
   if (
       all_succeed
       and not had_second_occ
       and not had_audit_event
       and node_key not in self._clean_subtree_memo
   ):
       self._clean_subtree_memo[node_key] = ...
   ```

### Inductive Proof of Exact Audit Preservation
- **Base case (terminal 1-move checkmate nodes):** No recursive `_dfs_white` calls occur. Any `*` violation or `DEEP RED` mismatch at `node_key` appends to `summary.one_move_violations` or `summary.deep_red_mismatches`, making `had_audit_event == True` and preventing `node_key` from entering `_clean_subtree_memo`.
- **Inductive step (internal White node $U$):** By induction, no descendant $W$ of $U$ whose subtree contains an audit event is ever present in `_clean_subtree_memo`. Therefore, during the evaluation of $U$, any child branch containing an audit event at any depth cannot be satisfied by a `_clean_subtree_memo` hit at the root of that branch (while its completely audit-free sub-branches still benefit from memoization) and must traverse down to every descendant that produces an audit event, appending each event to `summary.one_move_violations` or `summary.deep_red_mismatches`. Thus `had_audit_event` at $U$ is `True` if and only if $U$'s subtree contains at least one audit event anywhere within it, and $U$ is cached in `_clean_subtree_memo` if and only if $U$'s entire subtree is 100% free of audit events.
- **Consequence:** Every `_SubtreeMemo` entry in `_clean_subtree_memo` is guaranteed to have zero failures, zero instruction gaps, zero 2nd board occurrences, zero `*` violations, and zero `DEEP RED` continuation mismatches anywhere in its subtree. Reusing a `_clean_subtree_memo` entry (or re-evaluating after a between-start cache eviction) is therefore **unconditionally observationally equivalent** to uncached full DFS for all chess outcomes, mating lengths, failure categories, gap/star/continuation flags, and witness lines.

---

## 3. Negative and Positive Control Verification (`control_8` in `/work/measurement/controls.py`)

`control_8_descendant_audit_event_preservation_under_memoization` constructs two legal starting positions:
- **Start A:** `k1K5/8/8/8/3Q4/8/8/8 w - - 0 1` (`1. Qd5+ Ka7`, forced)
- **Start B:** `k1K5/8/8/8/8/3Q4/8/8 w - - 0 1` (`1. Qd5+ Ka7`, forced)

Both starts transition after 1 move to the shared winning **Ancestor $U$** (`8/k1K5/8/3Q4/8/8/8/8 w`, state `continue_rule='U'`), which has **no** audit event at $U$ itself (`2. Qd6 Ka8`, forced), and transitions to **Descendant $V$** (`k1K5/8/3Q4/8/8/8/8/8 w`, state `continue_rule='V'`), where:
- **Subtest 8a (`star`):** Starred rule `M2*` supplies two checkmating moves (`3. Qb8#` and `3. Qa6#`), triggering `has_star_violation = True` (`star_violation_rules = ["M2"]`).
  - Under old `harness_v5.py` (failed control preserved in `controls_v13.py` / `controls_v13_failed.log`), Start A records `has_star_violation = True`, caches Ancestor $U$, and Start B reuses $U$ and **loses the flag** (`old_rec_b_star["has_star_violation"] == False`).
  - Under corrected `harness.py`, Start A refuses to cache $U$ (`had_audit_event == True`), and Start B **preserves the flag** (`new_rec_b_star["has_star_violation"] == True`, `star_violation_rules == ["M2"]`), matching uncached traversal of Start B (`new_rec_b_star == uncached_rec_b_star`).
- **Subtest 8b (`deep_red`):** Rule `R2` supplies `3. Qb8#` with non-terminal continuation `continue_rule='R1'`, triggering `has_continuation_mismatch = True` (`continuation_mismatch_rules = ["R2"]`).
  - Under old `harness_v5.py`, Start B **loses the flag** (`old_rec_b_dr["has_continuation_mismatch"] == False`).
  - Under corrected `harness.py`, Start B **preserves the flag** (`new_rec_b_dr["has_continuation_mismatch"] == True`, `continuation_mismatch_rules == ["R2"]`), matching uncached traversal of Start B (`new_rec_b_dr == uncached_rec_b_dr`).
