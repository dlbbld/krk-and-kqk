# KRK half-board litmus: Gemini first-stage intake

2026-10-18. Daniel supplied three files returned by Google Gemini, reporting
model "Argon" and thinking level "High". This record preserves an incomplete
first-stage submission. It is not a method-failure verdict or a measurement.

## Frozen submission

The original reading, Python source and run-command attachment were copied
byte for byte, with raw and LF-normalised hashes in the
[receipt](evidence/instruction-litmus/2026-10-18-gemini-argon-krk-half/stage-one/receipt.json).
Snapshot commit: `660c682`. Each original raw hash was subsequently verified
against its exact Git blob. A local attributes file prevents newline
conversion of the three original attachments.

The actual initial prompt, instruction input, full conversation and requested
`access.md` were not supplied with these attachments. Their identities and
the reviewer's access scope remain unverified. The reported model settings
come from Daniel; the record does not independently verify them.

## Completeness check

The [Python file](evidence/instruction-litmus/2026-10-18-gemini-argon-krk-half/stage-one/gemini-code-1792276740179.py)
ends at line 339, inside `phase_three_file_candidates`, with `wk, wr,`.
This happens to be valid Python syntax, but the incomplete function raises
`NameError: name 'wk' is not defined` when called. No complete candidate
dispatcher, play driver or command-line entry point follows it. Running the
supplied candidates command against this file exits without output.

The [bounded check results](evidence/instruction-litmus/2026-10-18-gemini-argon-krk-half/completeness.json)
retain those observations and the exact artifact identity. The source was
not edited. The shell attachment was read, not executed. No correctness,
coverage, longest-line or average measurement was attempted, and no project
implementation or intended resolution needs to be sent back to Gemini.

## Next step

Request the complete runnable source and the missing access record from
Gemini before stage two. Preserve the original response, and retain the
completion as another version with its prompt and hashes. Ask for completion
without coaching chess choices or changing the original independent reading.
Then freeze that completed implementation before sending the measurement
request. Keep any later repairs and measurements distinct from the initial
submission.
