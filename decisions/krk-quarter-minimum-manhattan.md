# Quarter-board: one king rule equivalent to the shrink-target rules

Research on 2026-10-13, against commit **`3a06eab`**, source
**`2fc49d89230d477f`**. Daniel's reduce/keep/increase proposal prompted this
precise follow-up. It is verified research, not yet an adopted instruction.

## The rule

Among the squares our king can move to while guarding the rook, choose one
with the **smallest Manhattan distance to Black**. Retain every tie.

This means reduce the distance as much as possible; if reduction is impossible,
keep it unchanged if possible; otherwise increase it as little as possible.
The three category priorities alone permit cycles; minimising within the
available category is the distinction that restores the guarantee.

This single instruction can replace **R3 Reach a shrink target, R4 Move aside
and R5 Approach a shrink target**, and removes their need for the shrink-target
definition. R1 remains the smallest non-crossing rook shrink. R2 remains the
unique rook restoration when the preceding king move lost the cage. After a
king move, restart phase-three rules; restore the cage first if it was lost.

## Exact equivalence

The [local equivalence checker](../tools/checks/krk_quarter_minimum_manhattan_equivalence.py)
enumerates every legal White-to-move board with a guarded cage larger than one
line. In all **3,520 positions where R1 cannot shrink**, the minimum-Manhattan
king move set is **exactly equal** to the current target-based move set:

| Current rule | Positions | Different permitted move sets |
| --- | ---: | ---: |
| R3 Reach a shrink target | 1,440 | 0 |
| R4 Move aside | 480 | 0 |
| R5 Approach a shrink target | 1,600 | 0 |

This preserves every tied choice, not merely one selected move. It is a
different expression of the current king moves, not a change in game play.
See the [equivalence results](evidence/krk-quarter-minimum-manhattan-equivalence-results.json).

## Complete measurement

| Measure | Result |
| --- | ---: |
| Legal / universally mating starts | **175,168 / 175,168** |
| Longest line | **36 White moves** |
| Mean longest line | **24.956658750** |
| Phase-three maximum | **30 White moves** |
| Starting bounds different from the current method | **0** |

Every reachable state resolves to mate, with no move gaps, stalemates, rook
captures or cycles. R2 remains unique in all **1,392** restoration states.
The [36-move longest game](evidence/krk-quarter-minimum-manhattan-longest.pgn) labels
all phase-three king moves with their Manhattan distances before and after.
It was replayed independently with python-chess and ends in verified mate.

The experimental graph has 184,088 states, 532,656 White choices and
2,620,560 reply/terminal edges. These counts exceed the current graph's
because the experimental continuation flag is stored after every phase-three
king move. If the cage still exists, that flag is cleared and ordinary play
resumes; if lost, R2 restores it. These additional memory representations do
not change the permitted moves or any starting-position bound.

## Verification and reproduction

The [full checker](../tools/checks/krk_quarter_minimum_manhattan_check.py) aligns every current
production move, complete Black reply, remembered successor and reported value
with the independent coordinate model before building the proposal afresh.
It then follows every minimum-distance choice and reply and independently
recomputes the universal bounds.

A separate Ubuntu/WSL Rust variant, source **`85090ea2439e404c`**, agrees on
every state, root, White choice, Black reply, successor, failure flag and
solved value. The [full results](evidence/krk-quarter-minimum-manhattan-results.json)
record the source, experimental executable and checker/model hashes.
The separate equivalence check also recomputes the phase-three bound from
the independently validated graph.

After exporting the current production graph to
`target/quarter-noncrossing-adoption/graph.tsv`, run:

```text
python ../tools/checks/krk_quarter_minimum_manhattan_check.py
python ../tools/checks/krk_quarter_minimum_manhattan_equivalence.py
```

Only ignored experimental source and artifacts are changed. The production
instructions still use the targets, pending Daniel's decision. This evidence
establishes equivalence of play; it does not replace human testing of which
wording is easier to read, remember or use in blitz.
