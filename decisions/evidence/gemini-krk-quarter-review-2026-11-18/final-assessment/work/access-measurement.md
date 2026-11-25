# Stage-Two Access and Harness Preparation Log

> Supplements the frozen [access.md](file:///work/access.md) and [access-implementation.md](file:///work/access-implementation.md) without modifying them. All frozen Stage-1 files (`prompt.md`, `instructions.md`, `reading.md`, `reading-addendum.md`, `access.md`, `access-implementation.md`, `krk_quarter_board.py`, `generate_games.py`, `games.md`, `usability.md`) remain unchanged.

## Observable Model, Environment, and Libraries

- **Date / Timestamp (UTC metadata):** `2026-11-18T13:10:54Z` onward (Stage 2 preparation checkpoint)
- **Agent / Harness:** Antigravity CLI (Google DeepMind)
- **Observable Model / Effort:** Gemini 4 Argon (effort level: High), unchanged from Stage 1 (no model switching; exact checkpoint/build version unknown).
- **OS / Runtime:** Linux; `Python 3.14.4`; `python-chess 1.11.2`.
- **Tools Used in This Stage:** `read_file`, `write_file`, `edit_file`, `run_command`, `manage_task` (all sandboxed, no network access, no browsing, no delegation).

## Files Read in This Stage

1. `/work/02-measure.md` (lines 1–99)

No author code, author results, external explanations, prior reviews, or external files were read or accessed.

## Automatically Loaded Context and Additional Inputs

- **Automatically loaded environment documents:** Standard Antigravity CLI system instructions and built-in skill descriptors listed in [access.md](file:///work/access.md) (none read or activated), plus the Stage-2 restart system notice (`All your subagents and background tasks have been stopped due to server restart`).
- **Additional inputs received:** User prompt instructing preparation and control-testing of a generic exhaustive measurement harness under a 6 GiB address-space limit, stopping before launching the full-domain run. No method clarifications or author materials were supplied.

## Files Created in This Stage

1. [measure_krk.py](file:///work/measure_krk.py) (`sha256: 70b166f2f7995c99f3d20ae428b14b12b9dc247ecb4d60cda12300c33185f759`) — Generic memory-bounded exhaustive measurement harness calling the frozen `krk_quarter_board.py` unmodified.
2. [test_measure_controls.py](file:///work/test_measure_controls.py) (`sha256: fb5caa6bc01ba205be9285ccb64ddf35dbe547eb2c3cd2634cc4d630382d4ec7`) — 11-control positive and negative verification suite exercising `measure_krk.py`.
3. [controls-output.log](file:///work/controls-output.log) — Verbatim stdout log from executing `ulimit -v 6291456 && python3 /work/test_measure_controls.py` (all 11 controls passed, exit status 0).
4. [measurement-plan.md](file:///work/measurement-plan.md) — Frozen SHA-256 table, analytical start-count derivation (`175,168`), single full-run command, soundness/memory architecture, and control summary with explicit limitations.
5. [access-measurement.md](file:///work/access-measurement.md) — This Stage-2 access addendum.

## Harness Pre-Freeze Debugging Notes (Zero Changes to Frozen Selector)

- **Frozen selector (`krk_quarter_board.py`):** **Unchanged** (`sha256: 5d295d08b4e3a2120ea5b628781090ef58c31e0dddd8f8433b74f6131864626d`). No coding defect was found in the selector during Stage-2 controls.
- **Pre-freeze fixes inside `measure_krk.py` before freezing its hash:**
  1. Fixed a bit-unpacking shift bug (`>> 20` → `>> 19`) in `unpack_board_key` and `unpack_node` caught by code audit before running controls.
  2. Replaced an initial 512-bit bloom mix that failed to mix bits `16..19` (causing false-positive prefix-overlap fallbacks on central starts) with a full-width 32-bit avalanche 3-hash 4096-bit Bloom filter plus separate White-turn and Black-turn piece masks (`w_wk/w_wr/w_bk` vs. `b_wk/b_wr/b_bk`).
  3. Upgraded bounded caches from FIFO `dict` eviction to `OrderedDict` LRU eviction (`max_trans_cache=400,000`, `max_memo_cache=900,000`) to retain hot lower-phase nodes under the 6 GiB limit.
  4. Upgraded witness reconstruction (`extract_longest_mating_witness` and `extract_event_witness`) from blind DFS to an exact `_dfs`-guided O(depth) walk so witness extraction remains fast even after aggressive cache eviction.

## Conversation / Tool Trace Availability

- Verbatim stdout of the passing control run is saved inside `/work` at [controls-output.log](file:///work/controls-output.log).
- The harness conversation transcript is recorded by Antigravity outside `/work` at `/home/reviewer/.gemini/antigravity-cli/brain/fb0e8e54-1a7a-4e6d-b7e4-0b81fc3e277c/.system_generated/logs/` and is not bundled into `/work`; any coordinator archiving only `/work` will not automatically capture that external transcript.
