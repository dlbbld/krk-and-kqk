# KQK phase three: a corner trigger for the final queen move

Development research, 2026-10-09. Runtime source identity:
`c8f7fee9c367a45f`. The current instructions remain unchanged.

## Verified statement

**In phase three, if Black steps into a corner before the final cage is ready,
White can always build the final cage with one queen move. That move is unique
and moves the queen one square along a rank or file.**

The 416 distinct active phase-three positions with Black in a corner are exactly
the 416 H1 positions whose final-cage move does not reach knight distance.
There are no active phase-three corner positions where the queen cannot finish
the final cage immediately.

This is a statement about phase three, where the method has reached queen
knight distance while retaining a valid cage. It is not a statement about every
legal KQK position with Black in a corner or about phase one or two.

## Why the geometry works

Consider the corner a1 and reflect the picture for the other corners.
Immediately before entering a1, Black must be on a2, b1 or b2.

With a valid, non-final cage and the queen at knight distance, a legal corner
arrival is possible only from b2, with the queen on c4 or d3. The other
knight-distance placements either attack a1, making Black's move illegal, or
already form the final cage and therefore belong to a later phase.

- Queen c4: **Qb4** establishes the final cage a1/a2.
- Queen d3: **Qd2** establishes the final cage a1/b1.

Both moves shorten one wall by one square. The new rectangle is contained in
the previous rectangle, so our king remains outside. Because our king was
outside that previous rectangle, it cannot attack either of the two final
Black squares. Both final cages are valid.

## Consequence for simpler instructions

The candidate wording **"If Black is in a corner, build the final cage"** has a
verified one-move guarantee within phase three. It covers every case where
ordinary Follow cannot supply the final-cage queen move.

It would not retain all of current H1's priority. In 776 non-corner positions,
Follow allows both the final-cage move and a different valid move. Current H1
requires finishing immediately there; a corner-only trigger would leave the
Follow choice open. Any decision to adopt that changed policy needs a separate
assessment of its continuations and move counts.

## Exhaustive verification

The complete graph was checked for every active phase-three corner position,
including positions labelled H2, H3 or H4 rather than assuming H1 covers them.
All 416 distinct corner positions use H1.

A second enumeration starts independently from every legal Black-to-move
position with a valid, non-final cage and queen knight distance, then considers
all legal Black moves into corners. It produces 416 legal arrivals and exactly
the same 416 resulting positions. In every case:

- Black arrives diagonally from the square adjacent to the corner;
- the queen is two files and three ranks, or three files and two ranks, from it;
- exactly one legal queen move builds a final cage;
- that move is orthogonal, one square long, and is not to knight distance.

Run `python review/kqk_h1_follow_overlap.py <current-graph.tsv>` to reproduce.
The checker verifies the executable and graph identity against the checkout and
uses the independent instruction functions and python-chess for legality,
cage validity, the final cage and the queen geometry.

Evidence: [checker](kqk_h1_follow_overlap.py),
[counts and assertions](kqk-h1-follow-overlap-count.log),
[full H1/Follow comparison](kqk-h1-follow-overlap.md).
