# Access addendum, stage two

Date: 2026-11-18. This file is the stage-two access record. `access.md` is the frozen first-stage record and was not edited.

## Model

The session text identifies the model as Grok 4.7, released by xAI. No separate build hash or snapshot id was available.

This stage is a continuation of the same task after an earlier portion ran out of context. An automatic compaction summary of that portion was part of the message that resumed the work. The summary is a record of this task, not an author repository and not a published explanation of the method. It was used to resume. The original stage-one tool trace was not re-opened. The summary named session segment files under `/Users/reviewer/.grok/sessions/%2FUsers%2Freviewer%2Fgate-2026-11-18%2Fgrok%2Fkrk-half/f063155d-a1cf-401b-85f7-c175d747bcd1/compaction/`. Those files were not read. The domain run's own stdout was kept by the tool log and by `measurement_run.log`.

No claim is made that this continuation is a second independent reading of the chess instructions by someone who had never seen them. The method source was already on disk and was hashed, not rewritten.

## Tools and libraries

- Session tools used: file read, search, directory listing, file edit, file create, and the shell.
- Python 3.12.8.
- python-chess 1.11.1, for `is_valid`, legal-move comparison, check, mate, and PGN SAN. It did not choose method moves, add a safety filter, or replace a written rule. No chess engine and no tablebase was called.
- No browser and no web search. The task is not a web application, so the browser-verification rule in the user settings was not applied.

Commands:

- `python3 measure_krk.py controls` and `python3 measure_krk.py smoke`, with `PYTHONPATH` set to this folder, on the file that was then hashed.
- The domain command recorded in `measurement.md`.
- A post-run replay of the longest line through `krk_half.select`.
- A post-run comparison of the harness Black-move generator with python-chess on every legal Black-to-move KRK placement whose kings do not touch.

`python3 krk_half.py probe` was not run. The selector file was not executed as a program.

## Files read

- `02-measure.md` (the stage-two instructions, in full)
- `measure_krk.py` (the harness, read and then edited before its pre-run hash)
- `krk_half.py` (sections needed to call the frozen selector and to see which rules are starred: memory and decision types, legal-move construction, phase-two returns, the axis rules, and tightening). It was not modified.
- `instructions.md` lines 108–120, to quote the `(*)` sentence in `measurement.md`
- `access.md` (in full, so this addendum could sit beside it without changing it)
- `measurement_summary.json` and `measurement_run.log` after the run produced them
- The long-running-background-tasks skill file, because the domain command was a long shell job. It was not used as chess input.

Hashed but not read in this stage: `reading.md`. The workspace listing also showed `prompt.md`, `games.md`, `usability.md`, and `__pycache__/krk_half.cpython-312.pyc`. Those were not opened for the measurement. No author implementation, author test, or author measurement was present in the workspace listing, and none was fetched.

## Files written

- `measure_krk.py` (harness; identity fixed before the domain run)
- `measurement_identity.txt` (pre-run hashes)
- `measurement_run.log`, `measurement_summary.json`, `measurement_findings.jsonl` (produced by the domain command)
- `measurement.md`
- `access-stage2.md`

## Environment text that was loaded and not used as chess input

The session listed skill and workflow names and paths. Only `long-running-background-tasks/SKILL.md` was opened, and only for how to wait on the domain process. The other names were not opened: build-with-ai, create-skill, create-workflow, design, docx, execute-plan, game-assets, imagine, learn, pdf, pptx, resume-claude, resume-codex, resume-cursor, review, skill-design-principles, statusline, threejs-frame-conventions, deep-research, learn-traces.

User settings required direct wording and, for web applications, a browser check. Operating-system information said macOS and zsh. The agent instructions for software work were in force. None of that is a source for the chess rules.

No saved memory of this method was disclosed beyond the continuation summary described above. Identity of any human author is not inferred.
