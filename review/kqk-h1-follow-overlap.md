# KQK: is building the final cage already covered by Follow?

Development research, 2026-10-08. Runtime source identity:
`c8f7fee9c367a45f`. The current playing instructions are unchanged.

In the three fastest forced examples, the H1 move Qg4 also reaches knight
distance and would be permitted by H3. This observation does not extend to
every reachable phase-three position: **H1 is not redundant**.

## Exhaustive comparison

The complete current graph contains 2,472 H1 position-and-memory states,
representing **2,048 distinct board positions**. Count each piece placement
once, while retaining different rotations and reflections as different positions.

| What ordinary Follow would allow if H1 were omitted | Positions |
| --- | ---: |
| Exactly the same unique final-cage move | 856 |
| Two moves: one builds the final cage, the other does not | 776 |
| No move: the final-cage move is not at knight distance | 416 |
| Total | 2,048 |

All 416 positions in the last category have Black in a corner. The earlier
rank/file restriction is not the obstacle: every current H1 move respects those
lines. None of these 2,048 H1 positions also meets H2's inversion conditions.

Thus removing H1 would change the permitted play in 1,192 of these positions.
In 416, it removes the available final-cage move from the queen instructions;
in 776, it permits another queen move instead of giving completion priority.
This is a check of redundancy in the current method, not a measurement of the
eventual mating performance of a modified method without H1.

## Counterexample starting at queen knight distance

White **Ke5, Qd3**; Black **Kb2**; White to move.

`8/8/8/4K3/8/3Q4/1k6/8 w - - 0 1`

There is a valid, non-final cage, and the queen is at knight distance from
Black. All phase-three entry conditions hold.

Play **1. Qc4 Ka1**. Qc4 is permitted by H3, keeps the cage valid and reaches
another knight-distance square. Black's reply is legal.

Now **2. Qb4** builds the final cage, confining Black to **a1/a2**. The queen
on b4 is one file and three ranks from a1, so this move does **not** establish
knight distance. It is supplied by H1, not H3.

The queen could geometrically reach the two inward knight-distance posts,
**b3** and **c2**. However, **Qb3 and Qc2 both stalemate Black**, leaving only
his current square unattacked. Neither keeps a valid cage, so H3 has no move.

## Even a Follow move can need priority

White **Ka1, Qc4**; Black **Ka7**; White to move, already in phase three.

H1 requires **Qb5**, which establishes the final cage a7/a8. Ordinary H3 would
also allow **Qc6**: it reaches knight distance and keeps a valid cage, but
does not establish the final cage. H1 selects completion instead of allowing
this further continuation.

## Verification

Run `python review/kqk_h1_follow_overlap.py <current-graph.tsv>`.
The script checks the graph and executable identity against the checkout,
independently reproduces every H1 choice and enumerates all legal H3 candidates
with cage validity and the rank/file restriction. It also verifies the
counterexample's phase-three entry, legal sequence, final cage and both stalemates.

Evidence: [comparison script](kqk_h1_follow_overlap.py),
[complete counts](kqk-h1-follow-overlap-count.log),
[earlier phase-three choice counts](kqk-phase-three-choices.md).
