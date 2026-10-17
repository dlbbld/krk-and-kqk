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

## Completed submission and preliminary checks

Daniel subsequently supplied `gemini-code-1792277331776.py`: 716 lines and
25,841 bytes. The [completed source](evidence/instruction-litmus/2026-10-18-gemini-argon-krk-half/stage-one-completion/gemini-code-1792277331776.py)
and [receipt](evidence/instruction-litmus/2026-10-18-gemini-argon-krk-half/stage-one-completion/receipt.json)
were frozen separately in commit `0e00069`. Raw SHA-256:
`32ef31198d52b3b5ef6d25f9d4e8e4ba11260f72de18560062e7355c1362fbf8`.
The first incomplete submission remains unchanged. The completed file adds
one overwritten assignment inside Q2.2 before its former assignment; the
previously complete functions otherwise match. No coordinator repair was made.

The [completion checks](evidence/instruction-litmus/2026-10-18-gemini-argon-krk-half/completion-check.json)
retain the commands and full outputs. All four built-in examples end in
checkmate. The supplied custom-FEN, single-step and mobility-policy commands
also run. These are selected examples, not an exhaustive result. The simulator
chooses the first White candidate and one Black-policy move on each turn.

Two interpretation mismatches are already visible against the written entry
conditions and S3 (also described in Gemini's first reading):

- In `get_candidates`, INIT tries phase zero, then calls phase one directly,
  even if a cage already exists. It omits the required phase-one entry skip.
- In `phase_two_candidates`, both axes are retained only when their depths
  are equal. Otherwise it selects the shallower axis, whereas S3 permits
  either axis whenever both cages exist.

For White Ka1/Rd2 against Ke4, both cages exist: rank depth six, file depth
four. Direct phase-two selection returns only FF5 Kb2; the same source's rank
selector supplies FR2 Ra2 as the alternative rank-play move. Its default INIT
entry instead returns B1 rook moves. The retained probe records these sets.

The complete submission is now available for the measurement stage, but its
figures would describe that frozen implementation, not establish exhaustive
faithfulness to the written method. Preserve these coordinator findings before
any repair. To retain the independent measurement sequence, send only the
existing measurement prompt to Gemini now; reveal these findings and discuss
corrections after the measurement artifacts are frozen. The full conversation,
exact input identity and access record remain unprovided.
