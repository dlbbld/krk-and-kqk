# Measurement Stage Preparation Access & Environment Record v4

## 1. Environment & Model Identity
- **Workspace**: `/work`
- **Operating System / Shell**: Linux bash (Standard Sandbox Mode, BypassSandbox: false)
- **Model**: Gemini 3.8 Flash HIGH (explicitly selected model at high effort, no delegation or model switching)
- **Turn Type**: Measurement Stage v4 Preparation Only (No full traversal, no background enumeration)

---

## 2. Coordinator Diagnostic Feedback & Explicit Erratum

### Explicit Coordinator Erratum (Preserved Verbatim)
> "Coordinator erratum (retain explicitly): my previous feedback alleged final v2 still undercounted plies. I inspected an in-progress version; your frozen final v2 had already added White's plies. The final v2 first smoke gives L29/P57. My allegation about its FINAL clock count was incorrect. Other v2 failure-witness/resume defects are separate. Preserve original feedback and this correction."

### Concrete Generic Counterexample Received
The coordinator provided a concrete generic counterexample script (`/work/coordinator_audit_control.py`) and failing trace (`/work/coordinator-v3-audit-control.json`):
- Synthetic selector makes a 2-move mate with rule `'2.R1'`.
- `warm_root` (`8/k1K5/6R1/8/8/8/8/8 w - - 0 1`) warms the cache from a non-root path (`g6h6`, `a7a8`), reaching descendant `k7/2K5/7R/8/8/8/8/8 w - - 0 1`.
- `descendant` is then evaluated as a new root.
- Frozen v3 failed because cached audit events stored move paths relative to the old root (`['g6h6', 'a7a8', 'h6a6']`), which is illegal from the new root where the rook is already on `h6`.
- Verified in v4: audit records store paths strictly relative to the node that emitted or cached them (`relative_witness`). Replaying `relative_witness` from the new root is 100% legal, matches uncached events, and terminates in mate. Output saved to `/work/coordinator-v4-audit-control.json` with `passed: true`.

---

## 3. Retained & Frozen Prior Artifacts
All stage-1 deliverables and prior measurement artifacts remain strictly frozen byte-for-byte:
- `instructions.md` & `prompt.md` (unmodified original files)
- `reading.md` & `access.md` (frozen first-reading stage)
- `selector.py` & `API.md` (frozen independent implementation)
- `implementation-errata.md` & `implementation-access.md` (frozen errata)
- `games.md`, `games.json`, `usability.md`, `games-access.md` (frozen 5 games stage)
- `02-measure.md` (frozen measurement specification)
- `harness.py`, `controls.py`, `measurement-plan.md`, `measurement-access.md`, `measurement-ready.json` (retained v1)
- `harness_v2.py`, `controls_v2.py`, `measurement-plan-v2.md`, `measurement-access-v2.md`, `measurement-ready-v2.json` (retained v2)
- `harness_v3.py`, `controls_v3.py`, `measurement-plan-v3.md`, `measurement-access-v3.md`, `measurement-ready-v3.json` (retained v3)
- `coordinator_audit_control.py` & `coordinator-v3-audit-control.json` (retained coordinator audit inputs)

---

## 4. Newly Created v4 Deliverables
1. [`harness_v4.py`](file:///work/harness_v4.py): Fourth-generation measurement harness implementing root-relative audit records, context-aware one-move checking, nonterminal continuation auditing, and a strictly budgeted total cache weight.
2. [`controls_v4.py`](file:///work/controls_v4.py): 23-control test suite verifying all harness invariants, cache weight bounds, and cryptographic resumption validation.
3. [`coordinator-v4-audit-control.json`](file:///work/coordinator-v4-audit-control.json): Concrete verification output of running `coordinator_audit_control.py` against `MeasurementEngineV4`, recording `passed: true`.
4. [`measurement-plan-v4.md`](file:///work/measurement-plan-v4.md): Comprehensive v4 measurement methodology, root-relative architecture, and smoke verification.
5. [`measurement-access-v4.md`](file:///work/measurement-access-v4.md): This access, environment, and diagnostic feedback record.
6. [`measurement-ready-v4.json`](file:///work/measurement-ready-v4.json): Machine-readable verification status, cryptographic digests, resource plan, and command specification.

---

## 5. Tools & Commands Executed
- **File System Tools**:
  - `read_file`: Inspected instructions, coordinator audit control, and previous harness/controls.
  - `write_file`: Created v4 harness, controls, plan, access record, and ready JSON.
  - `edit_file`: Applied targeted enhancements to `harness_v4.py` and `controls_v4.py`.
- **Command Line Executions**:
  - `python3 /work/controls_v4.py`: Executed 23 generic controls (all passed cleanly with exit code 0).
  - `python3 /work/coordinator_audit_control.py /work --module harness_v4 --engine MeasurementEngineV4 --output /work/coordinator-v4-audit-control.json`: Verified root-relative cache hit, legal replay, and exact counters against coordinator control (`passed: true`).
  - `python3 /work/harness_v4.py --smoke`: Executed bounded smoke test on 5 canonical starts (all 5 succeeded, Start 1 L29/P57, Start 3 0 one-move violations, all witnesses verified).
  - `python3 /work/harness_v4.py --controls`: Verified control invocation via harness CLI.
  - `sha256sum`: Computed exact cryptographic digests of source files.
- **Process Management**:
  - Confirmed zero lingering background tasks or daemon processes.

---

## 6. Execution Status & Author Exposure Disclosure
- **Full Run Initiated**: **FALSE** (`full_run_started: false`).
- **Active Background Processes**: **NONE**.
- **Author Repository / Source / Measurements / History**: **Zero mounted, zero accessed**.
- **Internet / External Network Calls**: **Zero calls made**.
