# Quarter-board: reduce Manhattan distance, otherwise keep, otherwise increase

Research requested by Daniel on 2026-10-13, source **`2fc49d89230d477f`**.
This proposal replaces the target-based king rules with three priorities:
reduce Manhattan distance to Black if possible; otherwise keep it unchanged
if possible; otherwise increase it. All king moves keep the rook guarded, and
every move in the first available category is allowed. R1 and the other
phases remain fixed; R2 restores a lost cage as before.

The added increase fills all previous move gaps, but cycles remain.
**8,976 of 175,168 starts retain universal mate; 166,192 admit cycles.**
The graph contains 185,288 states, 535,216 White choices and 2,631,008
Black-reply or terminal edges. No direct move gap, stalemate or rook capture
remains. Restoration is unique in all 1,392 states where it is needed.
There is no finite overall longest-line bound.

## Cycle

White **Ka7/Rb6**, Black **Kc7**, White to move:

```text
1. Ka6 Kd7 2. Ka7 Kc7
```

R1 cannot shrink on either turn. Ka6 is the necessary increase from Manhattan
distance two to three. After Kd7, Ka7 reduces the distance from four to three,
so the rule permits it. Kc7 returns the board. This sequence can repeat.

But Kb7 was also available on the second White turn, reducing four to two.
The failure is the freedom to choose a smaller reduction when a larger one
is available. The [complete counterexample PGN](evidence/krk-quarter-manhattan-fallback-counterexample.pgn)
reaches the cycle from White Ka1/Rb1 against Kc2; it verifies exact method-state
repetition as well as the board and all move legality.

The [checker](../tools/checks/krk_quarter_manhattan_fallback_check.py) independently verifies
the baseline, then derives every proposed move, reply and continuation and
solves the universal fixpoint. A separate Ubuntu/WSL Rust variant, source
**`b80582b774d8b6ca`**, agrees on every state, root, edge, failure flag and
solved/unresolved value. [Results](evidence/krk-quarter-manhattan-fallback-results.json)
retain the artifact identities. No production rule changed.

The follow-up [minimum-Manhattan rule](krk-quarter-minimum-manhattan.md) closes
this distinction and is equivalent to the current target-based king moves.
Reproduce this three-category experiment with:

```text
python ../tools/checks/krk_quarter_manhattan_fallback_check.py
```

As for the preceding experiments, the current production graph must first be
exported to `target/quarter-noncrossing-adoption/graph.tsv`. The experiment
uses ignored source/build copies, not the production implementation.
