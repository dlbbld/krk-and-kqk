# Measure Gemini revision-02: KQK quarter-board

Read this note with the unchanged common `02-measure.md`. This note identifies
which frozen implementation to measure; it does not change the playing rules.

## Exact version and workspace

Use `C:/temp/agy-kqk-quarter/revision-02` for the measurement harness, logs,
summary, `measurement.md` and a new dated stage-two access addendum. Measure:

- `kqk.py`: SHA-256 `0483a3392ff78b035981da00fe24013ff6faf3e7c3a52daf2b617c28cf331ed3`
- `reading.md`: SHA-256 `de4d87d922e8ab31d10a72800bc03381f7540d0843efdc5c0b49e2e47f3d1601`
- revision access addendum `access.md`: SHA-256 `3240582858f773a66bb80efc65569099e975ea5c4400be843313122ee2b29e48`

These are the separately frozen artifacts after the L1 follow-up. In the
common prompt, "saved first-stage interpretation and implementation" means
this identified revision for this run. Keep the initial artifacts in the
parent directory and all three revision files unchanged. Do not substitute
the parent selector or an earlier scratch prototype. No previous prototype
census or random-game result is evidence about this revised source.

Use the original instruction input at
`C:/temp/agy-kqk-quarter-board/instructions.md`, SHA-256
`9eb42a8f5ca5fc38dbdb97c0acaa96969e827378086632f8d83cc7405797c52a`.
The original initial prompt is beside it. Keep those inputs unchanged.

## Measurement and records

Apply every requirement in `02-measure.md`: enumerate all legal starts,
explore all permitted White choices and legal Black replies, retain method
memory, test both-turn board-history repetition and fifty-move claims, and
report failures rather than supplying extra moves. Do not use the demo's
single chosen move or its game loop as the exhaustive evaluator.

`select_candidates` can mutate its input state dictionary. Preserve a
canonical key before calling it and isolate mutable state between siblings
and roots. Include every state field that can affect subsequent selection.
Use independent ordinary chess mechanics for legality and terminal outcomes;
no author controller, engine, tablebase or other reviewer's results.

Test the actual measurement evaluator with small controls, including a failing
choice beside mate, empty candidates, cycles, second versus third board visits
on both turns under different memory, and separate sibling histories. A board
key for repetition includes side to move, rather than method memory. Controls
must exercise the procedure used on the real graph, not just a separate demo.

Record the harness hash before running, command, start/end time, exit code,
original stdout/progress logs, exact per-start-length histogram, and a longest
line replayed against this unchanged selector with rule labels. Keep earlier
harness versions and failed logs separately. State whether the full graph and
per-start lengths were saved. Provide progress during the exhaustive run.

The access addendum must record this cover note, the common measurement prompt,
the earlier L1 follow-up and revision history, model/provider/version if known,
tools/libraries, files read and automatically loaded context. This remains a
revision after a specific post-initial question, not a fresh blind reading.
Keep both prior access records frozen; do not overwrite either one.

If the frozen selector needs another correction, stop and report the concrete
case separately. Do not silently change it during the measurement. Do not
access the author archive or another reviewer's findings yet.
