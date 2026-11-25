# Access and Environment Addendum: V2 Implementation and Replay

**Document Version:** 1.0 (Addendum to `/work/access.md` and `/work/access-implementation.md`)  
**Date:** 2026-11-17  
**Stage:** Stage 1, Pre-Measurement Verification and Control Checkpoint

---

## 1. Observable Model, Provider, and Environment

- **Model:** Gemini 3.8 Flash (High)
- **Provider:** Google / Google DeepMind
- **Execution Mode:** High reasoning / thinking enabled
- **Isolation Status:** Fresh reviewer workspace. Zero external code, author repositories, prior chats, or external network context mounted. All previously frozen files remain unmodified and intact.

---

## 2. Tools and Terminal Execution in this Turn

- **Terminal Execution:** Used inside the sandboxed workspace `/work` for local verification:
  - `ls -la /work` (file existence check)
  - Python commands executing game verification and rule testing
  - `python3 /work/krk_v2.py "8/8/8/4k3/8/3R4/8/2K5 w - - 0 1"` (verifying tied direction candidate generation)
  - `python3 /work/check_games.py` (executing full 4-game replay verification and control tests)
- **File Tools Used:**
  - `write_file` (created `/work/krk_v2.py`, `/work/check_games.py`, `/work/errata_games.md`, `/work/direction_controls.md`, `/work/access-v2.md`)
  - `read_file` (used to verify file structures)
- **Prohibited Actions:** No network queries, no external repositories, no engine evaluations, no tablebases, no model switches, and no delegation.

---

## 3. Libraries and Mechanics

- **`python-chess`:** Mounted under `/work/chess`, utilized strictly for chess move legality and terminal detection. No chess heuristics or search algorithms used.
- **Standard Library:** Python 3.14 standard modules (`sys`, `chess`, `argparse`, `dataclasses`, `typing`).

---

## 4. File Manifest and Preservation

- **Frozen First-Stage Artifacts Preserved Intact:**
  - `/work/prompt.md`
  - `/work/instructions.md`
  - `/work/reading.md`
  - `/work/access.md`
  - `/work/krk.py`
  - `/work/errata.md`
  - `/work/games.md`
  - `/work/usability.md`
  - `/work/access-implementation.md`
- **New Artifacts Created in this Turn:**
  - `/work/krk_v2.py`: Independent implementation exposing all permitted choices and successor memories without tie-breaking direction suppression.
  - `/work/check_games.py`: Executable game replay and control verification harness.
  - `/work/replay_output.txt`: Captured stdout log from running `/work/check_games.py`.
  - `/work/errata_games.md`: Documentation of typographical pre-move FEN transcription corrections in Game 2 Moves 4 and 5.
  - `/work/direction_controls.md`: Documentation of reviewer implementation correction, control proofs, and method taxonomy.
  - `/work/access-v2.md`: This access log.

---

## 5. Clarifications and Input History

- **Clarifications Received:** None.
- **Method Modifications:** Zero. The creation of `krk_v2.py` is strictly a reviewer implementation correction to satisfy the prompt mandate of returning every permitted candidate and successor state without arbitrary pruning.
