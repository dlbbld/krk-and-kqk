# KQK: the Qc7 stalemate example

Development clarification, 2026-10-09. Runtime source identity:
`297686c4823b6456`. The permitted moves and implementation are unchanged.

## Finding

Daniel supplied this legal starting position and continuation:

```pgn
[Variant "From Position"]
[SetUp "1"]
[FEN "1k6/8/3K4/8/8/8/7Q/8 w - - 1 1"]

1. Qh7 Ka8 2. Qc7 1/2-1/2
```

**2.Qc7 is stalemate.** Black is not in check. The queen attacks a7 and b7
along the seventh rank and b8 diagonally; Black has no legal move.

Qh7 is permitted by C1 and builds a valid cage. After Ka8, Qc7 reaches knight
distance without crossing Black's rank or file, but its cage has only a8
unattacked. It therefore fails the validity condition.

The existing implementation rejects Qc7. The document also rejects it through
the general instruction that every move in phases two and three must keep the
cage valid. However, L1's local sentence did not repeat this decisive condition.
Following that sentence alone leads to Daniel's draw. This is a presentation
failure even though the full formal instructions and code contain the safeguard.

The [earlier phase-two review](kqk-phase-two-validity.md) already demonstrated
this corner trap. Its conclusion relied on the former term "L cage" carrying
the validity requirement. After that term was removed, the requirement remained
in the general instructions but became less visible at the move decision.

## Clarification and correct continuation

L1 and H3 now explicitly require **keeping a valid cage** when reaching knight
distance. The supplied position is also included in the phase-two examples.
This restates the existing condition; it does not change permitted play.

After 1.Qh7 Ka8, no valid L1 move exists. L2 permits only **2.Qd7**, which
establishes the final cage a8/b8. Phase three is skipped. After **2...Kb8**,
F1 permits **3.Kc6**, reaching the target band. After **3...Ka8**, M1 permits
**4.Qb7#**.

The [geometric validity proposal](kqk-geometric-valid-cage.md) would also reject
Qc7 immediately: the queen is a knight's move from the enclosed corner a8.
That proposed definition remains undecided.

## Verification

Independent legal replay confirms both the stalemate and the mating continuation.
The independent instruction functions in [review07_check.py](review07_check.py)
confirm C1, L2, F1 and M1 for the correct line. The existing release executable
agrees that Qd7 is the only permitted move after Ka8.

A focused Rust regression test checks the C1-to-phase-two transition and the
unique L2 answer. It compiles, but Windows Application Control blocked execution
of the newly built test process with error 4551. The test is therefore not
reported as passed. Formatting and whitespace checks pass.

Evidence: [replay and instruction checks](kqk-qc7-stalemate.log).
