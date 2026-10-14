# Quarter-board: king-distance reduction cannot replace the target rules alone

Research requested by Daniel on 2026-10-13, at commit **`3a06eab`**, source
**`2fc49d89230d477f`**. The proposed replacement for R3–R5 is: when R1 cannot
shrink, reduce our king's distance to Black while keeping the rook guarded.
King distance has its current Chebyshev meaning. The video's URL and complete
instructions were not supplied; this checks Daniel's stated rule, not the video.

## Result

The [checker](../tools/checks/krk_quarter_king_distance_check.py) enumerates all 10,240 legal
White-to-move positions with a guarded cage that is not one line, using the
independent coordinate model. Current R1 supplies a non-crossing shrink in
6,720 positions. The remaining **3,520** require a king move:

| Guarded king moves reducing distance to Black | Positions |
| --- | ---: |
| None | **800** |
| One | 2,120 |
| Two | 600 |

The missing moves occur in all **480 current R4 positions**, and in **320
current R5 positions**. They are not confined to positions already at distance
two: 580 gaps have king distance two, 100 distance three, 64 distance four,
36 distance five, 16 distance six and 4 distance seven.

Thus strict king-distance reduction alone is not a complete replacement for
the current king rules. A whole-method mating bound is unnecessary to refute
this formulation: it fails to supply a move in legal phase-three positions.
The enumeration does not establish that every reducing move in the other
positions is a safe complete-method replacement.

## Concrete counterexample

White **Ke5/Rd4**, Black **Ke3**, White to move:

```text
8/8/8/4K3/3R4/4k3/8/8 w - - 0 1
```

No non-crossing rook move shrinks the cage. The only legal king move keeping
the rook guarded is **Kd5**, the existing R4 move. The king distance is two
before the move and two afterwards. The proposed instruction forbids this
necessary sideways step and supplies no alternative. Both legality and the
complete guarded king-move set were separately checked with python-chess.

In general, opposing kings cannot legally be closer than king distance two.
At that distance, a legal strict reduction is impossible, even when a move
aside is needed to continue the method. The additional larger-distance gaps
show that guarding the rook can also prevent a strict reduction farther away.

## Evidence and scope

The [results](evidence/krk-quarter-king-distance-results.json) preserve the counts,
counterexample, source identity and checker/model hashes. The independent
model uses the adopted non-crossing minimum R1, guarded cage definition and
current five-rule reduction structure. Reproduce with:

```text
python ../tools/checks/krk_quarter_king_distance_check.py
```

No playing instructions or production source were changed. Allowing unchanged
distance, adding a different distance measure or prescribing a detour would
be different proposals requiring their own checks. Human usability and the
publication-readiness gate are not assessed by this local enumeration.
