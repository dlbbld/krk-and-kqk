# Access addendum, stage two

Date: 2026-11-18.

This addendum covers the measurement stage. The first-stage record in `access.md` is unchanged. This file does not certify that the workspace was isolated from the author's materials, and it does not confirm the written instructions in full. The chess-outcome figures are in `measurement.md`. Two instruction findings remain: the rule 3.2 guarantee counterexample, and the 2×2 one-line lock-square wording. Neither changed a candidate inside the measured tree.

## Model and session

The session prompt identifies the model as Grok 4.7, released by xAI. That is the identity given in this session. It is not an independent certification of the serving model.

The date in the session's user information is 2026-11-18. The operating system is macOS and the shell is zsh. The workspace path is `/Users/reviewer/gate-2026-11-18/grok/kqk-knight-follow`.

This writing pass is the same session after the context was compacted. The compaction summary injected into the continuation is a record of the earlier part of this session. It is not an author document, a prior review, or an earlier version of the instructions. At the start of the session no prior memory of this project's rules or implementation was recalled. Ordinary chess knowledge was already available and was used.

## Tools and libraries

- The session's file and shell tools: read files, search file contents, list directories, write files, edit files, and run shell commands.
- Python 3.12, as used to run the harness (`kqk_knight_follow.cpython-312`).
- `python-chess` 1.11.1, imported as `chess`. It supplied legality, legal-move generation, SAN, and terminal and draw detection. It did not choose method moves or replace a written rule.
- No chess engine, tablebase, or network lookup was used.
- No browser was used. This is not a web application.
- No MCP tool was called.

## User inputs

Two user messages, and no further clarification:

1. "Read prompt.md and instructions.md in this folder, then follow prompt.md."
2. "Your first-stage artifacts are saved. Read 02-measure.md in this folder and follow it."

The measurement task is `02-measure.md`. No author result and no author program was consulted. No comparison with an author implementation was started.

## Files opened as text in this stage

Stage-two task and frozen method, read in order to measure it without changing the selector:

- `02-measure.md`
- `kqk_knight_follow.py` (memory, `select`, the rule functions, `terminal_kind`, `white_move_finding`, `_exit_note`, and the starred-rule set)

Library source, read to use the draw predicates as python-chess defines them:

- `/Library/Frameworks/Python.framework/Versions/3.12/lib/python3.12/site-packages/chess/__init__.py`, the draw and repetition methods around lines 2173–2305

Measurement artifacts, read after the official run:

- `measurement.md`
- `measurement-summary.json`
- `measurement-full.log` (opening lines, the hash line, and the `EXIT:0` ending)
- `measurement-harness.sha256`
- `measure_kqk.py` (the harness that produced the official result; portions read again in this continuation to explain the exit-audit counters)
- `measurement-dev-800.md` and `measurement-dev-800.json` (the earlier 800-start subset; opening lines only in this continuation)

Frozen first-stage access record, read and not edited:

- `access.md`

Own session trace, read in this continuation to list what the stage opened:

- `/Users/reviewer/.grok/sessions/%2FUsers%2Freviewer%2Fgate-2026-11-18%2Fgrok%2Fkqk-knight-follow/28cc3521-a58c-4b23-9b9c-65494b5cdbc2/compaction/INDEX.md`
- the same directory's `segment_001.md` (metadata, file-read list, and command list)

`prompt.md` and `instructions.md` were opened in the first stage. In this stage their bytes were hashed. They were not opened again as method text.

## Files whose bytes were hashed

Before measuring, `shasum -a 256` read:

- `instructions.md` `6477cd7abe830a3485fe456ac93bbdfc8cccd51acfba321e988fe32c017d4d57`
- `reading.md` `54c24078e7b6f056863c9d4275c05117aedcfd8d7ef27747e6f34ca38de65567`
- `kqk_knight_follow.py` `0e41d7f99bab494e730ed56d7da27310821cca589006e1a26ef5d6c1551efcc0`
- `games.md` `ec0dcc41f12326ec8a6e19ca1405dd3c2b05c6aac784bb90b1679b4a36bff693`
- `usability.md` `f568a585bd05a1130ce55278488e569054f17fe70e9cefcc0102078f0deaa6b7`
- `access.md` `1987cd6b41ded60e954df458602d25a1ee87594e737416dde00055b3a7289022`
- `prompt.md` `0fc69fefcbaac53785bacd7c104896f6a591e5e378a8701059671cd37d915c0f`

