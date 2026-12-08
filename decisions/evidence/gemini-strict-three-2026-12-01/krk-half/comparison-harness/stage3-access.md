# Stage-Three Access Addendum — Pre-Comparison Harness Checkpoint (`stage3-access.md`)

All Stage-1 and Stage-2 frozen files (including [access.md](file:///work/access.md), [access-stage2.md](file:///work/access-stage2.md), [stage2-access.md](file:///work/stage2-access.md), [reading.md](file:///work/reading.md), [selector.py](file:///work/selector.py), [measure_harness.py](file:///work/measure_harness.py), [measurement.md](file:///work/measurement.md), `/work/blind-results/*`, and `/work/measurement-receipt/*`) remain **unmodified**.

## 1. Date, Model, and Stage-Three Context
- **Date (UTC):** 2026-12-01 (`2026-12-01T09:06:49Z` Stage-3 prompt received after a system server-restart notice in conversation `ee83156f-dec1-466a-9d4c-f7565cb78f8a`).
- **Assistant / Provider:** Antigravity (Google DeepMind).
- **Model:** Reported via session settings metadata as Gemini 4 Carbon (High). Exact model weights, build version, and pretraining history remain unknown inside the session.
- **Stage nature:** Code-aware Stage-3 comparison preparation (after Stage-1 and Stage-2 were frozen and hashed by the coordinator).

## 2. New Stage-Three Inputs and Files Read
- **Stage-3 prompt and specification:**
  - [03-compare.md](file:///work/03-compare.md) (SHA-256 `9210929e9c7b66358c12e44e3b6153b91eca6a8fbb6341d0e27d39fb2606df1f`)
- **Supplied author source tree (`/work/author-source/`, extracted by coordinator from `03-author-source.zip`):**
  - Listed directory tree (`find /work/author-source -maxdepth 4 -type f`) and read:
    - [measurement.rs](file:///work/author-source/src/bin/support/measurement.rs) (`b212d0db472c94a3cbac709c7ddb3b9a2a9300487bd9287da24032805ffa30a9`)
    - [krk_daniel.rs](file:///work/author-source/src/bin/krk_daniel.rs)
    - [half.rs](file:///work/author-source/src/krk/half.rs) (`e207e7d8852b655a3306448bd17a7fabc79ebe50d23f43b1a7b394a95c079217`)
    - [board.rs](file:///work/author-source/src/board.rs)
    - [core.rs](file:///work/author-source/src/core.rs)
- **Supplied machine graph export:**
  - [author-graph.tsv](file:///work/author-graph.tsv) (`a34dcc8c84ff5c33989a0ec2fa839196ea64a7eb04ae15ec4f8480d519b023a5`, `80 MB`, header `source\td3244f69d707d36c`, `method\tKRK half-board`) — read **only lines 1–25** to verify column layout and header format; full comparison deferred until after coordinator freeze.

## 3. Tools, Libraries, and Stage-Three Files Written
- **Agent tools used:** `read_file`, `write_file`, `edit_file`, `run_command` (sandboxed only, `BypassSandbox: false`), `update_steps`. No web search, browser, subagents, workflows, or model switching used.
- **Runtime / libraries used:** Bash, `sha256sum`, Python `3.14.4` (`GCC 15.2.0`), and bundled `python-chess` `1.11.2` (`/work/chess/__init__.py`).
- **New Stage-3 files written under `/work`:**
  - [compare_harness.py](file:///work/compare_harness.py) (`ea386af978eb2c7906e44bf9c3747fba1336d3e03017cacf951ffb97dc166770`)
  - [test_compare_controls.py](file:///work/test_compare_controls.py) (`405b75d2afa146faa433a9d35012d78e074673ef8695666bb4bd581c75b8d7a0`)
  - [run-compare-controls.sh](file:///work/run-compare-controls.sh) (`59d4e648096eab373a36ff7045b44666197310b150e75ac90e1c4ca92590f0f1`)
  - [run-compare.sh](file:///work/run-compare.sh) (`e415fddf32bee4a5676e55f5aa5b1bad899956fee8b4a0915cc41b1bb1ffc999`)
  - [compare-notes.md](file:///work/compare-notes.md)
  - [stage3-access.md](file:///work/stage3-access.md)
