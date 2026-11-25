# Stage-Two Access Addendum: Measurement Harness & Controls Checkpoint

## Checkpoint Scope
- **Stage:** Stage two, operational checkpoint — implemented `/work/measurement.py` and `/work/test_measurement_controls.py`, ran all 10 harness controls and a bounded 97-start spread smoke check, and stopped prior to full-domain enumeration so the coordinator can freeze the exact source in Git.
- **Frozen first-stage files left unchanged:** `/work/prompt.md`, `/work/instructions.md`, `/work/reading.md`, `/work/access.md`, `/work/access-reading-resume.md`, `/work/knight_follow.py`, `/work/check_games.py`, `/work/games.md`, `/work/erratum.md`, `/work/usability.md`, `/work/access-implementation.md`.

## Observable Model, Provider, and Effort
- **Model (human-readable name from session metadata):** Gemini 4 Argon.
- **Effort level:** High.
- **Provider / Agent harness:** Google DeepMind / Antigravity CLI environment.
- **Exact model version / checkpoint / API identifier:** Unknown (not exposed in session metadata).

## Date and Time
- **Stage-two turn timestamp (from `<ADDITIONAL_METADATA>`):** `2026-11-18T17:07:10Z`.
- **Smoke run timestamps (from `/work/smoke.log`):** `2026-11-18T17:14:42Z` to `2026-11-18T17:14:48Z`.

## Runtime, Tools, and Libraries Used
- **Python:** `Python 3.14.4`
- **External chess library:** `python-chess` `1.11.2` (from `/work/chess`, used strictly for board state, legal move generation, attack bitboards for independent domain counting, SAN/UCI formatting, and witness replay checks including `is_repetition(3)` and `can_claim_fifty_moves()`).
- **Python standard library modules:** `__future__`, `argparse`, `collections`, `csv`, `dataclasses`, `datetime`, `hashlib`, `json`, `pathlib`, `sys`, `time`, `typing`.
- **Tools used in this turn:**
  - `write_file` (created `/work/measurement.py`, `/work/test_measurement_controls.py`, `/work/measurement-plan.md`, `/work/access-measurement.md`)
  - `edit_file` (fixed control-selector memory guard in `/work/test_measurement_controls.py`)
  - `run_command` (sandboxed, `BypassSandbox: false`; ran `/work/test_measurement_controls.py`, ran bounded 97-start smoke test of `/work/measurement.py`, computed `sha256sum` of frozen and harness files)
- **Prohibited tools not used:** `search_web`, delegation/subagents, `swarm`, `run_workflow`, model switching.

## Files Read in This Turn
- No additional external or author files were read in this turn; all first-stage inputs (`/work/prompt.md`, `/work/instructions.md`) and created first-stage files remained in conversation context from the prior turns, and `/work/knight_follow.py` was imported directly at runtime by `/work/measurement.py` and `/work/test_measurement_controls.py`.
- No author code, author results, tests, or other reviews were accessed.

## Automatically Loaded Context and Environment Documents
- Same harness system prompt sections listed in `/work/access.md` (`<identity>`, `<terminal_sandbox>`, `<artifacts>`, `<conversation_transcript>`, `<guidelines>`, `<communication_style>`, `<slash_commands>`, `<messaging>`, `<subagents>`, `<skills>` with the same 5 unopened built-in skill paths, `<user_information>`).
- System restart notice (`<SYSTEM_MESSAGE>` at `2026-11-18T17:07:10Z` noting any background tasks/subagents were stopped; none were active).

## Clarifications and Additional Input Received
- **Method clarifications:** None.
- **Stage-two prompt & operational checkpoint:** Supplied measurement requirements (independent start count, full branch/memory exploration, chess-outcome vs. DEEP RED / `(*)` / instruction-gap separation, exact board-history repetition on both turns across distinct memories, exact 50-move boundary accounting, audit propagation through shared/cached subgraphs, harness controls, and stopping after controls/smoke before full-domain execution).

## Conversation / Tool Trace Availability
- **Limitation note:** The Antigravity harness stores session transcripts at `/home/reviewer/.gemini/antigravity-cli/brain/4aa1b5b8-e314-4bb5-a280-083b8e061302/.system_generated/logs/transcript.jsonl` (outside `/work`), which is managed by the external harness and was not copied into `/work` or independently audited from inside this turn. Command stdout logs for this checkpoint are preserved directly in `/work/controls.log` and `/work/smoke.log` (along with `/work/smoke-summary.json` and `/work/smoke-per-start.csv`).

## Files Created in This Checkpoint
- `/work/measurement.py` (`sha256: dda73b1d7ea5176948275e50218c036ba990e7ca4a77755428f2bb2b1ed1e0f1`)
- `/work/test_measurement_controls.py` (`sha256: bab18a6e2afb15329c044619e5f900684861041051c4a6e740d54150f0262722`)
- `/work/controls.log` — stdout log of all 10 passing controls.
- `/work/smoke.log`, `/work/smoke-summary.json`, `/work/smoke-per-start.csv` — bounded 97-start spread smoke run logs/outputs (`exhaustive=False`).
- `/work/measurement-plan.md` — completeness proof, hashes, runtime/memory estimate, and post-freeze commands.
- `/work/access-measurement.md` — this addendum.
