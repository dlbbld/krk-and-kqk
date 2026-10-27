# Round two: are the reviewers' wording findings covered?

Reviewed commit: `1b3b278` (method text as at `55bb4d3`).
Runtime source identity: `041c1462a97adcf7`; all five graphs re-exported from
this build for the checks below.
Claude Code, 2026-10-25, at Daniel's request. This is not an independent AI
review and does not satisfy the publication gate.

Sources: the ten stage-one reports of round two (Gemini and Grok, five methods;
"Terms", "Inferences", "Findings" and "Main wording points" in `reading.md`,
and the wording proposals in `usability.md`), frozen at `5601f5c`, and the five
intakes in this folder. Each finding was checked against the current method
text.

## Summary

- **Most findings are resolved.** The largest ones were "without passing the
  final rook target", "farthest" in KRK half-board, the missing KQK half-board
  FR3, the corner-diagonal check, the B1 exclusion, ZB3 written only for a8,
  F1's nearest-edge ties, K3, the mid-game phase-zero re-entry, and the
  timing of a phase's result. Each is fixed in the text.
- **Rules with a true condition and no move (WC1).** Codex's fix of KRK
  quarter C3 and KQK half FR1/FF1 is in place. An independent check from the
  documents finds no other rule whose stated condition holds while play goes
  on to a later rule, in any method.
- **Nine wording points remain open (O1–O9).** None changes a move; two were
  measured here to confirm that. Each needs Daniel's agreement as a wording
  change. Several belong to the cage naming proposal.
- Findings that need an imposed memory, and never occur from a legal start,
  are listed under "Not reached" and need no change.

## WC1 — True conditions always supply a move

Daniel's requirement is that a rule whose condition holds must supply a move.
Codex's [condition/move check](../../decisions/rule-condition-moves.md) found
three rules where the condition did not include the move's availability. They
now read "If the rook can move to a guarded square" (KRK quarter C3) and "If
the queen can tighten the rank cage by moving to an unattacked square…" (KQK
half FR1/FF1).

