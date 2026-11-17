# Access and Environment Record: Verification v3

## 1. Model and Provider Information
- **Model:** Gemini 3.8 Flash (High) (explicit high effort)
- **Provider:** Google DeepMind
- **Environment Date:** 2026-11-17
- **Session Continuity:** Same isolated workspace and conversation following the coordinator's Git freeze of the v2 checkpoint.
- **Inputs Received:** Coordinator review feedback identifying remaining verifier defects and specifications for v3. No external tablebases, author programs, or outside review materials received.

## 2. Preservation of Prior Artifacts
All initial and v2 workspace artifacts remain byte-identical and unmodified:
- `kqk_knight_follow.py` (md5: `64555d729b859c3d2ade86024ac81202`)
- `access.md` (md5: `9a88d36a2c797645caa54976d85e2e34`)
- `reading.md` (md5: `e7921a1d10c840786b2960a118d55689`)
- `text-gaps.md` (md5: `e653a2d0febb0fe7db6677d47f5a8e05`)
- `companion-review.md` (md5: `d4fb55acad87d43692efe79242c0c555`)
- `run-plan.md` (md5: `c4c3f22bc48f91dddff6e78b074e9992`)
- `measure_v2.py`
- `controls_v2.py`
- `access-followup.md`
- `verification-followup.md`

All project inputs (`/work/prompt.md`, `/work/method.md`, `/work/companion`, `/work/chess`) remain untouched.

## 3. Tools and Libraries Used
- **Runtime:** Python 3.14.4 (x86_64 Linux).
- **Chess Mechanics Library:** `python-chess` 1.11.2 located at `/work/chess`, used solely for legal move generation, basic board representation, FEN parsing, and checkmate/stalemate detection.
- **Standard Library Modules:** `resource` (for process peak RSS tracking), `json`, `argparse`, `time`, `dataclasses`, `typing`, `glob`, `re`, `tempfile`.
- No network access, web browsing, external retrieval, or subagent delegation was used.
