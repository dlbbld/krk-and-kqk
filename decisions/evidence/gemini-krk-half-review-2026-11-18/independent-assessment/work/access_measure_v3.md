# Access and Environment Addendum: Stage Two Measurement Preparation (Version 3)

**Document Version:** 3.0 (Shared-Graph Preparation Checkpoint)  
**Date:** 2026-11-18  
**Stage:** Stage Two, Pre-Enumeration Shared-Graph Source Freeze  
**Prior Access Records:** [/work/access.md](file:///work/access.md), [/work/access-implementation.md](file:///work/access-implementation.md), [/work/access-v2.md](file:///work/access-v2.md), [/work/access-measure.md](file:///work/access-measure.md), and [/work/access_measure_v2.md](file:///work/access_measure_v2.md) remain frozen.

---

## 1. Observable Model, Provider, and Environment

- **Model:** Gemini 3.8 Flash (High reasoning / thinking enabled)
- **Provider:** Google / Google DeepMind
- **Host Platform:** Linux workspace environment (`/work`)
- **Isolation Status:** Fresh reviewer context. No author repository, code, test files, explanations, results, or intended resolutions are mounted or retrieved. All prior first-stage and v1/v2 measurement artifacts remain unmodified and frozen with hashes.

---

## 2. Tools and Terminal Execution

- **Terminal Execution:** Used inside the sandboxed workspace `/work` strictly for bounded checks and positive/negative controls:
  - Execution of [/work/measure_controls_v3.py](file:///work/measure_controls_v3.py) verifying all 10 controls on the shared-graph machinery and proving correspondence with v2.
  - Bounded verification of incomplete run handling and graph export via `--limit 5` test of [/work/measure_full_v3.py](file:///work/measure_full_v3.py).
  - Clean removal of temporary test artifacts.
  - Calculation of SHA-256 cryptographic hashes for all workspace files.
- **File Tools Used:**
  - `read_file` (used to inspect prior preparation reports and instructions)
  - `write_file` (used to generate `/work/measure_harness_v3.py`, `/work/measure_controls_v3.py`, `/work/measure_full_v3.py`, `/work/run_plan_v3.md`, `/work/access_measure_v3.md`, `/work/measure_prep_v3.md`)
- **Prohibited Tools:**
  - Web search, subagent delegation, model switching, and external network access were completely unused.

---

## 3. Libraries and Mechanics

- **`python-chess`:**
  - Mounted under [/work/chess/__init__.py](file:///work/chess/__init__.py).
  - Used strictly for chess legality verification, board representations, and standard terminal detection (checkmate, stalemate).
  - No external chess engines (Stockfish, Komodo, etc.), endgame tablebases (Syzygy, Nalimov, Lomonosov), or external evaluation functions were accessed.
- **Python Standard Library:**
  - `time`, `json`, `hashlib`, `argparse`, `dataclasses`, `typing`, `collections`, `traceback`, `glob`, `os`.

---

## 4. Files Accessed and Generated

- **Read-Only Input & Frozen Artifacts Preserved:**
  - [/work/prompt.md](file:///work/prompt.md)
  - [/work/instructions.md](file:///work/instructions.md)
  - [/work/02-measure.md](file:///work/02-measure.md)
  - [/work/reading.md](file:///work/reading.md)
  - [/work/access.md](file:///work/access.md)
  - [/work/krk.py](file:///work/krk.py)
  - [/work/errata.md](file:///work/errata.md)
  - [/work/games.md](file:///work/games.md)
  - [/work/usability.md](file:///work/usability.md)
  - [/work/access-implementation.md](file:///work/access-implementation.md)
  - [/work/krk_v2.py](file:///work/krk_v2.py)
  - [/work/errata_games.md](file:///work/errata_games.md)
  - [/work/direction_controls.md](file:///work/direction_controls.md)
  - [/work/access-v2.md](file:///work/access-v2.md)
  - [/work/measure_harness.py](file:///work/measure_harness.py)
  - [/work/measure_controls.py](file:///work/measure_controls.py)
  - [/work/control_output.json](file:///work/control_output.json)
  - [/work/measure_full.py](file:///work/measure_full.py)
  - [/work/run-plan.md](file:///work/run-plan.md)
  - [/work/access-measure.md](file:///work/access-measure.md)
  - [/work/measure-prep.md](file:///work/measure-prep.md)
  - [/work/measure_harness_v2.py](file:///work/measure_harness_v2.py)
  - [/work/measure_controls_v2.py](file:///work/measure_controls_v2.py)
  - [/work/control_output_v2.json](file:///work/control_output_v2.json)
  - [/work/measure_full_v2.py](file:///work/measure_full_v2.py)
  - [/work/run_plan_v2.md](file:///work/run_plan_v2.md)
  - [/work/access_measure_v2.md](file:///work/access_measure_v2.md)
  - [/work/measure_prep_v2.md](file:///work/measure_prep_v2.md)
- **New Shared-Graph Artifacts Created in this Checkpoint:**
  - [/work/measure_harness_v3.py](file:///work/measure_harness_v3.py): Shared-graph measurement harness with single state expansion and DAG analysis.
  - [/work/measure_controls_v3.py](file:///work/measure_controls_v3.py): 10-part production control suite verifying shared-graph logic and v3/v2 correspondence.
  - [/work/control_output_v3.json](file:///work/control_output_v3.json): Machine-readable results of the 10 controls.
  - [/work/measure_full_v3.py](file:///work/measure_full_v3.py): Full-domain shared-graph runner supporting graph export and streaming outputs.
  - [/work/run_plan_v3.md](file:///work/run_plan_v3.md): Revised execution plan and resource strategy.
  - [/work/access_measure_v3.md](file:///work/access_measure_v3.md): This document.
  - [/work/measure_prep_v3.md](file:///work/measure_prep_v3.md): Final preparation report with full cryptographic hash table.

---

## 5. Input History and Clarifications

- **Clarifications Received:** None.
- **Full-Domain Enumeration Status:** Bounded controls only; full enumeration has NOT been executed, awaiting coordinator freeze.
