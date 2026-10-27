# Knight approach: phase zero B removed, C1 ends on mate

Development change, 2026-10-27, on `further-ai-review`. Daniel asked whether
the knight approach still needs phase zero B now that the queen quarter cage
excludes the queen a knight's move from the block's corner; after the check
he agreed to remove it and to give C1 a mate ending.

## Change

Phase zero B (ZB1 "Guarded corner mate") is removed. Phase zero A (ZA1)
remains. These starts now enter phase one: with the queen a knight's move
from Black's corner there is no queen quarter cage. C1 then permits the mate,
for example Qb7# with Kb6 and Qc7 against Ka8, among other cage-building
moves.

C1 previously had no ending for mate. It now reads "... play it - Then if
this move produces mate, we are finished. Otherwise, after any Black move,
proceed to phase two." The explanations no longer mention phase zero B.

## Controller and checks

`kqk::knight_approach` loses `Rule::ZB1` (13 rules), `Phase::QuickKnightMate`
and its helper. The guarded-corner test now checks that all 16 starts build
a cage with C1 and that the mate is among C1's moves. The document model,
continuation, exit-state and terminal-choice checkers drop ZB1 and accept
C1 as a mating rule. The document model still matches the controller with no
gaps or mismatches.

## Effect

| Measurement | Before | After |
| --- | ---: | ---: |
| Mating / legal starts | 144,508 / 144,508 | 144,508 / 144,508 |
| Position-and-memory states | 171,108 | 171,108 |
| Longest line, White moves | 33 | 33 |
| Mean longest line per start | 15.509591165 | 15.509867966 |
| Longest run of phase-one moves | 3 | 3 |

16 starts change: 8 from 1 to 3 White moves and 8 from 1 to 4, because C1
also permits non-mating cage moves.

These are implementation checks, not independent reviews or human practice.
