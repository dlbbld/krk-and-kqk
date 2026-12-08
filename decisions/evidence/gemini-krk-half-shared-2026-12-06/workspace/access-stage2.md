# Stage-Two Access Addendum

**Date and local session start time:** `2026-12-06` (`2026-12-06T02:15:47+01:00`, macOS).
*(Stage-1 `access.md` remains frozen and unmodified.)*

---

## 1. Model and provider

- **Provider / agent harness:** Google DeepMind — Antigravity CLI coding assistant (`Antigravity`).
- **Model / setting (human-readable):** Google Gemini 4 Carbon (High reasoning mode), continued in the same conversation thread (`a93fc4ee-150c-4cbb-802c-8920a5213621`).
- **Exact model checkpoint / build version:** Unknown from inside the model session.

---

## 2. Tools and libraries used in Stage 2

- **Harness tools invoked:**
  - `read_file` — read `02-measure.md` and `blind-result/summary.json`.
  - `run_command` (`zsh` on macOS) — list `blind-result/`, compute SHA-256 checksums (`shasum -a 256`) of `selector.py`, `reading.md`, and `instructions.md`, inspect the first 5 lines of `blind-result/per-start.tsv` and `blind-result/reached.tsv`, and run read-only Python verification snippets importing the frozen `selector.py` to reproduce the 37-move longest line and the 2-occurrence board-history witness.
  - `write_file` — write `measurement.md` and `access-stage2.md`.
  - **Tools not invoked:** `edit_file`, `search_web`, `invoke_subagent`, `ask_question`, and all task/scheduling tools were not used in Stage 2.
- **Runtime and libraries:**
  - Python `3.12.8` (`/usr/local/bin/python3`), `python-chess` `1.11.1`, and Python standard library (`collections.deque`, `json`, `re`), plus macOS `shasum`.

---

## 3. Files read and written in Stage 2

- **New Stage-2 inputs read:**
  1. `/Users/reviewer/review-2026-12-06/gemini/krk-half/02-measure.md`
  2. `/Users/reviewer/review-2026-12-06/gemini/krk-half/blind-result/summary.json`
  3. `/Users/reviewer/review-2026-12-06/gemini/krk-half/blind-result/per-start.tsv` (first 5 lines via `head -n 5`)
  4. `/Users/reviewer/review-2026-12-06/gemini/krk-half/blind-result/reached.tsv` (first 5 lines via `head -n 5`)
  5. `/Users/reviewer/review-2026-12-06/gemini/krk-half/blind-result/findings.jsonl` (verified `0`-byte size via `ls -l`)
- **Stage-1 files read (checksummed / imported read-only without modification):**
  - `/Users/reviewer/review-2026-12-06/gemini/krk-half/selector.py`
  - `/Users/reviewer/review-2026-12-06/gemini/krk-half/reading.md`
  - `/Users/reviewer/review-2026-12-06/gemini/krk-half/instructions.md`
- **Stage-2 deliverables written:**
  1. `/Users/reviewer/review-2026-12-06/gemini/krk-half/measurement.md`
  2. `/Users/reviewer/review-2026-12-06/gemini/krk-half/access-stage2.md`

---

## 4. Automatically loaded context and additional inputs

- **User request:** Stage-2 prompt instructing execution of `02-measure.md` using `blind-result/` without modifying `selector.py` or first-stage files, accompanied by `<ADDITIONAL_METADATA>` (`2026-12-06T02:15:47+01:00`).
- **System message:** A harness `<SYSTEM_MESSAGE>` (`timestamp=2026-12-06T01:15:47Z`) notifying that background tasks/subagents were stopped due to a server restart between Stage 1 and Stage 2 (none were running).
- **Clarifications / author materials:** None received and none accessed. As noted in Stage 1, host-level isolation outside observable session state cannot be independently certified from inside the model context.