The official harness identity, recorded in `measurement-harness.sha256` before the domain run and matched at runtime:

- `measure_kqk.py` `e472019de3021a495f672488b356a65c6e5dc6bb94673c3d46bb79a859cacd12`

The 800-start development harness, a different file, hashed `c3bf2c3d344b68ff208f51ee002ab4e01b4bb9502aab69e4a5442dbf1e1d45ab`. That identity produced `measurement-dev-800.md` and `measurement-dev-800.json` only.

## Other inputs from this session

- Scratch probes in `/tmp`, written and run by this session: `/tmp/kqk_struct_probe.py` and `/tmp/kqk_rep_probe.py`. They are not the official measurement. The domain repetition check is the one in `measure_kqk.py`.
- The official command was `cd /Users/reviewer/gate-2026-11-18/grok/kqk-knight-follow && date -u | tee measurement-full.log && PYTHONPATH=. python3 measure_kqk.py full 2>&1 | tee -a measurement-full.log; echo EXIT:$? | tee -a measurement-full.log; date -u | tee -a measurement-full.log`. The log starts `Wed Nov 18 12:22:28 UTC 2026`, records harness start `2026-11-18T12:22:28.485403+00:00` and finish `2026-11-18T12:27:53.921991+00:00`, and ends `EXIT:0` then `Wed Nov 18 12:27:54 UTC 2026`.
- The 800-start smoke ran at `2026-11-18T12:21:11.122083+00:00` through `2026-11-18T12:21:14.248028+00:00`. Its stdout was not saved as a file. It remains only as tool output in the session trace. The preserved subset reports are `measurement-dev-800.md` and `measurement-dev-800.json`. That subset is not the domain result. Its JSON field `complete` means the limited harness finished the 800 starts it was asked to run.

## Automatically loaded environment text

- The session system prompt, including the Grok 4.7 / xAI identity, tool instructions, and communication rules.
- The user information block (date, OS, shell, workspace path) and the user rules.
- A list of available skill names and short descriptions (build-with-ai, create-skill, create-workflow, design, docx, execute-plan, game-assets, imagine, learn, long-running-background-tasks, pdf, pptx, resume-claude, resume-codex, resume-cursor, review, skill-design-principles, statusline, threejs-frame-conventions) and two workflow names (deep-research, learn-traces). Their bodies were not opened. None of them is about this method, and none was applied.
- The compaction summary of the earlier part of this same session, and, when this addendum was written, the compaction index and segment named above.

No project-specific memory, skill, or environment document about KQK knight follow was loaded.

## Conversation trace

The original conversation and tool trace of this session is available. Turns before compaction are stored as compaction segments under `/Users/reviewer/.grok/sessions/%2FUsers%2Freviewer%2Fgate-2026-11-18%2Fgrok%2Fkqk-knight-follow/28cc3521-a58c-4b23-9b9c-65494b5cdbc2/compaction/`. `segment_001.md` includes the stage-two measurement work through the official run and the reading of `measurement.md` and `measurement-full.log`. It ends before this addendum. This continuation is the live session and is not copied into a segment file by this addendum.

`measurement-full.log` is the original stdout of the official run. It was not rewritten. The 800-start smoke has no saved stdout file.

## What this stage changed

`kqk_knight_follow.py`, `measure_kqk.py`, `reading.md`, `games.md`, `usability.md`, `access.md`, `instructions.md`, `prompt.md`, `measurement-full.log`, `measurement-summary.json`, `measurement-harness.sha256`, and the two development-subset files were not edited in this continuation.

`measurement.md` is the report the hashed harness wrote. One paragraph was added by hand after that run, in the phase-exit section, explaining that 134600 checks returned no sentence because rules 3.4 and 3.5 continued at 3.1. The counts were not recomputed and the harness was not run again.

This file, `access-stage2.md`, is the stage-two access addendum.
