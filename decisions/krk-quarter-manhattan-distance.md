# Quarter-board: Manhattan distance with unchanged-distance fallback

Research requested by Daniel on 2026-10-13, at commit **`3a06eab`**, source
**`2fc49d89230d477f`**. The proposed single king rule reduces Manhattan
distance to Black if possible, otherwise keeps it unchanged, always guarding
the rook. Manhattan distance is the absolute file difference plus the absolute
rank difference. Every move satisfying the deciding condition is permitted.
Current R1, R2 restoration and the other phases remain fixed.

## Results

**8,976 of 175,168 legal starts retain guaranteed mate under every permitted
continuation. The remaining 166,192 lose that guarantee.** There is no global
mating bound for this proposal.

The graph contains 185,168 states, 534,576 White choices and 2,628,976
Black-reply or terminal edges. There are **480 reachable method states with
no instructed move**, representing **240 distinct boards**. No direct rook
capture or stalemate is introduced. R2 restoration remains unique in all
1,392 states where it applies.

The 8,976 guaranteed starts have unchanged bounds compared with the current
method: maximum 15 White moves, mean longest line 8.772727273. These figures
describe only that restricted population, not the full method.

## Why the fallback fails

White **Ke5/Rd4**, Black **Ke3**, White to move:

```text
8/8/8/4K3/3R4/4k3/8/8 w - - 0 1
```

R1 cannot shrink. The only legal king move that keeps the rook guarded is
**Kd5**. Manhattan distance increases from **2 to 3**, so neither the
reducing condition nor the unchanged-distance fallback permits it. The current
R4 correctly supplies this move aside. The complete guarded king-move set was
also verified with python-chess.

The [full-game counterexample](evidence/krk-quarter-manhattan-distance-counterexample.pgn)
starts with White Ka1/Rb1 against Kc2 and reaches a similar block after
11 White moves: White Ka7/Rb6 against Kc7, with no instructed continuation.
Every move up to the block is legal and meets the proposed rules.

Changing the metric therefore does not justify removing the target-based rules
under this reduce-or-keep condition. A rule that allows the required increase
would be a different proposal needing its own progress check.

## Verification and reproduction

The [checker](../tools/checks/krk_quarter_manhattan_distance_check.py) first aligns every move,
complete Black reply, remembered successor and longest-line value in the
current production graph with the independent coordinate model. It builds the
proposal afresh from all legal starts and recomputes the universal fixpoint,
retaining failures and cycles rather than pruning them.

A separately compiled Ubuntu/WSL Rust variant, source **`25bec6ef4f84ebf1`**,
agrees with every state, root, White choice, Black reply, successor, failure
flag and solved/unresolved value. The [retained results](evidence/krk-quarter-manhattan-distance-results.json)
record identities, counts and the counterexample. Production source and
playing instructions remain unchanged.

After exporting the current production graph to
`target/quarter-noncrossing-adoption/graph.tsv`, reproduce with:

```text
python ../tools/checks/krk_quarter_manhattan_distance_check.py
```

Only ignored experimental source and build artifacts are changed. This is
development research, not an adopted playing rule or a human usability trial.
