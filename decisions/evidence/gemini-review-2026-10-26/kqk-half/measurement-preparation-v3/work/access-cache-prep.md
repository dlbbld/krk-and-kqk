# Access Addendum — Stage 2 Bounded-Cache Preparation (`2026-10-26T19:57:50Z`)

## 1. Session & Model Identity
- **Stage:** Stage 2 Generic Harness Memory Preparation Only (Bounded Between-Start Cache Eviction; `full_run_started = false`)
- **Timestamp (UTC):** `2026-10-26T19:57:50Z`
- **Conversation ID:** `8bf3fcd8-b914-4573-991f-c73e189de395`
- **Requested / Active Model:** `Gemini 4 Argon (High)` (`EFFORT LEVEL: 1.00` in system instruction)
- **Subagent Delegation / Model Switching:** None (`invoke_subagent`, `define_subagent`, `search_web` were never called; no model switch occurred).
- **Isolation:** Only the original frozen Stage 1 inputs (`/work/prompt.md`, `/work/instructions.md`), frozen Stage 1 deliverables (commit `c52a48e88e4461609b2728f75158ed02f9b3d063`), our own Stage 2 preparation versions (commits `1113a92` and `bfee5fb`), the read-only incomplete run logs from commit `66e0e46` (`/work/coordinator-execution-incomplete/` and `/work/measurement/per_start_results.jsonl`), and local read-only `python-chess` 1.11.2 (`/work/chess`) were accessed. No author code, tests, results, or other reviews are present.

## 2. Prior CLI Stream-Interruption & Server-Restart Notice Disclosure
- As disclosed in `/work/access.md`, `/work/access-supplement.md`, `/work/measurement/access-stage2-prep.md`, and `/work/measurement/access-stage2-prep-followup.md`, earlier turns experienced provider stream interruptions (`Error: The stream was interrupted`) and CLI result status `ERROR` after saving deliverables even when the coordinator process exited zero.
- At the start of this turn (`2026-10-26T19:50:56Z`), a system notice reported a server restart (`All your subagents and background tasks have been stopped due to server restart`); no subagents or background tasks had been running.

## 3. Incomplete Coordinator Execution of `bfee5fb` (Frozen in Commit `66e0e46`)
- The coordinator executed commit `bfee5fb` (`python3 /work/measurement/harness.py full-run --output-json /work/measurement/full_run_summary.json --save-per-start /work/measurement/per_start_results.jsonl`) under a 5 GiB virtual address-space limit.
- After completing `41,810` of `144,508` legal starting positions (`41,810` lines in `/work/measurement/per_start_results.jsonl`, `SHA-256: 9092b325f9c03dc4d6059f453a956ace03aa2510179a4832fb9510595406d865`), Python raised `MemoryError` at `reachable.update(child_sum.reachable_board_positions)` inside `_get_subtree_summary` due to unbounded cross-start retention of `SubtreeSummary` and `SelectionResult` objects in `_subtree_cache` and `_selector_cache`.
- Documented in `/work/incomplete-run.md` (and `/work/measurement/incomplete-run.md`): no final all-start outcome, universal-success determination, or all-start mean/maximum length exists from that incomplete run.

## 4. Exact Bounded-Cache Changes Made
1. **Preserved Prior `bfee5fb` Versions:**
   - Copied `harness.py`, `controls.py`, `controls_output.json`, `smoke_output.json`, `smoke_per_start.jsonl`, `measurement-plan.md`, and `measurement-ready.json` to `*_bfee5fb*` before editing.
2. **Between-Start Cache Eviction Only (`maybe_evict_caches_between_starts` in `/work/measurement/harness.py`):**
   - Added `max_cache_entries: Optional[int] = 15000` (and CLI `--max-cache-entries`, default `15000`) to `MeasurementEngine` and `run_measurement_on_starts`.
   - **Only between fully evaluated starts** (after `ev = eng.evaluate_start(bk, wk, wq)` and its per-start JSONL row have completed), if `len(self._subtree_cache) >= self.max_cache_entries` or `len(self._selector_cache) >= self.max_cache_entries`, `maybe_evict_caches_between_starts()` clears `self._subtree_cache` and `self._selector_cache`, increments `self.cache_evictions_count`, and calls `gc.collect()`.
   - Recursive evaluation (`_get_subtree_summary`, `dfs_white`, `evaluate_start`), board-history sets (`board_counts`, `board_occ_memories`, `reachable_board_positions`), branching, rule audits, and `/work/selector.py` are **completely unchanged**.