The remaining risk is a rule whose "If" states a fact without saying that the
move exists (for example M1 "If our king is not on the support mating square,
move it…", knight C2 and K2, KQK half FR4), or a rule with no condition that
is not the last in its list. Such a rule can be passed over silently through
"use the first one that supplies a candidate".
[`skipped_condition_check.py`](skipped_condition_check.py) writes each of those
facts from the method text. At every White decision in the five graphs it
evaluates the fact of every earlier rule in the scan. Rules whose condition
already states the move ("if the rook can move …") are excluded, since an
empty move set makes them false.

| Method | Decisions | Facts tested where play went on | True while passed over |
| --- | ---: | --- | ---: |
| KRK half | 254,224 | B3, FR2–FR5, FF2–FF5 (183,488 evaluations) | 0 |
| KRK quarter | 174,092 | C1, B1, R4, FR4, FF4 | 0 |
| KQK half | 218,284 | B3, FR2–FR5, FF2–FF5, ZB5 | 0 |
| KQK quarter | 168,912 | ZB1, ZB4, B3, R3, M1 | 0 |
| Knight approach | 193,380 | C2, K2, F1, F2, M1 | 0 |

Positive control: wherever one of these rules is itself chosen, its fact
evaluates true in every decision (for example FR5 in 25,092 KRK half
decisions, K2 in 10,464, R3 in 21,088). No undefined king target or
support-square lookup occurs. No rule without a condition stands before
another rule that is ever used. So in every position reached by the method,
a rule whose written condition holds supplies the move.

One option remains (O9): saying so in the shared reading paragraph.

## Resolved findings

| Method | Finding (reviewer) | Now |
| --- | --- | --- |
| all | When a phase's result must hold (Grok, KQK) | Exit state, defined after Black's reply or at mate (`111d58c`) |
| all | Re-entering phase zero mid-game (Gemini KRK quarter); no phase after the last (Grok KRK half #4; Gemini) | Shared sentence "Phases go forward only. Once you leave or skip a phase, never return to it." The shared paragraph is identical in all five methods. Phase one's exit state guarantees phase two's entry |
| KRK half | "Farthest" metric (both, main point) | "edge file farthest from the black king's file" in FR2, FR3, FR6 and the FF rules |
| KRK half | K1: controller restarts at FR1 after a non-edge check | Daniel adopted FR4/FF4 "continue with FR1/FF1" on 2026-10-25 |
| KRK quarter | "Without passing the final rook target" (both, main point) | FR1 Reach / FR2 Approach split |
| KRK quarter | C3 without an availability condition (Grok, then Codex) | "If the rook can move to a guarded square" |
| KQK half | FR3/FF3 missing in the numbering (Gemini) | Renumbered FR1–FR6 |
| KQK half | Special check: "board edge next to a corner", length of the diagonal (both, main point) | FR3 Diagonal check: opposition on an edge file, Black one square from a corner, queen two squares diagonally inward |
| KQK half | Width of the B1 exclusion (Grok, main point) | "First exclude queen destinations a knight's move from a corner if Black's king is in that corner or at king distance one from it" |
| KQK half | FR1/FF1 without an availability condition (Codex) | "If the queen can tighten … by moving to an unattacked square …" |
| KQK quarter | ZB3 written only for a8 (Grok, main point) | General rule; the a8 examples moved to the explanation |
| Knight | F1 ties and distance 0 (both, main point) | "Note: In positions reached here, the nearest edge is unique, and this move creates the final cage", with the explanation |
| Knight | K3 unconditional, ambiguous move (both) | "There is a one-line cage: move the queen to its cage lock square" |
| Knight | Phase two's knight distance lost after Black's reply | Exit state reworded (`111d58c`) |
| all | Rank/file cage and final cage with several meanings; opposition undefined in KRK quarter and knight approach | [Cage naming proposal](cage-naming-proposal.md), pending Codex and Daniel |

## Open wording points

None of these changes a move. Each would be an ordinary wording change once
Daniel agrees.

- **O1 — KRK quarter-board numbering gap.** Phase three lists R1, R3, R4, R5,
  with no R2 (Gemini: "Rule R2 is completely missing"). KQK half-board's gap
  was closed by renumbering; KRK quarter-board's was not. Renumber to R1–R4,
  or say why R2 is absent. Renumbering changes labels only; check with the
  graph relabel check.
- **O2 — KQK half-board "farthest from Black".** FR2 "the end farthest from
  Black" and FR6 "the edge file farthest from Black" (FF likewise) are the
  wording that KRK half-board replaced after both reviewers asked which
  distance is meant. Grok's KQK half report raises the same metric question.
  On the current graph the two ends never tie by king distance (0 of 7,104
  FR2 and 4,072 FR6 decisions, and the same for FF), so the KRK half-board
  wording "edge file farthest from Black's file" is a pure clarification.
- **O3 — KRK half-board king target square.** The definition says "used in the
  king-approach and waiting rules", but FR6/FF6 do not use it (Gemini and
  Grok). Write "used in the king-approach rules", or say in FR6's explanation
  that FR6 applies when our king already stands on it. Of the 1,008 decisions
  where FR6 follows a failing FR5, none has an undefined target.
- **O4 — KRK quarter-board R3 step 2, "re-establishes the cage".** Both
  reviewers asked whether the cage must keep the same corner (Gemini, main
  point). Measured: in all 28,368 R3 step 2 moves the new cage has the same
  corner as before step 1. Writing "re-establishes the cage with the same
  corner" matches R1 and changes no move.
- **O5 — Knight approach C2's continuation.** "Then after any Black move,
  proceed to phase two if there is a cage; otherwise continue with C1." Grok
  (main point) was unsure when the cage is tested, because K2 and F3 test
  "after White's move". KQK B2 writes the same test unambiguously: "Then after
  Black's move, if there is a cage, proceed to phase two. Otherwise, continue
  with B1." Use that order in C2.
- **O6 — Knight approach F2, "orthogonally inward to knight distance".** Grok
  (main point) found that the move can be more than one square (Qa4–c4
  against Kb6). The explanation says the destination is unique, but the rule
  does not say the move may cover several squares. Suggested: "move the queen
  along its rank or file away from that edge to the square at knight
  distance".
- **O7 — 2×2 cage.** All four quarter-board reports note that a 2×2 cage is
  both a rank cage and a file cage, so its targets or lock row are ambiguous.
  In the KQK methods it never occurs with White to move: the queen would be
  giving check. In KRK quarter-board, phase zero handles it at startup and
  shrinking never creates it (`docs/implementation.md`). No method text says
  this. One explanation sentence per method would settle it. With the naming
  proposal it is the cage that is both one-rank and one-file.
- **O8 — Undefined everyday words.** "Available square" (KQK half ZB5, KQK
  quarter ZB4/L3/M1, knight M1), "free corner" (knight C3), "bordering edge"
  (KRK half phase zero, KRK quarter C1/B1), "inward" (KRK half FR6). KQK
  quarter also has two phrasings of one test: "a guarded square or a square
  not attacked by Black" (B1 and others) and "unattacked or guarded by our
  king" (L1, L2). The plans of play say "half-board cage" and "quarter-board
  cage", which no method defines (Gemini KRK half). These belong to the
  glossary work in the naming proposal (CN7). That proposal now lists them.
- **O9 — Optional shared sentence.** Following WC1, the shared reading
  paragraph could state the guarantee next to the (*) note: "In positions
  reached by following the method, a rule whose condition holds supplies a
  move." Like the (*) note, it describes reached positions and adds no
  check. It is not a convention for skipping a true rule. It is an addition
  to the shared text, so Daniel decides.

## Not reached: findings that need an imposed memory

These hold only with a continuation memory that no legal start produces. Both
reviewers' document-derived selectors matched the author controller on every
reached state (Grok in all five methods), and the (*) note limits its claim to
reached positions. No change is needed:

- KRK half: the FR4/FF4 mate sentence is false at Ke6/Rf6 against Ke8; FR3
  names an end blocked by our king; Z1.2/Z2.2 have two moves with the rook on
  Black's line; the target is undefined when our king stands on the rook's
  line (Grok).
- KRK quarter: FR4 has no move (Grok); FR5 offers three moves, one of them
  stalemate, with the king already on the target (Gemini).
- Knight approach: F1 on a tie or on the edge; F2 from a corner; C1/F1 moves
  that mate under a continuation that waits for Black (Gemini and Grok).
- KQK half: ZB4 two steps, ZB6 not mate, ZB5 without a table row (Grok); the
  FR4 mate claim at an illegal position (Gemini).
- KQK quarter: the R4 shuffle in a 3×3 cage (Gemini).

## Usability proposals

The usability reports propose simpler formulations and, in places, different
methods (for example dropping phase zero, or "trap Black in a quadrant").
These are predictions and method changes, not wording defects. Grok's
recurring point is that continuation memory will be the main human burden.
It is already the open continuation-form task in `TASKS.md` and is not
repeated here.

## Reproduce

```text
krk_daniel --half graph > krk-half.tsv        (and --quarter; kqk_daniel --half, --quarter, --knight-approach)
python review-process/review/skipped_condition_check.py krk-half krk-half.tsv
```

The checker exits non-zero if a passed-over rule's fact is true, or if a
chosen rule's own fact is false. The O2 and O4 measurements were run
separately on the same graphs; their counts are stated above.
