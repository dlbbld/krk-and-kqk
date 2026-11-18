# Access and Environment Addendum: Stage Two Measurement Preparation (Version 4)

**Document Version:** 4.0 (Scalable Shared-Graph Preparation Checkpoint)  
**Date:** 2026-11-18  
**Stage:** Stage Two, Pre-Enumeration Scalable Shared-Graph Source Freeze  
**Prior Access Records:** [/work/access.md](file:///work/access.md), [/work/access-implementation.md](file:///work/access-implementation.md), [/work/access-v2.md](file:///work/access-v2.md), [/work/access-measure.md](file:///work/access-measure.md), [/work/access_measure_v2.md](file:///work/access_measure_v2.md), and [/work/access_measure_v3.md](file:///work/access_measure_v3.md) remain frozen.

---

## 1. Observable Model, Provider, and Environment

- **Model:** Gemini 3.8 Flash (High reasoning / thinking enabled)
- **Provider:** Google / Google DeepMind
- **Host Platform:** Linux workspace environment (`/work`)
- **Isolation Status:** Fresh reviewer context. No author repository, code, test files, explanations, results, or intended resolutions are mounted or retrieved. All prior artifacts remain unmodified and frozen with hashes.

---

## 2. Tools and Terminal Execution

- **Terminal Execution:** Used inside the sandboxed workspace `/work` strictly for bounded checks and positive/negative controls:
  - Focused positive/negative king-guard tests verifying the implementation fix in [/work/krk_v3.py](file:///work/krk_v3.py).
  - Execution of [/work/measure_controls_v4.py](file:///work/measure_controls_v4.py) verifying all 10 controls on the v4 shared-graph harness.
  - Bounded benchmark of 500 roots reporting actual resident memory (130.88 MB RSS) and runtime (4.54s).
  - Bounded smoke test of [/work/measure_full_v4.py](file:///work/measure_full_v4.py) with `--limit 5` validating streaming JSONL and incomplete summary metrics.
  - Calculation of SHA-256 cryptographic hashes for all workspace files.
- **File Tools Used:**
  - `read_file` (used to inspect instructions, frozen selectors, and prior preparation reports)
  - `write_file` (used to generate `/work/krk_v3.py`, `/work/implementation-errata-v3.md`, `/work/measure_harness_v4.py`, `/work/measure_controls_v4.py`, `/work/measure_full_v4.py`, `/work/run_plan_v4.md`, `/work/access_measure_v4.md`, `/work/measure_prep_v4.md`)
  - `edit_file` (used to insert the exact literal king-guard check into `krk_v3.py`)
- **Prohibited Tools:**
  - Web search, subagent delegation, model switching, and external network access were completely unused.

---

## 3. Libraries and Mechanics

- **`python-chess`:**
  - Mounted under [/work/chess/__init__.py](file:///work/chess/__init__.py).
  - Used strictly for chess legality verification, board representations, and standard terminal detection (checkmate, stalemate).
  - No external chess engines (Stockfish, Komodo, etc.), endgame tablebases (Syzygy, Nalimov, Lomonosov), or external evaluation functions were accessed.
- **Python Standard Library:**
  - `time`, `json`, `hashlib`, `resource`, `argparse`, `dataclasses`, `typing`, `collections`, `traceback`, `os`, `glob`.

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
  - [/work/measure_harness_v3.py](file:///work/measure_harness_v3.py)
  - [/work/measure_controls_v3.py](file:///work/measure_controls_v3.py)
  - [/work/control_output_v3.json](file:///work/control_output_v3.json)
  - [/work/measure_full_v3.py](file:///work/measure_full_v3.py)
  - [/work/run_plan_v3.md](file:///work/run_plan_v3.md)
  - [/work/access_measure_v3.md](file:///work/access_measure_v3.md)
  - [/work/measure_prep_v3.md](file:///work/measure_prep_v3.md)
- **New Artifacts Created in this Checkpoint:**
  - [/work/krk_v3.py](file:///work/krk_v3.py): Implementation-corrected selector module (literal king-guard check).
  - [/work/implementation-errata-v3.md](file:///work/implementation-errata-v3.md): Documentation of the coding defect, retraction of prior control wording, diff, and sample games verification.
  - [/work/measure_harness_v4.py](file:///work/measure_harness_v4.py): Scalable shared-graph harness supporting all three scopes with backward flag propagation.
  - [/work/measure_controls_v4.py](file:///work/measure_controls_v4.py): 10-part production control suite verifying king guards, v3/v4 correspondence, synthetic repetition, and bounded benchmarks.
  - [/work/control_output_v4.json](file:///work/control_output_v4.json): Machine-readable results of the 10 controls.
  - [/work/measure_full_v4.py](file:///work/measure_full_v4.py): Full-domain scalable shared-graph runner with memory monitoring and graph export.
  - [/work/run_plan_v4.md](file:///work/run_plan_v4.md): Revised execution plan and resource strategy.
  - [/work/access_measure_v4.md](file:///work/access_measure_v4.md): This document.
  - [/work/measure_prep_v4.md](file:///work/measure_prep_v4.md): Final preparation report with complete cryptographic hash manifest.

---

## 5. Input History and Clarifications

- **Clarifications Received:** None.
- **Full-Domain Enumeration Status:** Bounded controls only; full enumeration has NOT been executed, awaiting coordinator freeze.
