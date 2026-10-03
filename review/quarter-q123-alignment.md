# Q1, Q2 and Q3; Q1 first in C and B

Daniel's instruction of 3 October 2026 splits the existing startup Quick check
into three groups. He confirmed that Q2 retains the inward knight-distance
posts. He also adopted the Q1 opposition check first in connection and cage
building, and prohibited further harness runs until he authorises them.

## Instructions and implementation

| Check | Example at a1 | When checked |
| --- | --- | --- |
| Q1 | Black Ka1; our Ka3 or Kc1 | Startup; first in C and B |
| Q2 | Black Ka1; our Kc3, Kb3 or Kc2 | Startup |
| Q3 | Black Kb1; our Kb3 or Kc3; or Black Ka2; our Kc2 or Kc3 | Startup |

All corners and both bordering edges are included. The rook may be anywhere
that gives a legal White-to-move position. Each check starts the existing
shortest forced-mate task, in at most three White moves.

Inspection of the old and new coordinate predicates shows that their union
is identical: Q1 takes the two edge-opposition posts, Q2 the other three
corner posts, and Q3 the two inward posts beside a corner. The old a2 cases
are still covered by reflection across the diagonal. No startup position is
added or removed by the organisational split.

`q1_opposition_shape` is shared by the startup classifier and both ordinary
checks. C tests it before C1/C2; B tests it before B1/B2/B3 when the pieces are
connected and there is no cage. R, P and F do not gain a Quick override.
The new C entry is labelled CC; the existing B entry remains BC.

`QuarterPlay` remembers entry into either task. The production measurement
and longest-line output resolve each entire task before resuming their
ordinary parent graph. Every equally shortest White choice and every legal
Black reply is retained, and the longest resulting line counts. A task does
not stop merely because its initial king shape changes.

For example, White Kc1/Re3, Black Ka2 may reach Re2+ Ka1. C now checks Q1
before considering the former Rb2 stalemate. The pieces need not be connected
for this Q1 task to start.

## Evidence already available

Before this instruction, the authorised independent exhaustive measurement
included the same limited opposition check first in C as well as B. Its
preserved result, `counterfactual_same_limited_check_before_c` in
[quarter-corner-check-results.json](quarter-corner-check-results.json), is:

- 175,168 of 175,168 legal starts mate under every permitted choice/reply.
- Mean longest line: 23.828027950 White moves.
- Maximum longest line: 33 White moves.
- No failing starting position.

That was a proposal when measured and is now the adopted rule combination.
The unchanged startup union was previously verified on all 1,824 legal
starts against an independent exact mate table, including every shortest
choice and every Black reply. Q1's repeated entries are a subset of that
verified union, with no additional rook placement restriction.

These results support Daniel's claim that this limited check suffices. They
are prior evidence for the same instructions, not a new execution of the
edited source. Historical B-only PGNs and its 192 failures remain labelled
as historical evidence.

## Current verification status

The new code, instruction text and driver wiring have been reviewed by
inspection. Regression checks for the unchanged union, the three categories,
all symmetries, the intercepted C1 stalemate and complete task ownership are
prepared. The independent instruction interpreter, queue solver and replay
checker have been aligned with CC/BC and the new Quick naming.

**No compilation, tests, harnesses, replay runs or measurements have been
executed for this revision.** Fresh execution awaits Daniel's authorisation.
The historical measurement files have not been regenerated or overwritten.
The older representative `krk_daniel` board diagnostics do not measure a
complete startup/task-aware method; `quarter-free` and `quarter-free-worst`
remain the authoritative all-choice quarter-board measurement/game modes.

The half-board and KQK playing code is unchanged.
