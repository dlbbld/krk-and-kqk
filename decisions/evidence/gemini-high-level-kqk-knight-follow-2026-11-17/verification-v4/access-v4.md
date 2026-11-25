# Access and Environment Record: Verification v4

## 1. Model and Provider Information
- **Model:** Gemini 3.8 Flash (High) (explicit high effort)
- **Provider:** Google DeepMind
- **Environment Date:** 2026-11-17
- **Session Continuity:** Same isolated workspace and conversation following coordinator review of v3 partial run.
- **Inputs Received:** Coordinator review feedback specifying:
  - Memoization memory bounding via cache capacity capping and completed-root eviction.
  - Fix for audit prefix storage: relative to cached node, re-rooted on return.
  - Fix for `replay_and_verify_line`: resolve Black transition after `b.push(m)`, explicit White legality check, and measurement invalidation on replay failure.
  - Full output directory designated as `/work/output/full-v4`.
  - Preservation of all v1/v2/v3 files and `/work/output/full-v3`.
- No external tablebases, author programs, or outside review materials were received or accessed.

## 2. Preservation of Prior Artifacts
All initial, v2, and v3 workspace artifacts remain byte-identical:
- `kqk_knight_follow.py` (md5: `64555d729b859c3d2ade86024ac81202`)
- `access.md`
- `reading.md`
- `text-gaps.md`
- `companion-review.md`
- `run-plan.md`
- `verify_controls.py`
- `measure.py`
- `access-followup.md`
- `verification-followup.md`
- `measure_v2.py`
- `controls_v2.py`
- `access-v3.md`
- `verification-v3.md`
- `measure_v3.py`
- `controls_v3.py`
- `/work/output/full-v3` (retained intact with 54,000-start partial output)

## 3. Tools and Libraries Used
- **Runtime:** Python 3.14.4 (x86_64 Linux).
- **Chess Mechanics Library:** `python-chess` 1.11.2 located at `/work/chess`, used solely for legal move generation, basic board representation, FEN parsing, and checkmate/stalemate detection.
- **Standard Library Modules:** `resource` (for process peak RSS tracking), `json`, `argparse`, `time`, `dataclasses`, `typing`, `glob`, `re`, `tempfile`, `shutil`, `sys`, `os`.
- No network access, web browsing, external retrieval, or subagent delegation was used.
