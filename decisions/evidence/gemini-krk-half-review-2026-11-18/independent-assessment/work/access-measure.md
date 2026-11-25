# Access and Environment Addendum: Stage Two Measurement Preparation

**Document Version:** 1.0 (Measurement Preparation Checkpoint)  
**Date:** 2026-11-17  
**Stage:** Stage Two, Pre-Enumeration Harness Freeze  
**Prior Access Records:** `/work/access.md`, `/work/access-implementation.md`, `/work/access-v2.md` remain frozen.

---

## 1. Observable Model, Provider, and Environment

- **Model:** Gemini 3.8 Flash (High)
- **Provider:** Google / Google DeepMind
- **Execution Mode:** High reasoning / thinking enabled
- **Isolation Status:** Fresh reviewer workspace. No author repository, code, explanations, results, or intended resolutions are available. All prior first-stage artifacts remain unmodified and frozen with hashes.

---

## 2. Tools and Terminal Execution

- **Terminal Execution:** Used inside the sandboxed workspace `/work` strictly for bounded checks and positive/negative controls:
  - Derivation of the exact number of legal KRK starts (175,168) via python script.
  - Execution of `/work/measure_controls.py` verifying all 9 harness controls.
  - Bounded smoke test of `/work/measure_full.py` on 5 starts with immediate output validation and cleanup.
  - Computation of cryptographic SHA-256 hashes for all workspace files.
  - Cancellation of background tasks to enforce the constraint: *"STOP BEFORE full-domain enumeration, so the exact harness can be frozen and committed first."*
- **File Tools Used:**
  - `read_file` (used to inspect `/work/02-measure.md` and verification outputs)
  - `write_file` (used to generate `/work/measure_harness.py`, `/work/measure_controls.py`, `/work/measure_full.py`, `/work/run-plan.md`, `/work/access-measure.md`, `/work/measure-prep.md`)
  - `edit_file` (used to tune harness data keys and clean limit conditions)
- **Prohibited Tools:**
  - `search_web`, `invoke_subagent`, `define_subagent`, and external network access were completely unused.

---

## 3. Libraries and Mechanics

- **`python-chess`:**
  - Mounted under `/work/chess/__init__.py`.
  - Used exclusively for chess legality filtering, board representation, and checkmate/stalemate detection.
  - No external chess engines (Stockfish, etc.), endgame tablebases (Syzygy, Nalimov), or external evaluation functions were accessed or used.
- **Python Standard Library:**
  - `time`, `json`, `hashlib`, `argparse`, `dataclasses`, `typing`, `chess`.

---

## 4. Files Accessed and Generated

- **Read-Only Input & Frozen Artifacts Preserved:**
  - `/work/prompt.md`
  - `/work/instructions.md`
  - `/work/02-measure.md`
  - `/work/reading.md`
  - `/work/access.md`
  - `/work/krk.py`
  - `/work/errata.md`
  - `/work/games.md`
  - `/work/usability.md`
  - `/work/access-implementation.md`
  - `/work/krk_v2.py`
  - `/work/errata_games.md`
  - `/work/direction_controls.md`
  - `/work/access-v2.md`
- **New Artifacts Created in this Checkpoint:**
  - `/work/measure_harness.py`: Generic independent measurement harness.
  - `/work/measure_controls.py`: 9-part control suite verifying harness integrity.
  - `/work/control_output.json`: Machine-readable results of the 9 controls.
  - `/work/measure_full.py`: Full-domain enumeration runner.
  - `/work/run-plan.md`: Comprehensive execution plan, commands, and resource bounds.
  - `/work/access-measure.md`: This document.
  - `/work/measure-prep.md`: Final preparation and readiness report.

---

## 5. Input History and Clarifications

- **Clarifications Received:** None.
- **Full-Domain Enumeration Status:** Bounded controls only; full enumeration has NOT been executed, awaiting coordinator freeze.
