# Stage 2 Bounded-Cache Preparation: Access & Provenance Addendum (`access-cache-prep.md`)

**Date (UTC):** 2026-10-26T20:02:49Z
**Stage:** Stage 2 Generic Harness Memory Preparation (`full_run_started=false`)
**Prior Commits:**
- Stage 1 frozen baseline: `c52a48e88e4461609b2728f75158ed02f9b3d063`
- Stage 2 initial preparation: `1113a92`
- Stage 2 per-start JSONL reporting preparation: `bfee5fb`
- Frozen incomplete coordinator execution of `bfee5fb`: `83fa8a9`

---

## 1. Model, Effort & Isolation Status

- **Model / Effort:** `Gemini 4 Argon` at `HIGH` effort (`1.00`). No other model (`Flash`, `Flash-Lite`, `Pro`, or any subagent) was invoked.
- **Isolation:**
  - All Stage 1 files (`prompt.md`, `instructions.md`, `reading.md`, `kqk.py`, `games.md`, `usability.md`, `access.md`, `first-stage-errata.md`, `games-supplement.md`, `access-supplement.md`) and all previously committed preparation and incomplete-run files (`/work/coordinator-execution-incomplete/`, `/work/measurement/full_per_start.jsonl`, `/work/measurement/full_run.stdout.log`) are mounted read-only.
  - No author code, tests, external repositories, or other reviews were mounted or accessed.
  - No Internet searches (`search_web`) or subagent delegations (`invoke_subagent`) were used.

---

## 2. Preserved Prior Files & Exact Changes in This Turn

1. **Preserved `bfee5fb` Preparation Files Before Editing:**
   - `/work/measurement/harness_v4.py` (`71042fa813eb8fa758e34834c38d60072f18b4e419d48fe6534ea6985815839d`)
   - `/work/measurement/controls_v5.py` (`85dd2d5be5d01810ef0cf1a5cf456025ec2941a335829178e1d2281a453c7397`)
   - `/work/measurement/measurement-plan_v2.md` (`35ec2441f9bf1b01451837e16ce17d69dcb8f325adb3b2e3fc4a45beda0140aa`)
   - `/work/measurement/measurement-ready_v2.json` and `/work/measurement-ready_v2.json` (`79bbbb049852495930281dbd86d95f321cd55571f955081c633ec021ad9f415b`)

2. **Incomplete Run Documentation:**
   - Saved `/work/measurement/incomplete-run.md` and `/work/incomplete-run.md` (`c9dae855da7d6d44d9160861d2bba41cc6473c12740daeb47db9850ff9ad7bfc`), documenting that `bfee5fb` completed `17,428` / `144,508` starts before hitting the `5 GiB` address-space limit (`MemoryError` at `frozenset(local_boards).union(*child_frozensets)` inside `_dfs_white`), and that no final all-start outcome or mean exists yet.

3. **Bounded Between-Start Cache Eviction in `/work/measurement/harness.py` (`12b67f4115b5ff184c077632fb0b3feaa871b769ad9f81aee231fc24803096d4`):**
   - Added `DEFAULT_MAX_CACHE_ENTRIES = 20000`, `max_cache_entries` parameter to `ExhaustiveEvaluator.__init__`, and CLI flag `--max-cache-entries`.
   - Added `_maybe_evict_caches_between_starts()` called **only** at the end of `evaluate_start()` (strictly between completed starts). When `len(self._clean_subtree_memo) >= self.max_cache_entries` or `len(self._selection_cache) >= self.max_cache_entries`, both caches are cleared and `gc.collect()` is invoked.
   - Recursive evaluation (`_dfs_white`), board-history sets (`subtree_boards: FrozenSet[BoardPosKey]`), `path_counts` repetition/cycle handling, branching, and rule audits are **unchanged** (except for 2 counter increments tracking `cumulative_clean_subtree_memo_hits` and `cumulative_clean_subtree_memo_inserts`).
   - Added `cache_telemetry()` reporting `max_cache_entries_threshold`, `between_start_cache_evictions`, peak and final active dictionary sizes, and cumulative insert/hit counters across evictions.

4. **Controls & Preserved Intermediate Control Drafts:**
   - `/work/measurement/controls_v6.py` (`714402857ed1cba74f5b16ecccfa1e8dbf4a8d5ac2776d03352987778e4b52e8`) and `/work/measurement/controls_v6_failed.log` (`a309fa2685d1397e552a80cb7ad2c0248c9636c169ee590df53a14e2cce3d59f`): Initial draft of `control_7` comparing full `longest_line_trace` dict equality, which revealed that cached `best_line` steps retain the trailing halfmove clock / fullmove number in `fen_before_white` and `fen_after_black` from the start that first cached that subtree while `move_offset`, board placement/turn (`fen.split()[:4]`), moves, rules, phases, states, PGN, and per-start JSONL records are 100% identical.
   - `/work/measurement/controls_v7.py` (`6bd8e5117c9406059fb3c2b8003e04bfc3cbe51a3e13721ad1c33f6463d7ea91`): Intermediate 12-start draft before narrowing `control_7` to 5 starts for faster control execution.
   - `/work/measurement/controls.py` (`237dd4b849133bf7a98d1e90cd19f44613ba7648ed0695351780c37ee33725e9`) and `/work/measurement/controls_output_v2.json` (`3ddf26dd4395c10de121528a6d67b1b2bd7ff029df2d96f9b36b4925bf57e2a1`): All 7 controls pass (`all_controls_passed: true`), with `control_7` forcing 3 between-start evictions and verifying exact equivalence against the unbounded engine and `harness_v4`.
   - `/work/measurement/smoke_limit_25_v5.json` (`ba571e771fc083c2b7d43a855226f65d1d583a011e9da09dbe6ef90d2607ce4a`) and `/work/measurement/smoke_limit_25_v5_per_start.jsonl` (`71c79e6d4f0e4005b1deb2242d819c46eaf02b3d7ffb2b81d2c61492f6876b5a`): 25-start smoke test with `--max-cache-entries 5500` (triggering 1 between-start eviction), producing a JSONL file byte-for-byte identical (`71c79e6d4f0e4005b1deb2242d819c46eaf02b3d7ffb2b81d2c61492f6876b5a`) to the unbounded `smoke_limit_25_v4_per_start.jsonl`.

---

## 3. Provider / CLI Stream Status Disclosure

- Earlier turns experienced CLI/provider stream interruptions and server-restart `<SYSTEM_MESSAGE>` notices (most recently at `2026-10-26T19:51:54Z`). All files and intermediate artifacts are preserved intact on disk.

---

## 4. Full-Run Status

- **`full_run_started`:** `false`
- Intended full-run command uses new output filenames (`/work/measurement/full_per_start_bounded.jsonl`, `/work/measurement/full_results_bounded.json`, `/work/measurement/full_run_bounded.stdout.log`) so that the frozen partial evidence from `83fa8a9` cannot be overwritten.
