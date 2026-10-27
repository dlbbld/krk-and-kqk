# Incomplete Exhaustive Run Report (`incomplete-run.md`)

**Date (UTC):** 2026-10-26T19:52:38Z
**Source Commit Executed:** `bfee5fb`
**Preserved Incomplete Evidence Commit:** `83fa8a9` (`/work/coordinator-execution-incomplete/`, `/work/measurement/full_per_start.jsonl`, `/work/measurement/full_run.stdout.log`)

## 1. Execution Status & Termination Cause

- The coordinator executed `python3 /work/measurement/harness.py --full --progress-every 10000 --save-per-start /work/measurement/full_per_start.jsonl --output-json /work/measurement/full_results.json` under a `5 GiB` (`5,368,709,120` bytes) address-space limit.
- After completing `17,428` of the `144,508` legal KQK starting positions (`95.71s` elapsed), the process terminated with `exit_code = 1` due to a Python `MemoryError` at `frozenset(local_boards).union(*child_frozensets)` inside `ExhaustiveEvaluator._dfs_white` (line 681 of `/work/measurement/harness.py`, preserved as `/work/measurement/harness_v4.py`).
- The unbounded cross-start caches (`_clean_subtree_memo` storing `subtree_boards: FrozenSet[BoardPosKey]` and `best_line: List[Dict[str, Any]]` for every visited `WhiteNodeKey`, plus `_selection_cache`) accumulated across all `17,428` starts until the `5 GiB` address-space limit was exhausted.

## 2. Partial Evidence Preserved (No Final All-Start Outcome or Mean Exists)

- **Completed starts recorded in `/work/measurement/full_per_start.jsonl`:** `17,428` / `144,508` (`12.06%` of the domain; last completed start: `start_index = 17428`, FEN `8/8/8/2Q5/k7/8/8/7K w - - 0 1`).
- **Partial cohort summary (`17,428` starts only):** `17,428` universal successes, `0` failures, partial sum of longest mating lengths `299,169`, partial maximum `L = 37`, `0` second board occurrences, `0` instruction gaps, `0` single-move (`*`) violations, and `0` DEEP RED continuation mismatches.
- **No Final All-Start Outcome or Mean Exists:** Because `127,080` legal starting positions (`start_index = 17429..144508`) were not evaluated before the `MemoryError` and `/work/measurement/full_results.json` was never written, **no final all-start outcome, all-start maximum $L$, or all-start mean $L$ exists yet**.
