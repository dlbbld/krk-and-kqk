# Adjacent-wall C1 followed by K1 alone

Development investigation, 2026-10-10. Baseline runtime source
`296768064c0f1e99`, commit `02c36ac`.

Daniel dislikes the explicit two-and-three queen placement condition required
by the phase-deletion proposal's F1. He asks whether retaining phase two with
only K1 makes preparation a guaranteed one-move task.

## Exact variant

Keep the adjacent-wall C1 and its phase-one entry condition from the
[previous experiment](kqk-adjacent-cage.md). After C1, proceed to phase two.
Enter phase two if no final cage exists and the queen is not already at
knight distance. Its sole rule is K1: move the queen to knight distance
without crossing Black's rank or file, retaining a valid cage; then proceed
to phase three after Black's reply. There is no K2 or other fallback.

Keep the original F1 without the new placement condition, and keep every
permitted F2–F4, band and mating move. C2/C3 continue directly with C1.
Startup valid adjacent cages likewise enter phase two unless already at
knight distance or final. Every permitted choice and Black reply is retained.

## Result

**K1 always supplies a move when preparation is needed and Black is outside
a corner in the complete reachable graph. It does not supply a move when
Black is in a corner and the cage is not final.** No non-corner failure due
to White's king or queen geometry occurs in this variant.

The experiment contains **191,012 states, 453,328 White choices and
1,263,672 reply edges**. There are **3,472 positions** where K1 is required
and unavailable, all with Black in a corner. This breaks the mating guarantee
for **21,792 of 144,508 starts**; **122,716** starts still guarantee mate.
The resolved phase-two positions cost at most one White move. This is not
a universal completion bound because the unavailable positions remain failed.
No original F1 assertion fails after a successful preparation or entry skip.

After C1 moves that do not already create a final cage, the reply-edge counts
are:

| Situation after Black's reply | Edges |
| --- | ---: |
| K1 available | 807,344 |
| Already at knight distance; skip preparation | 173,760 |
| K1 unavailable; Black is in a corner | 51,088 |
| Final cage recognised after the reply | 168 |

These are graph-edge counts, not percentages of games or independent starts.

## Concrete reachable failure

White Ka1/Qf1, Black Kh7:

`8/7k/8/8/8/8/8/K4Q2 w - - 0 1`

**1. Qg1 Kh8** is legal. Qg1 establishes a valid cage with its file adjacent
to Black's file, satisfying the proposed C1. After Kh8, White's queen is not
at knight distance, and the cage is not final, so phase two requires K1.

The inward knight-distance squares relative to h8 are f7 and g6. Either
queen placement would make an interior cage of size two, which is invalid.
There is no valid K1 move. In particular, Qg6 is reachable along the queen's
file but is excluded by validity; Qf7 is also not reachable in one queen move
from g1. The original K2 fallback would instead play Qg5, establishing the
final cage, but K2 is absent from this variant.

This corner obstruction is intrinsic: a queen at inward knight distance from
a corner bounds an interior rectangle of one by two squares. Hence K1 alone
cannot prepare a non-final corner position under the retained validity rule.

## Consequence for the proposed implementation

Keeping K1 alone restores the original F1's guarantee along the paths that
complete preparation, but does not cover all adjacent-wall C1 choices and
Black replies. A corner treatment is still required before or within the
final-cage task. The previous implementation draft is held while this design
question is resolved; adopted source and playing instructions remain at the
baseline. The draft source diff is retained under ignored
`target/kqk-adjacent-cage/implementation-draft.patch`.

## Reproduction

Run [the checker](../tools/checks/kqk_adjacent_k1_check.py) with python-chess and the baseline
executable, after producing `target/kqk-adjacent-cage/baseline.tsv` using the
previous adjacent-cage checker. The model builds the whole reachable variant
graph afresh from the baseline's 144,508 legal starting boards, derives queen
choices using chess legality and the independent cage predicates, generates
every Black reply, and solves with the all-successor mating criterion.

The [results](evidence/kqk-adjacent-k1-results.json) record failed positions, legal
prefixes, exact counts and the checker identity. Longest values among only
successful starts are not a universal bound for the variant.
