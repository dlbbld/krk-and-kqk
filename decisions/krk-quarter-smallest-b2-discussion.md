# KRK quarter-board: smallest B2 does not imply one-square R1

2026-10-18. Discussion only; no adopted instruction or controller change.
Reviewed commit: `71f3332b12044b92e0040d8635b0cb19d3e86c51`.
Runtime source identity: `ba105d44de275add`.

Daniel proposed requiring B2 to build the smallest guarded cage, with the
aim of making every subsequent R1 shrink a one-square rook move. The aim
is to reduce difficulty during human play, rather than simply shorten games.

## Counterexample within the B2 route

Start with White Kb1/Ra1 against Black Kc3:

```text
8/8/8/8/8/2k5/8/RK6 w - - 0 1
1. Ra2 {B2} Kd3 2. Rc2 {R1}
```

There is no initial cage and the pieces are connected. B2 has exactly one
eligible guarded cage-building move, Ra2, so its cage of 56 squares is already
the smallest available. After Kd3, Rb2 would create a cage of 49 squares;
Rc2 creates one of 42 squares. Both destinations are guarded by Kb1 and
neither crosses Black's rank or file. Current R1 therefore selects Rc2,
a two-square rook move. Requiring the smallest B2 changes nothing in this
example. The legal moves, complete B2 guarded-cage set and both shrinking
areas were checked with python-chess 1.11.2 and the geometric definition.

The corresponding B2 and R1 edges were also found in the retained adopted
graph from the geometric-cage check (runtime `ba105d44de275add`, payload
SHA-256 `226dde75ff752c393d6920458dc747a82a3992bf1fe2cddcfd47e5be03eb983f`).
That graph is reproducible from the committed source as described in
`krk-quarter-geometric-cage-proposal.md`. This discussion makes no new
exhaustive measurement claim.

## Other phase-three entries and assessment

C2 also proceeds directly to phase three and currently permits any guarded
cage. For example, Kb1/Rd2 against Kc3 permits C2 Ra2, then Kd3 and R1 Rc2.
The latter position can itself be a legal starting position. Thus even
addressing only the cage-building phase would not settle all entries.

Making B2 choose the smallest cage may be worth a separate comparison, but
it does not establish the proposed one-square property. It adds a cage-size
comparison while leaving this two-square case. An explicit one-square R1
would be a separate method variant needing its own checks and Daniel's
adoption; none is adopted or implemented here.
