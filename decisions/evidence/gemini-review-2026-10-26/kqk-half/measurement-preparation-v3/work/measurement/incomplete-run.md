# Incomplete Full-Run Record (Commit `bfee5fb` / Artifacts Frozen in Commit `66e0e46`)

## 1. Execution Status: Incomplete (`41,810` / `144,508` Starts Completed)
- **Harness Version Executed:** Commit `bfee5fb` (`/work/measurement/harness.py`, `SHA-256: 152756b385e9b7ed894342ab4d6d8a9b5c2d55d961d9f3b3be7ea2b866b64c95`)
- **Command Executed by Coordinator:**
  ```bash
  python3 /work/measurement/harness.py full-run --output-json /work/measurement/full_run_summary.json --save-per-start /work/measurement/per_start_results.jsonl
  ```
- **Termination Cause:** Python `MemoryError` under the coordinator's 5 GiB virtual address-space limit after completing `41,810` of `144,508` legal starting positions (`28.93%` of the domain).
- **Traceback Location (`/work/coordinator-execution-incomplete/full-stderr.log`):**
  `reachable.update(child_sum.reachable_board_positions)` at line 429 of `/work/measurement/harness.py` inside `_get_subtree_summary`, caused by unbounded cross-start retention of `SubtreeSummary` objects (specifically their `reachable_board_positions` sets) and `SelectionResult` objects in `_subtree_cache` and `_selector_cache`.

## 2. Preserved Read-Only Partial Artifacts (Commit `66e0e46`)
- `/work/measurement/per_start_results.jsonl` (`41,810` lines, `SHA-256: 9092b325f9c03dc4d6059f453a956ace03aa2510179a4832fb9510595406d865`)
- `/work/coordinator-execution-incomplete/full-stdout.log` (`SHA-256: fce6267571c340663b0649637171341ff8756eacf875e631a5ed1861eaa75ff2`)
- `/work/coordinator-execution-incomplete/full-stderr.log` (`SHA-256: e35a64f0f1c5b2af8b33627b94b017fcba412c8b35fe68912fe6be74cc163200`)
- `/work/coordinator-execution-incomplete/execution-access.json` (`SHA-256: 4a768146415d56e323527893351447297f2ab8c0f7ed9c83726e9902ceae0fa6`)

## 3. Explicit Non-Existence of Final Domain Outcome or Mean
- Because the run terminated after `41,810` of `144,508` legal starting positions (`102,698` starts unexamined) and before `/work/measurement/full_run_summary.json` could be written, **no final all-start outcome, universal-success count, failure count, or all-start / cohort mean or maximum mating length exists from this incomplete run.**
- Future full-run execution will write to new output filenames (`/work/measurement/full_run_summary_v2.json` and `/work/measurement/per_start_results_v2.jsonl`) so the frozen partial evidence in `/work/measurement/per_start_results.jsonl` is never overwritten.
