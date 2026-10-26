# Stage 2 Measurement Preparation: Access & Provenance Addendum

**Date (UTC):** 2026-10-26T19:20:36Z
**Stage:** Stage 2 Preparation Only (`full_run_started=false`)
**Target:** KQK Quarter-Board Endgame Method (`/work/instructions.md`, `/work/kqk.py`)

---

## 1. Model, Effort & Isolation Status

- **Model / Effort:** `Gemini 4 Argon` at `HIGH` effort (reasoning level `1.00`). No other model (`Flash`, `Flash-Lite`, `Pro`, or any subagent) was invoked.
- **Isolation:**
  - All Stage 1 files in `/work/` are frozen and mounted read-only at Git commit `c52a48e88e4461609b2728f75158ed02f9b3d063`.
  - Verified unchanged SHA-256 hashes of the Stage 1 frozen inputs and implementation:
    - `/work/prompt.md`: `d84160416e2471ab77ffcb9ba66eac8116a04fe2eec6024c9ce0f7eff9f0677a`
    - `/work/instructions.md`: `36c8e7741b7e9d87e9d9bc8483799cd36ced17306ac101f2666c0ba12bf365f2`
    - `/work/reading.md`: `fb6e00867e8277cb33fd6fe46823971a844a1b234046bb507bb5431dfd8a5159`
    - `/work/kqk.py`: `7f7f286cb952ab01a69b775c1a7e7ec393bc059ec9193e11710a8bfef562a42c`
  - No author source code, tests, external repositories, prior reviews, or exhaustive measurement results were mounted or accessed.
  - No Internet searches (`search_web`) or subagent calls (`invoke_subagent`) were used.

---

## 2. Toolchain & Library Identities

- **OS / Platform:** Linux (`bash` shell in standard workspace sandbox)
- **Python Version:** `Python 3.14.4`
- **Chess Mechanics Library:** `/work/chess` (`python-chess` version `1.11.2`, mounted read-only)
- **Method Selector:** `/work/kqk.py` (imported unaltered by `/work/measurement/harness.py` and `/work/measurement/controls.py`)

---

## 3. Provider / CLI Stream Status Disclosure

- As previously recorded in `/work/access.md` and `/work/access-supplement.md`, earlier turns in Stage 1 experienced CLI/provider stream interruptions (`"The stream was interrupted"`, CLI result status `ERROR` despite exit code `0`, and server-restart `<SYSTEM_MESSAGE>` notices) after saving deliverables.
- During this Stage 2 preparation turn, context truncation / summarization also occurred at `2026-10-26T19:19:45Z` after `/work/measurement/harness.py`, `/work/measurement/controls.py`, and `/work/measurement/measurement-plan.md` were saved and verified. All created files and intermediate versions were preserved intact on disk.

---

## 4. Files Created and Preserved During Stage 2 Preparation

All Stage 2 preparation artifacts are stored in `/work/measurement/` (plus `/work/measurement-ready.json`):

1. **Exhaustive Harness & Preserved Revisions:**
   - `/work/measurement/harness_v1.py` (`dd6ff69a25c52e1e1f1a397875c87a8bf8db3b055bdaa0ca9eb890034b0dcb5f`): Initial generic exhaustive harness calling unchanged `/work/kqk.py`.
   - `/work/measurement/harness_v2.py` (`23b2b492939199e7acb6dedec6f2a5f336b2fc4824b5dd6511698b40e74a2d97`): Preserved second revision fixing `frozenset.isdisjoint` check and `move_offset` re-indexing on cached `best_line` traces.
   - `/work/measurement/harness.py` (`268ea4adb428ecc04155949322dd64813e6a556dae145e66e6d4abad633e355a`): Final harness with lazy SAN/FEN witness construction (eliminating eager string formatting on non-selected branches while keeping exact selector calls and game-tree semantics unchanged).

2. **Controls & Preserved Revisions / Logs:**
   - `/work/measurement/controls_v1.py` (`1d16e45805d06b823eac677cbb0fdd108b540c685729ad166a845b9834f40df9`) and `/work/measurement/controls_v1_failed.log` (`f180430cb82cdff306a1fa428d0d6ffd3c1bbab1153d25a4ac2df03c04e67681`): Initial 6-control script where `control_3` used `4. Qa4` (`e4a4`), leaving `b6` unattacked (`4... Kb6` instead of checkmate).
   - `/work/measurement/controls_v2.py` (`9cf062947d18a457734e405893287d90ef1bdce19d2931eee8f77535bc8f625d`) and `/work/measurement/controls_v3.py` (`627461f8fa2d162c0cca44a8bae4a64a6606d6990c25990e8f98e5ae71d72819`): Intermediate control revisions where oscillating the queen `e5 <-> e4` allowed Black's king on `a7` to escape to `a6` and explore an unconstrained 50-move tree.
   - `/work/measurement/controls.py` (`ff0713c253d3e32551d30e6de52456eda2b8552aff0d9ae6c1b34c49cd902f19`) and `/work/measurement/controls_output.json` (`2681fac493cd7b21ed46f16ab306cfb1a5d23e59b109d21fb2a9437950eeca8c`): Final verified 6-control suite (`all_controls_passed: true`) testing universal success, tied-choice failure vs winning sibling, 2nd-occurrence continuation to mate, 3rd-occurrence failure on White's turn, 3rd-occurrence failure on Black's turn, and Deep Red one-move checkmate vs rule-gap failure.

3. **Limited Smoke Tests (25 Positions Only):**
   - `/work/measurement/smoke_limit_25.json` (`c507da276a67f34ca908020361636f96e170a3fdc40069ebf57d037632e74e81`) & `/work/measurement/smoke_limit_25.stdout.log` (`b5f1cf786c52e28ef740678531d8eba743acd6287fe553fa054191b5652362f0`)
   - `/work/measurement/smoke_limit_25_v2.json` (`8bcae3d2c10f2358d6aa556bbb45f9e287b1e3bcb6e38581eca7612b19d7cee0`) & `/work/measurement/smoke_limit_25_v2.stdout.log` (`caec2eb0e779eb703315f2ebcaad38198437612d84fae80a300b9b7b309d9483`)
   - `/work/measurement/smoke_limit_25_v3.json` (`af77c3c6a991ff2ac8a02581729ffc4cf0a503fe7a180ecb57161a9e10bba043`) & `/work/measurement/smoke_limit_25_v3.stdout.log` (`42fdecbb09f4bfd67bf9209d4f27cf009e00b3a0c53cc4d8ae230a38a347a6ca`)

4. **Measurement Plan & Readiness Manifest:**
   - `/work/measurement/measurement-plan.md` (`da9184da6de06e5be4e28fd4530b8331e75716dd896a77a968ed059db28a3ab6`)
   - `/work/measurement/measurement-ready.json` (and `/work/measurement-ready.json` if writable)

---

## 5. Full-Run Status

- **`full_run_started`:** `false`
- No full-domain traversal (`144,508` legal positions) or background full run has been started. Execution stops here pending coordinator Git commit and explicit full-run instruction.
