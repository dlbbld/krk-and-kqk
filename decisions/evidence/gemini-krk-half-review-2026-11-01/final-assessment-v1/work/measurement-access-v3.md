# Measurement Stage Preparation Access & Environment Record v3

## 1. Environment & Model Identity
- **Workspace**: `/work`
- **Operating System / Shell**: Linux bash (Standard Sandbox Mode, BypassSandbox: false)
- **Model**: Gemini 3.8 Flash HIGH (explicitly configured, no delegation or model switching)
- **Turn Type**: Measurement Stage v3 Preparation Only (No full traversal, no background enumeration)

---

## 2. Generic Coordinator Diagnostic Feedback Received
The coordinator provided the following generic measurement feedback on v2:
1. **Exact Plies Invariant (Item A)**:
   - A White-to-move successful KRK line has $P = 2L - 1$ plies, where $L$ is White move count.
   - Enforce an invariant at every evaluated White node: longest witness legal mate, White count = $L$, maxplies equals longest complete ply length ($2L - 1$).
   - Include a warmed cache with an incoming clock lying between the previously undercounted length and true length, forcing a draw.
   - Ensure exact boundary checks on both turns.
2. **Failure Witness & Verification Contradictions (Item B)**:
   - When a successful branch is visited first and a later branch fails, the failed root must select the failing branch witness, not retain the successful mate witness.
   - Track selected witness's own specific failure reason/metadata separately from the union of all branch failure categories.
   - Witness ending in mate cannot demonstrate a gap/stalemate/cycle. Strict replay verifier must validate actual terminal conditions without loose contradictions.
   - Illegal move witnesses must consist of legal prefix plus separately labelled rejected move.
3. **Full-Run Implementation Completeness (Item C)**:
   - Write markdown report (`/work/measurement.md`).
   - Include cryptographic source hashes in summary JSON.
   - Record exact sum of longest lines and frequency distributions.
   - Generate longest mating line PGN with rule annotations.
   - Resumption must deserialize and accumulate previous successes, failures, sums, and distributions.
   - `try...finally` must write partial status and undefined all-start metrics on abort, with nonzero exit code.
4. **Practical Resource Bound (Item D)**:
   - Cap cache size (default: 50,000 entries), bound total retained descendant occurrences, skip overlarge entries (> 2,048 occurrences), and bound memory to ~250 MB (< 5.5 GiB cap).
   - Process branches incrementally rather than retaining every child NodeResult in memory.
   - Exact semantic outcomes and audit events must survive cache disable/eviction.
5. **Audit Records & Method Memory (Item E)**:
   - EventKey must preserve distinct method memories: `(event_type, rule, canonical_board_key, phase, direction, next_rule, proceed_to_phase)`.
   - Output canonical board key plus reconstructed path FEN, not stale counters.
   - Verify audit witnesses and cache-on/off equality.
   - Separate physical move counts from candidate-state alternatives.
6. **Nonterminal Phase Exits & Continuations (Item F)**:
   - Audit phase exits and continuations on nonterminal branches.
   - Stated terminations without explicit authorization flagged as DEEP RED.

---

## 3. Retained & Frozen Artifacts
All stage-1 deliverables and prior measurement artifacts remain strictly frozen byte-for-byte:
- `instructions.md` (unmodified original instructions)
- `prompt.md` (unmodified original prompt)
- `reading.md` (frozen first-reading report)
- `access.md` (frozen first-reading access record)
- `selector.py` (frozen independent implementation)
- `API.md` (frozen API contract)
- `implementation-errata.md` (frozen errata)
- `implementation-access.md` (frozen implementation access record)
- `games.md` (frozen 5 games report)
- `games.json` (frozen 5 games data)
- `usability.md` (frozen usability audit)
- `games-access.md` (frozen games access record)
- `02-measure.md` (frozen measurement specification)
- `harness.py` & `controls.py` (retained v1 files)
- `measurement-plan.md`, `measurement-access.md`, `measurement-ready.json` (retained v1 records)
- `harness_v2.py` & `controls_v2.py` (retained v2 files)
- `measurement-plan-v2.md`, `measurement-access-v2.md`, `measurement-ready-v2.json` (retained v2 records)

---

## 4. Newly Created v3 Deliverables
1. [`harness_v3.py`](file:///work/harness_v3.py): Third-generation measurement harness implementing exact plies invariant, unmaskable failure witnesses, lean configurable LRU cache, incremental branch evaluation, full JSONL streaming, resumability, and markdown report generator.
2. [`controls_v3.py`](file:///work/controls_v3.py): 18-control test suite comprehensively verifying properties A through F.
3. [`measurement-plan-v3.md`](file:///work/measurement-plan-v3.md): Comprehensive v3 measurement methodology and architectural plan.
4. [`measurement-access-v3.md`](file:///work/measurement-access-v3.md): This access, environment, and diagnostic feedback record.
5. [`measurement-ready-v3.json`](file:///work/measurement-ready-v3.json): Machine-readable verification status, cryptographic digests, resource plan, and command specification.

---

## 5. Tools & Commands Executed
- **File System Tools**:
  - `read_file`: Inspected instructions, v2 harness, and test code.
  - `write_file`: Created v3 harness, controls, plan, access record, and ready JSON.
  - `edit_file`: Applied targeted fixes to `harness_v3.py` and `controls_v3.py`.
- **Command Line Executions**:
  - `python3 /work/controls_v3.py`: Executed 18 generic controls (all passed cleanly with exit code 0).
  - `python3 /work/harness_v3.py --smoke`: Executed bounded smoke test on 5 canonical starts (all 5 succeeded with verified witnesses).
  - `python3 /work/harness_v3.py`: Verified bounded default menu output.
  - `python3 /work/harness_v3.py --controls`: Verified control invocation via harness CLI.
  - `sha256sum`: Computed exact cryptographic digests of source files.
- **Process Management**:
  - `manage_task`: Managed transient background tasks during local smoke testing, confirming zero lingering processes.

---

## 6. Execution Status & Author Exposure Disclosure
- **Full Run Initiated**: **FALSE** (`full_run_started: false`).
- **Active Background Processes**: **NONE**.
- **Author Repository / Source / Measurements / History**: **Zero mounted, zero accessed**.
- **Internet / External Network Calls**: **Zero calls made**.
