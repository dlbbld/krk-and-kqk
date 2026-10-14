# Quarter-board: king routes avoiding the rook

Research requested by Daniel on 2026-10-13, at commit **`3a06eab`**, source
**`2fc49d89230d477f`**. Daniel selected the shortest king route avoiding the
rook's square. It replaces the distance measure in the proposed guarded king
rule: reduce the distance to Black if possible; otherwise keep it unchanged.
Every move satisfying the deciding condition is allowed. Current R1, R2
restoration, the mating allowance and all other phases remain fixed.

## Exact distance

Count the minimum number of king steps between the two king squares on the
board with the rook square forbidden. As with ordinary geometric king distance,
Black's attacks are not additional forbidden route squares. The hypothetical
route is a distance measure, not a sequence of legal moves towards capturing
the black king. The actual White move must be legal and guard the rook.

For Ka2 versus Kc4 with Rb3 the distance is **3**, via a2–b2–c3–c4. From a4
it is **2**, via a4–b4–c4. Daniel explicitly confirmed the three-move reading.

The independent model computes the distance by breadth-first search. The
experimental Rust implementation uses an equivalent formula: ordinary king
distance plus one exactly when the kings share a diagonal and the rook lies
strictly between them on that diagonal. All **254,016** combinations of rook,
starting square and destination square, excluding the rook as an endpoint,
were checked: the two computations agree everywhere.

## Result

Avoiding the rook rules out the previous Ka3/Rb3 versus Kc4 loop, but other
cycles remain. **Only 8,944 of 175,168 starts retain guaranteed mate under
every permitted continuation; 166,224 starts admit cycles.** There is no
finite overall longest-line bound.

| Graph result | Count |
| --- | ---: |
| Reachable states | 183,648 |
| Permitted White choices | 532,296 |
| Black-reply and terminal edges | 2,617,704 |
| Direct move gaps, stalemates or rook captures | 0 |
| Lost-cage restoration states, each with one move | 1,392 |

The restricted 8,944 guaranteed starts have a maximum of 15 White moves and
mean longest line 8.781753131, unchanged from the current method. Those figures
do not apply to the full population. All other starts allow cycles despite
the corrected distance and continued guarding of the rook.

## New two-move cycle

White **Kb5/Rb6**, Black **Kc7**, White to move:

```text
8/2k5/1R6/1K6/8/8/8/8 w - - 0 1
1. Ka6 Kd7 2. Kb5 Kc7
```

R1 cannot shrink on either White turn. Initially the rook-avoiding distance
is two, so it cannot legally be reduced; Ka6 keeps it at two. One hypothetical
two-step route from a6 to c7 is a6–b7–c7, which avoids b6.
After Kd7 the route distance is three. Kb5 reduces it to two, using the
rook-free diagonal route b5–c6–d7 for the distance calculation.
Kc7 returns the original board, with the rook still guarded.

The [short cycle PGN](evidence/krk-quarter-rook-route-distance-cycle.pgn) shows two
repetitions. Every move is legal, matches the proposed rule and was checked
with python-chess. After the second and fourth White moves, the exact board
and remembered method state coincide. The
[complete counterexample PGN](evidence/krk-quarter-rook-route-distance-counterexample.pgn)
reaches this cycle from White Ka1/Rb1 against Kc2, so it is reachable during
ordinary full-method play.

## Verification

The [checker](../tools/checks/krk_quarter_rook_route_distance_check.py) independently aligns
the complete current production graph first, then builds the proposal from
all legal roots and follows every new king choice, Black reply and remembered
continuation. It solves the universal maximum without removing cyclic choices.

A separately compiled Ubuntu/WSL Rust variant, source **`bb800eee318c8db2`**,
agrees with every node, root, White choice, Black reply, successor, failure
flag and solved/unresolved value in the independent graph. This validates
the result by two implementations, including two different distance algorithms.
The [results](evidence/krk-quarter-rook-route-distance-results.json) retain artifact
identities, the full counts and the cycle witness.

After exporting the current production graph to
`target/quarter-noncrossing-adoption/graph.tsv`, reproduce with:

```text
python ../tools/checks/krk_quarter_rook_route_distance_check.py
```

Only ignored experimental source and build artifacts are changed. Production
source and playing instructions remain unchanged. The result rules out this
unrestricted distance rule; it does not rule out another target-free progress
condition or establish what the unspecified video teaches.
