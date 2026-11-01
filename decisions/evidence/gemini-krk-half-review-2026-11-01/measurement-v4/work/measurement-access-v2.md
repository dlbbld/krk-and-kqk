# Measurement Stage Preparation Access & Environment Record v2

## 1. Environment & Model Identity
- **Workspace**: `/work`
- **Shell / OS**: Linux bash (Standard Sandbox Mode, BypassSandbox: false)
- **Model**: Gemini 3.8 Flash HIGH (explicitly configured, no delegation or model switching)
- **Turn Type**: Measurement Stage v2 Preparation Only (No full traversal, no background enumeration)

---

## 2. Coordinator Inspection & Input Record
- **Generic Feedback Received**:
  1. Full execution CLI must be strictly opt-in (`--full`), with bounded/help default, per-start incremental JSONL logging, resumability, and strict undefined global metrics on any failure or incomplete run.
  2. Fifty-move rule must use actual `board.halfmove_clock` on both turns starting at 0, failing at 100 absent mate, with checkmate taking precedence at or before 100. Cache must respect remaining clock bound.
  3. Repetition tracking must account for full board histories and exact cycle detection across both turns, with sound memoization subtree occurrence checking and LRU eviction.
  4. Failure non-masking: a start fails if ANY permitted White choice fails. Failure witnesses must never be overwritten by alternative successes.
  5. Completeness: worst-case lines must explore all legal Black defenses.
  6. In-flight candidate legality verification before `board.push()`.
  7. Exact calling convention compliance for `selector.advance_after_move(board_before_white, cand_selected, b_move)`.
  8. Unique event deduplication by `(event_type, rule, canonical_epd)` and memoized audit propagation.
  9. Separation of physical move counts from candidate-state alternatives for one-move claims marked `(*)`.
  10. Full witness legality replay verification.

- **Author Repository / External Inputs**:
  - Author source code: **None mounted, none accessed**.
  - Author measurements / tables: **None mounted, none accessed**.
  - Author explanations / clarifications: **None available, none consulted**.
  - Web search / internet access: **Zero network calls made**.

---

## 3. Retained & Frozen Files
All stage-1 deliverables and v1 preparation files remain strictly frozen byte-for-byte:
- `instructions.md` (original user instructions)
- `prompt.md` (original user prompt)
- `reading.md` (frozen first-reading report)
- `access.md` (frozen first-reading access log)
- `selector.py` (frozen independent implementation)
- `API.md` (frozen API contract)
- `implementation-errata.md` (frozen implementation errata)
- `implementation-access.md` (frozen implementation access log)
- `games.md` (frozen 5 games report)
- `games.json` (frozen 5 games data)
- `usability.md` (frozen usability audit)
- `games-access.md` (frozen games access log)
- `02-measure.md` (frozen measurement specification)
- `harness.py` (retained v1 harness)
- `controls.py` (retained v1 controls)
- `measurement-plan.md` (retained v1 plan)
- `measurement-access.md` (retained v1 access log)
- `measurement-ready.json` (retained v1 ready state)

---

## 4. Newly Created Deliverables in v2
1. `harness_v2.py`: Second-generation measurement harness implementing full opt-in execution, per-start incremental JSONL logging, 50-move clock, repetition-sound memoization, candidate legality checks, and witness replay verification.
2. `controls_v2.py`: 15-control test suite validating all generic harness requirements.
3. `measurement-plan-v2.md`: Comprehensive v2 measurement methodology and architectural plan.
4. `measurement-access-v2.md`: This environment, tool, and access disclosure document.
5. `measurement-ready-v2.json`: Machine-readable verification status, cryptographic hashes, and command specification.

---

## 5. Tools & Commands Executed
- **File System Tools**:
  - `read_file`: Inspected code sections in `harness_v2.py`, `controls_v2.py`, and v1 files.
  - `write_file`: Created `harness_v2.py`, `controls_v2.py`, `measurement-plan-v2.md`, `measurement-access-v2.md`, `measurement-ready-v2.json`.
  - `edit_file`: Applied targeted fixes to `harness_v2.py` and `controls_v2.py`.
- **Command Line Executions**:
  - `python3 /work/controls_v2.py`: Executed 15 generic controls (all passed cleanly with exit code 0).
  - `python3 /work/harness_v2.py --smoke`: Executed bounded smoke test on 5 canonical starts (all 5 succeeded with verified witnesses).
  - `python3 /work/harness_v2.py`: Verified bounded default menu output.
  - `python3 /work/harness_v2.py --controls`: Verified control invocation via harness CLI.
  - `sha256sum`: Computed exact cryptographic digests of source files.

---

## 6. Full Execution Status
- **Full Run Initiated**: **FALSE** (`full_run_started: false`).
- **Background Tasks Active**: **NONE** (No asynchronous jobs running).
- **Execution Ready**: All verification controls have passed. Exact source code is hashed and ready for coordinator verification prior to opt-in execution.
