# KQK: recognise invalid cages geometrically

Development decision and research, 2026-10-09. Runtime source identity:
`297686c4823b6456`. The four-picture definition below is adopted.

## Adopted definition

> **Valid cage.** A cage is valid unless the queen is at knight distance from
> a board corner and the black king is either:
>
> - in that corner; or
> - on an edge square next to that corner, diagonally adjacent to the queen.

For a8, the four pictures are Ka8/Qb6, Ka8/Qc7, Ka7/Qb6 and Kb8/Qc7.
Use rotations and reflections at the other corners. Queen safety and our
king being outside the cage are already required by the cage definition.
Each picture leaves only the corner square unattacked. Black in the corner
has no legal move; on the neighbouring edge square it is checked and can
only move into the corner.

Daniel explicitly separates mating instructions from cage instructions.
The valid-cage definition has no checkmate qualification. Once phase five
is entered, M1 permits any mate in one without checking whether its result
preserves or creates a cage. Q1 is the explicit startup mating task. Earlier
phases gain no general mate override, and measurements must not add one.

The updated [checker](kqk_corner_only_validity.py) evaluates the adopted wording
in all **80,980 safe cage placements**. Exactly **504** match the four invalid
pictures, equivalent to having one unattacked cage square. It also replays the four
a8 pictures with White king c6, verifying stalemate in the two corner cases
and the unique Ka8 reply in the two checking cases.

The runtime retains its numerical filter for the caging phases. M1 already
uses only the checkmate test, without filtering its destinations through
cage validity. With White Kc2/Qb4 and Black Ka2, it allows Qb2#, Qa4# and
Qa5#; none of those resulting positions has a cage. Their legal replay and
the executable's complete move set have been checked independently.
No implementation or permitted-play change is needed. Source identity is
unchanged, so the [existing all-start verification](review08-h4-response.md)
still applies. The definition, implementation notes, project DNA, examples
and task list have been reconciled.

Evidence: [complete counts and assertions](kqk-corner-only-validity.log).

## Earlier geometric research

Daniel proposed replacing the two-unattacked-square condition with an exception
for Black in a corner and the queen at knight distance. The direction works,
but the exception must refer to a **corner inside the cage**, rather than to
Black's present square. Checking moves can create the same small rectangle
while Black is still next to the corner.

An exact geometric restatement of the former count, including terminal
board pictures, is:

> **Valid cage.** A cage is valid unless the queen is diagonally next to,
> or a knight's move from, a board corner inside the cage.

This excludes two shapes up to rotations and reflections: the queen's offsets
from the enclosed corner are (1,1) or (1,2). In the current convention, including
the queen's wall rank and file, the excluded rectangles are 2×2, 2×3 and 3×2.
Every other cage is valid. The king must still be outside, as required by the
definition of a cage; this restatement does not replace that requirement.

## Why the geometry is sufficient

The queen attacks the two walls and one diagonal into the rectangle. Our king
cannot attack a square strictly inside those walls while standing outside the
rectangle: in at least one coordinate, it is two or more squares away.

If the rectangle has width w and height h, including the queen's walls, the
unattacked count is therefore

`(w−1)(h−1) − min(w−1,h−1)`.

It is below two exactly for (w,h) = (2,2), (2,3) or (3,2). The geometric
test is consequently equivalent to the existing count and preserves all
existing checking moves and all measured play if adopted.

## Why Black's current corner occupancy is insufficient

White **Kc2, Qh3**; Black **Ka2**; White to move.

**1. Qb3+** would satisfy the proposed exception based only on Black's current
square: Black is not in a corner, and the queen is guarded by Kc2. However,
the resulting cage has only **a1** unattacked. Black's only reply is **1...Ka1**,
producing the familiar corner/knight picture. White must move again; this is not
an immediate stalemate after Black's own move, but Black would have no move if
the white pieces remained fixed. The present validity rule rejects Qb3+.

The even smaller cage, queen b2 enclosing a1, has zero unattacked squares.
With a safe, guarded queen it is already checkmate. Excluding that picture is
necessary for exact equivalence with the current definition; whether to allow
such early mates is a separate playing-rule decision.

## Natural checking finish retained

White **Kc3, Qh4**; Black **Ka3**; White to move.

**1. Qb4+ Ka2** leaves the final cage **a1/a2**. Qb4 is guarded by Kc3 and
leaves two unattacked squares. Both the existing definition and the proposed
geometric restatement allow it. No blanket prohibition on checking is needed.

## Exhaustive verification

The [checker](kqk_corner_only_validity.py) independently enumerates 87,808 cage
placements with distinct pieces and non-adjacent kings. It verifies the count
formula, the three rectangle sizes and the equivalent queen/corner picture.
It counts the method's 80,980 safe queen placements separately.

| Invalid safe-queen rectangle | Placements |
| --- | ---: |
| 2×2 | 20 |
| 2×3 | 252 |
| 3×2 | 252 |

The proposed Black-in-corner-only exception incorrectly admits 60 of these:
40 checking positions with only one unattacked square, and 20 checkmates with
none. All disagreements are checks. It agrees in quiet positions.

The checker also replays both concrete examples and verifies their legal replies.
For the geometric count, Black does not shield squares behind its current
position: the count concerns the fixed white pieces and squares Black could
occupy after moving, consistent with the method's existing validator.

Run `python review/kqk_corner_only_validity.py`. Evidence:
[complete counts and assertions](kqk-corner-only-validity.log).
