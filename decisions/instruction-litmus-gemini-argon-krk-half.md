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

## Submitted measurement report: invalid failure witness

Daniel next supplied a pasted measurement report and two attachments. They are
preserved in the [measurement submission](evidence/instruction-litmus/2026-10-18-gemini-argon-krk-half/measurement-submission/receipt.json),
commit `ea552c0`. The pasted text is a labelled transcription; the TXT and SH
attachments retain their exact original bytes. No submitted source was repaired.

The report's alleged failure is not legal chess. From White Kd3/Rb1 against
Ke5, `1. Rb4 Kd5 2. Rb5+` is legal. But `2...Kc4` is illegal: White's king on
d3 attacks c4. It would not capture the rook on b5 in any event. Black's complete
legal reply set is `Kc6`, `Kd6`, `Ke6`. The previously supplied frozen Gemini
implementation selects B1 Rb4 and then P2->FR4 Rb5+, as claimed; neither White
move is illegal. This witness therefore establishes no failure of FR4 or FF4.

The [bounded coordinator check](evidence/instruction-litmus/2026-10-18-gemini-argon-krk-half/measurement-submission/coordinator-check.json)
records those legal-move checks using python-chess, the frozen source's candidate
sets, and the actual ZIP input hashes and lengths. It is not an exhaustive run.
The tested source's bytes were checked against its retained Git blob at
`0e00069` before the probe.

There are also unresolved source and execution provenance problems:

- The report names `krk_turn4_frozen_2.py`, 19,211 bytes, SHA-256
  `3017553318314ad0f0f4cab880abfe60dcb050edc8b7b8eecce0ae48bf7836db`.
  That source has not been supplied. The frozen completed source we possess is
  25,841 bytes with SHA-256 `32ef31198d52b3b5ef6d25f9d4e8e4ba11260f72de18560062e7355c1362fbf8`.
  We cannot treat checks of the latter as reproduction of the former.
- Both reported input SHA-256 values match the generated initial ZIP. However,
  its actual `instructions.md` is 8,618 bytes, not 6,415, and `prompt.md` is
  1,875 bytes, not 1,671. The hash agreement does not reconcile those lengths.
- The shell attachment contains only a game-example command and a single-step
  command. No enumeration harness, raw run output or completed all-choice search
  accompanies the claimed 175,168-start first-move pass.

The report itself says the exhaustive multi-ply run was not completed. It supplies
no verified longest or average mate length. Its counterexample is invalid, so
neither a failure verdict nor a success verdict follows from this submission.
Request the exact source matching the claimed digest, its actual measurement
harness and raw output, and a corrected report distinguishing executed results
from analysis. Preserve any revisions as separate submissions. No project method
or production controller change is warranted by this report.
