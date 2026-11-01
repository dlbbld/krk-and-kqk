# Revised Measurement Access & Execution Record

**Review Profile:** Isolated Gemini 3.8 Flash HIGH Review  
**Date:** 2026-11-01  
**Status:** Preparation Complete (`full_run_started: false`)  

---

## 1. Operating Environment & Configuration

- **Workspace Path:** `/work`
- **Host Platform:** Linux 6.6.137+ x86_64
- **Runtime Environment:** Python 3.10+ with standard read-only `chess` library (v1.11.2) located at `/work/chess`.
- **Model / Provider:** Isolated Gemini 3.8 Flash, high effort setting.
- **Isolation Boundaries:**
  - Standard sandboxed execution without network access.
  - No author repositories, code, explanations, test harnesses, or intended fixes were mounted or accessible.
  - Prior first-stage and v1–v4 preparation artifacts remain frozen and read-only.

---

## 2. Coordinator Artifact Inspection

During this turn, the coordinator supplied `/work/original-measurement/`, containing the raw partial run of `harness_v4.py` against the original frozen `selector.py`:
- `measurement_progress.jsonl`: 696 evaluated starts, 640 successes, 56 labelled `INSTRUCTION_GAP` failures.
- `measurement_summary.json`: Incomplete run metadata, subset metrics ($L_{\max}=46$, mean $30.898$), all-start metrics undefined.
- `measurement.md`: Publication report draft documenting the partial run.

### Concrete Failure Inspection:
- Start FEN: `8/8/8/8/8/8/R7/K2k4 w - - 0 1` (White Ka1, Ra2; Black Kd1).
- Selecting rule: Rule 1.1 ("Half cage now").
- Prescribed move: `a2c2`.
- Subsequent Black move: `d1c2` (rook capture).
- Following ply: White rook missing, triggering `InstructionGapError("Phase 2 Entry")`.
- Root cause: `board.is_attacked_by(chess.WHITE, dest)` evaluated to `True` because the White rook on `a2` attacked `c2` prior to the move, bypassing the king-guard check.
- All 56 failures were replayed: 100% (56/56) were identical rook blunders under Rule 1.1 leading to rook capture by Black king and insufficient material.

---

## 3. Terminal Execution Log

The following commands were executed during this preparation turn:

1. `ls -la /work`: Verified presence of workspace files and directories.
2. `py_compile /work/selector_revised.py`: Confirmed syntactic validity of the revised selector.
3. `py_compile /work/harness_revised.py`: Confirmed syntactic validity of the revised harness.
4. `py_compile /work/controls_revised.py`: Confirmed syntactic validity of the revised control suite.
5. `python3 /work/controls_revised.py`: Executed all 24 verification controls. Outcome: **ALL 24 CONTROLS PASSED**.
6. `python3 /work/harness_revised.py --smoke`: Executed bounded smoke evaluation on the 6 designated starts. Outcome: **6/6 SUCCESSFUL**, witnesses verified.
7. `sha256sum`: Computed exact cryptographic digests of all modified and referenced files.

---

## 4. Cryptographic File Hashes (SHA-256)

| File | SHA-256 Digest | Status |
|---|---|---|
| `/work/instructions.md` | `ef657f657acda977c252396d5537e5a15bd202da9ed5aa2f609126884d09fc0c` | Frozen Read-Only |
| `/work/reading.md` | `9b3ff8f6733ec5fa7218683ecda95d0ae9a9f24345f8f8702c2e9d2ca1c676d1` | Frozen Read-Only |
| `/work/selector.py` | `88e995a6332f1c48af22c743712a0e9451f85731ca3b33a7d196cac9ff1a1ea4` | Frozen Read-Only |
| `/work/selector_revised.py` | `a97e9beec858204f8756dfb8ec3a15cbef1f566e0eeb9094f867c14af1ec2a47` | Created |
| `/work/harness_v4.py` | `b3bd4de4056bf7b426dd2ea8870cbf17db32040c8cc246702acaba767b7d9ad7` | Frozen Read-Only |
| `/work/harness_revised.py` | `276f8bb294d7561bf9f0469903dd72ed7e5f2bf735700867bfef666fd2dcf134` | Created |
| `/work/controls_v4.py` | `16272fc767a96766db3254b4b60666104cb541ee0b9137bdcac1170d350544bf` | Frozen Read-Only |
| `/work/controls_revised.py` | `80d982b0a2923910675e75aad2d19d8c5b82d565128b77e36f5a5ab2062360ee` | Created |
| `/work/implementation-revision.md` | `fb29aec04a683949d0b4cc469b6190433db0c56b4f310fa172e46a17750e371b` | Created |
| `/work/revised-plan.md` | `d3999d91279d947263ee817444ddb3306b5cbaf9f0416181e7bc163a50aad9f6` | Created |
| `/work/revised-ready.json` | `49dd95c7f9696386e5ee5c90c59ba20c56e76ed628904da7bad3e34454033b8a` | Created |
