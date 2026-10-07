# Research idea: finish corner setup within two queen moves

Recorded at Daniel's request on 2026-10-08. **Not an adopted method rule.**
The existing C1 still requires a valid cage; the existing L-cage definition
still includes validity. The publication-readiness gate remains pending.

## Proposed task and checked scope

From every legal White-to-move KQK start with Black in a corner, there is either
a queen mate in one or a specific sequence reaching the final cage within two
White queen moves, keeping White's king fixed. In checking branches, Black's
reply to the second queen move completes the final cage.

This is an availability result for the plans below. It does not allow arbitrary
preparatory moves or arbitrary temporary rectangles containing White's king.

## Ordinary one-line cages

Of 10,092 legal corner starts, 9,980 permit an actual queen move to a valid
one-rank/one-file cage under the current definitions. All 30,896 such first
moves were checked against every legal Black reply: 6,416 already make the final
cage, and the other 24,480 allow the next queen move to make it. No king move
between the two queen moves is required.

For Black initially on a1, the standard final queen posts are b4 and d2.
An initial b-file cage forces ...Ka2 and allows Qb4; an initial second-rank
cage forces ...Kb1 and allows Qd2. A queen already on the relevant final post
has already completed the task. Rotate or reflect at the other corners.

## The 80 non-mating exceptions

There are 80 starts with neither mate in one nor an immediate valid one-line
cage. Up to rotation and reflection, these plans cover every one:

| Black | Initial queen | White king | Preparation | Finish |
| --- | --- | --- | --- | --- |
| a1 | c2 | d1 or d2 | Qc4 | Qb4 |
| a1 | h3 | d1 or d2 | Qh4 | Qb4 |
| a1 | h3 | e1–g1 or e2–g2 | Qc3+ | Qb4 after ...Ka2; Qd2 after ...Kb1 |

The Qh4 preparation temporarily contains White's king in its rectangle in 16
orientations. Qb4 narrows the rectangle and excludes that king automatically.
The other 64 starts already keep White's king outside the first rectangle.
No separate king-exit manoeuvre is required in these plans.

Every legal Black reply was checked, with stalemate and queen capture excluded.
The resulting final cages satisfy the original king-outside and two-unattacked-
square conditions, with exactly the mutual corner/adjacent-edge Black moves.

The remaining 32 starts have no immediate valid one-line cage but have a queen
mate in one. Thus the three cases cover all 10,092 corner starts.

## Evidence and work still required

The development check used python-chess legality and the independent cage,
rectangle and target-band interpretations in `review07_check.py`. The ordinary
one-line availability counts also agree with the exhaustive corner-start scan.
The exact result is preserved here for future evaluation; it is not a completed
publication review or an instruction change.

Before adopting this task, develop concise human instructions that specify the
allowed choices, scope the temporary king-inside and checking exceptions, and
measure the complete method's mating lengths. Reconcile phase transitions and
repeat the required independent understanding, play and human-usability reviews.