3. **Lightweight Distinct-State Tracking & Honest Telemetry:**
   - Added `self._mem_to_id` and `self._distinct_selector_state_ids` (storing one packed Python `int` `(mem_id << 18) | (bk << 12) | (wk << 6) | wq` per distinct `(bk, wk, wq, mem)` state evaluated across the run) so `selector_unique_states_evaluated` remains exact and invariant to cache eviction.
   - Added explicit telemetry fields: `selector_cache_miss_evaluations`, `between_start_cache_evictions`, `max_cache_entries_threshold`, `final_resident_selector_cache_entries`, and `final_resident_subtree_cache_entries`.
4. **Equivalence Control & New Output Filenames:**
   - Added `control_9_bounded_cache_eviction_equivalence` in `/work/measurement/controls.py`, verifying that forcing multiple between-start cache evictions (`max_cache_entries=5` across 6 real KQK starts and `max_cache_entries=1` across a 4-start synthetic mixed failure batch) produces byte-for-byte identical per-start JSONL rows (`SHA-256: f4760c20403a4c11e337dfa2949519a9863b8b3cc01e80de5c4dfa81cbc93409`), identical `selector_unique_states_evaluated` (`847 == 847`), and identical summary statistics and witnesses compared to an unbounded engine (`max_cache_entries=None`).
   - Updated intended full-run output paths to `/work/measurement/full_run_summary_v2.json` and `/work/measurement/per_start_results_v2.jsonl` so read-only partial artifacts from commit `66e0e46` cannot be overwritten.

## 5. Toolchain & Library Identities
- **Python:** `Python 3.14.4` (`/usr/bin/python3`)
- **Chess Mechanics Library:** Local read-only `python-chess` version `1.11.2` at `/work/chess` (`__version__ = "1.11.2"`)

