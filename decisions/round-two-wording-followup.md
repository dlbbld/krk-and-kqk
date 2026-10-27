# Approved round-two wording follow-up

Daniel approved O1, O2, O4, O5 and O6 on 2026-10-25, including the explicit
correction of "Black" to "Black's king" in both F2 passages. O8 remains
pending. O3, O7 and O9 were not included in this adoption.

Baseline: `7c669d7684aa4c5418f55d8e563bb00dd30c84cc`, with runtime source
identity `041c1462a97adcf7`. This is a wording and label adoption record,
not a new production-build measurement or an independent AI review.

## Changes

| Finding | Adopted change |
| --- | --- |
| O1 | KRK quarter-board phase three now uses R1–R4. The former R3/R3.2 manoeuvre is R2/R2.2; former R4 and R5 become R3 and R4. Controller enum names, displayed labels, remembered-step name, current documentation, focused tests and current checker consumers follow the same mapping. |
| O2 | KQK half-board FR2/FR6 select the edge file farthest from the black king's file. FF2/FF6 select the edge rank farthest from the black king's rank. This states the controller's existing coordinate comparison. |
| O4 | The compulsory rook step in KRK quarter-board R2 explicitly "re-establishes the cage with the same corner". The explanation matches. This records the property already checked in the coverage review; it adds no new controller filter. |
| O5 | Knight approach C2 says "Then after Black's move, if there is a cage, proceed to phase two. Otherwise, continue with C1." The test remains after Black's move. |
| O6 | F2 names Black's king in both the condition and explanation. Its action is "move the queen orthogonally inward to knight distance from Black's king". The explanation shows Qa4–c4 against Kb6, making clear that the queen move can cover several squares. |

The F2 condition still assumes the positions reached by the method, where
its inward destination is unique. No one-square restriction is introduced.
The rook manoeuvre still commits to its second step after Black replies;
it does not restart or check phase entry between the two steps.

Historical review inputs, checkers pinned to earlier research versions and
recorded evidence retain their original labels and hashes. The current
retained document model follows the new reduction labels, with its header
distinguishing the label update from the unchanged move generation.

## Verification

Verification was limited to the approved wording, label mapping, references,
exported instructions and affected existing tests:

- Reversing the declared KRK reduction label and remembered-step renames
  restores the exact pre-edit controller source. All other 18 runtime source
  files are unchanged from the baseline.
- Reversing the document model's label/tag renames restores the same Python
  syntax tree, apart from its updated explanatory module header. Its move
  generation and continuation choices are unchanged.
- All five methods pass the current continuation-text and rank/file symmetry
  checks. The reduction rule list is exactly R1–R4, and the manoeuvre text
  includes the same-corner restoration. The revised conditions and
  continuations remain in the instruction-only review excerpts.
- All 17 existing KRK quarter-board instruction tests pass natively on
  Windows. All three continuation-condition tests pass with the new labels.
- Local document links, the exchange-dependency gate and whitespace checks
  pass.

No new complete game-graph verification or move-count measurement was run.
