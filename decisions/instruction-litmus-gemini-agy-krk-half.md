# KRK half-board litmus: local Antigravity first-stage intake

2026-10-18. Reviewed repository commit
`c6468ebb0f0c8feb2120af79bd2a834d9d281471`, runtime source identity
`85c2b8f9c8206ca2` (derived from the committed source, not a new executable).

Daniel supplied `reading.md`, `access.md` and `krk_half.py` from
`C:/temp/agy`. This is a separate submission from the earlier Gemini intake.
The access record reports Gemini 4 Argon (Medium), Google DeepMind,
Antigravity CLI. Model identity and access scope are self-reported; the full
conversation and tool-access transcript were not supplied.

## Preserved inputs and source

The [receipt](evidence/instruction-litmus/2026-10-18-gemini-agy-krk-half/receipt.json)
records original paths, raw and LF-normalised SHA-256 hashes and line endings.
The three submitted files were copied byte for byte, with local Git attributes
preventing newline conversion. The initial prompt and instruction input were
copied from the exact packet paths named in the access record. Their raw hashes
match the coordinator manifest, whose source commit is
`980a4b318cbd5b9d150644f94623d0ef1b6efd78`. This verifies the available packet's
identity, not independently what the reviewer actually accessed.

The submitted selector's raw SHA-256 is
`95da72f8a3c725738c9e581d0db88df9f24eeb5b9cffb1c86dc7d8c99a94d263`.
Its source and initial interpretation remain unchanged. The access record lists
only the initial packet and unrelated Antigravity CLI documentation, plus the
user's CLI-settings question. No coordinator findings or project code were sent
to the independent reviewer during this intake.

## A1: the reported stalemate witness is illegal

In `k7/2K1R3/8/8/8/8/8/8 w - - 0 1`, White has Kc7/Re7 and Black Ka8.
The claimed `1. Rb7` must pass through d7 and c7, where White's king blocks
the rook. It is not a legal move. The hypothetical destination is indeed
stalemate, but that does not make it a reachable method failure.

The submitted implementation itself returns B2 `Rh7` and `Re1` under both
`unattacked` and `legal_capture`. It does not return the claimed B1 `Rb7`.
Thus the prose finding is contradicted by its own legal-move-based selector.
No adopted playing-rule or production-controller change follows from this
witness.

## A2: distinct readings need distinct measurements

The default cage reading is `unattacked`; the alternative `legal_capture`
includes guarded attacked destinations when legally reachable. The current
written definition and the repository's `rook_safe` helper use capture safety,
which permits a guarded rook. These predicates differ generally. This bounded
intake does not establish whether they produce different selected B1 moves on
the complete reachable graph. A default-only run must not be presented as a
verification of both interpretations.

The default B1 choice takes each axis's independent minimum, consistent with
the written free choice between the two. The optional `global_smallest` reading
is a separate variant. The report also records active-axis king movement,
target geometry, rule continuations, startup sequence memory and S3 choices.
Those observations are useful interpretation evidence, not an exhaustive
faithfulness or human-usability verdict.

## Bounded checks and next stage

The [coordinator results](evidence/instruction-litmus/2026-10-18-gemini-agy-krk-half/coordinator-check.json)
record python-chess 1.11.2 legality checks and the two submitted CLI commands.
The candidate command returns B1 `Ra4`. The supplied sample game ends in mate
after 11 White moves, choosing one White candidate and one Black reply per
turn. This does not measure all choices, repetitions or the fifty-move limit.
No all-start maximum or mean is available.

Reproduce the bounded check with:

```text
python -B tools/checks/krk_half_litmus_intake.py --source decisions/evidence/instruction-litmus/2026-10-18-gemini-agy-krk-half/stage-one/krk_half.py --output target/gemini-agy-krk-half-intake.json
```

Next, give the independent reviewer only the retained
[measurement request](evidence/instruction-litmus/2026-10-18-gemini-agy-krk-half/02-measure.md).
Keep the selector frozen, preserve interpretations as separate runs and freeze
measurement outputs before sharing this coordinator assessment or author code.
The existing request already requires all permitted choices and replies,
remembered state, actual-history repetition and fifty-move checks. Any revised
selector or interpretation must be a separate version. This first-stage intake
does not satisfy the publication gate or establish human usability.