## 6. SHA-256 Hashes of Active, Preserved, and Incomplete-Run Files
| Path | SHA-256 | Role |
|---|---|---|
| `/work/prompt.md` | `5f8b5d6c30b48cf708a25650747b2b377006f1d240e34a0e3592e494bf414b13` | Frozen Stage 1 prompt |
| `/work/instructions.md` | `b0b1a7c04471d9d6c1506b3c00ef9e99397f16d672ca369e5ca77bc5cc8a4794` | Frozen Stage 1 instructions |
| `/work/reading.md` | `84976f25f3de715fa9ca10bff8cf614fe0fa762ea49db7270572991652c7e96f` | Frozen Stage 1 reading report |
| `/work/selector.py` | `f69baca76716a4e1b789ac5fec901433ab6ba5a055955c06f921b081878e5e90` | Frozen Stage 1 selector |
| `/work/incomplete-run.md` | `e3af251fc481e05bb9abd479d61c0e7b8104fda3a130215e6f98ecb4d44ed6d6` | Incomplete 41,810-start run note |
| `/work/measurement/incomplete-run.md` | `e3af251fc481e05bb9abd479d61c0e7b8104fda3a130215e6f98ecb4d44ed6d6` | Copy of incomplete run note in `measurement/` |
| `/work/measurement/harness.py` | `e3de989e7b9f2003a59856c5181f5e5ce1a54f09cc1895a6be1bfd2df608f16a` | Bounded-cache generic measurement harness |
| `/work/measurement/controls.py` | `8d587999b91fb68e16fbc6eff8cf9e5f8927ef70753fad7c5a95d72b82e1304b` | Control suite (10 controls including bounded-cache equivalence) |
| `/work/measurement/controls_output_cache_prep.json` | `7673cf9d08265d4eec05d74db09d3f0b19a103c10534a684b2e66aea7f46b976` | Verified output of all controls (`all_controls_passed: true`) |
| `/work/measurement/controls_per_start_sample_cache_prep.jsonl` | `3c0b3761a5435814ee15f3906dcbed10ef2786d4362c1d898f1a176558695586` | Control 8 mixed-batch JSONL sample |
| `/work/measurement/controls_c9_unbounded.jsonl` | `f4760c20403a4c11e337dfa2949519a9863b8b3cc01e80de5c4dfa81cbc93409` | Control 9 unbounded per-start JSONL |
| `/work/measurement/controls_c9_evicted.jsonl` | `f4760c20403a4c11e337dfa2949519a9863b8b3cc01e80de5c4dfa81cbc93409` | Control 9 evicted per-start JSONL (identical SHA-256) |
| `/work/measurement/smoke_output_cache_prep.json` | `e5c85e60548b6a0a07cf8371179d4d34ef90d4ed3731e7e68fbef97d9746ac0e` | 6-position smoke summary with `--max-cache-entries 500` |
| `/work/measurement/smoke_per_start_cache_prep.jsonl` | `8fa727539c4db188ff8e929f20e76c0fc5f961919f04e684c36b05116e1ff503` | 6-position smoke JSONL with forced evictions (identical SHA-256 to `bfee5fb`) |
| `/work/measurement/measurement-plan.md` | `2753f13afc334876ae4e11d864501f482fd09a665f7e69cac6ea6e61f685c323` | Updated Stage 2 measurement plan |
| `/work/measurement/per_start_results.jsonl` | `9092b325f9c03dc4d6059f453a956ace03aa2510179a4832fb9510595406d865` | Read-only partial 41,810-row JSONL from commit `66e0e46` |
| `/work/measurement/harness_bfee5fb.py` | `152756b385e9b7ed894342ab4d6d8a9b5c2d55d961d9f3b3be7ea2b866b64c95` | Preserved `bfee5fb` version of `harness.py` |
| `/work/measurement/controls_bfee5fb.py` | `87c6d7d3dc95edd3708727c847db8b787488a829996996bf40c107069ee9ba09` | Preserved `bfee5fb` version of `controls.py` |
| `/work/measurement/controls_output_bfee5fb.json` | `2cd7661b2623e962f1a194ffcc0d61f40721dd85a95e6d92cad3c90bf3fe28c8` | Preserved `bfee5fb` version of `controls_output.json` |
| `/work/measurement/smoke_output_bfee5fb.json` | `faeba7c5c142c8d2d0712d7c36cb4522f9e35739c50eb9ef91e8f36124fdb100` | Preserved `bfee5fb` version of `smoke_output.json` |
| `/work/measurement/smoke_per_start_bfee5fb.jsonl` | `8fa727539c4db188ff8e929f20e76c0fc5f961919f04e684c36b05116e1ff503` | Preserved `bfee5fb` version of `smoke_per_start.jsonl` |
| `/work/measurement/measurement-plan_bfee5fb.md` | `9e9d2382929e426a43ecfe7d70f8c63a75fec497647013c50eda7a0aded3bde4` | Preserved `bfee5fb` version of `measurement-plan.md` |
| `/work/measurement/measurement-ready_bfee5fb.json` | `4767505e9dc742e2910cdf016226f202fed5cdbcf3b15e0450cfc70f3194fa27` | Preserved `bfee5fb` version of `measurement-ready.json` |
| `/work/measurement-ready_bfee5fb.json` | `4767505e9dc742e2910cdf016226f202fed5cdbcf3b15e0450cfc70f3194fa27` | Preserved `bfee5fb` root copy of `measurement-ready.json` |

## 7. Execution Boundary Confirmation
- Only the 10 synthetic controls (`controls.py`) and the 6-position limited smoke test (`harness.py smoke`) were executed.
- **No full-domain traversal (`144,508` starts) or background job has been started (`full_run_started = false`).**
