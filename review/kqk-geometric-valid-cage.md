# KQK: recognise invalid cages geometrically

Development research, 2026-10-09. Current runtime source identity:
`297686c4823b6456`. This is a proposed restatement, not an adopted instruction.

## Result

Daniel proposed replacing the two-unattacked-square condition with an exception
for Black in a corner and the queen at knight distance. The direction works,
but the exception must refer to a **corner inside the cage**, rather than to
Black's present square. Checking moves can create the same small rectangle
while Black is still next to the corner.

An exact geometric restatement of the current definition is:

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
