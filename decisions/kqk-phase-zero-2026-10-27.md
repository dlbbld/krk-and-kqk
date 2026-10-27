# KQK methods: one identical phase zero

Superseded the same day: phase zero was removed from all three KQK methods
([record](kqk-no-phase-zero-2026-10-27.md)).

Development change, 2026-10-27, on `further-ai-review`, requested by Daniel.
Wording and labels only; play is unchanged.

## Change

In the knight approach, "Phase zero A" becomes "Phase zero" and ZA1 becomes
Z1. KQK half-board and KQK quarter-board take the knight approach's phase
zero word for word:

> **Enter if:** Black's king is in a corner and our king stands on a bordering
> edge with one square between the kings.
>
> **Exit state:** mate.
> - **Z1 Corner opposition mate.** Play any mate in one.

Their former entry, "the kings are in opposition", described the same
positions. Both methods now define "bordering edge", unchanged from the
glossary. Controllers, tests and checkers use the label Z1; the audits are
unchanged (knight approach 171,108 states, mean 15.509867966, longest 33;
half-board 202,372, 19.282780192, 47; quarter-board 293,424, 15.548398705,
37).

## Is phase zero needed?

Measured by switching phase zero off in each controller (experiment only,
not adopted):

| Method | Starts that mate | Longest line | Starts that change | Those starts |
| --- | --- | --- | ---: | --- |
| Knight approach | 144,508 of 144,508 | 33 (same) | 368 | 1 move → at most 6 |
| KQK half-board | 144,508 of 144,508 | 47 (same) | 328 | 1 move → at most 9 |
| KQK quarter-board | 144,508 of 144,508 | 37 (same) | 328 | 1 move → at most 6 |

Without phase zero, every mate is delivered by a rule that already has a
written mate ending (C1, B1, A1, M2, FR4/FF4). Phase zero is therefore not
needed for the methods to mate; it only shortens the corner-opposition
starts to an immediate mate.

These are implementation checks, not independent reviews or human practice.
