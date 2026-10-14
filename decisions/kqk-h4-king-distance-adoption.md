# KQK H4: use king distance throughout

Development decision and verification, 2026-10-09. Runtime source identity:
`297686c4823b6456`. Publication readiness remains pending.

Daniel accepted the H4 simplification: Manhattan distance can leave the method
entirely, so both of H4's cases use king distance. The preceding H1 one-square
corner finish remains in place.

## Adopted instruction

> **H4 King march.** Otherwise move our king to any legal square outside
> the cage. Reduce its king distance to Black if possible;
> otherwise keep it unchanged.

Both cases now use king distance. Manhattan distance is removed from the
playing vocabulary and the phase-three explanation. The implementation,
independent instruction checker, implementation notes and project DNA use
the same rule. The valid-cage definition is unchanged.

This changes permitted play. For example, with White Kb1/Qc7 and Black Kd5,
H4 permits **Ka2 or Kb2**. Both reduce king distance from four to three;
the former rank-plus-file sum stays six, so it was excluded by the preceding
rule. With White Kb1/Qc2 and Black Ka3, no step reduces king distance, so H4
permits **Ka1 or Kc1**, both keeping it at two. The preceding rule allowed
only Ka1 because it reduced the rank-plus-file sum.

## Measured impact

All **144,508 legal White-to-move starts mate under every permitted White
choice and legal Black reply**, with zero failing starts. The maximum remains
**32 White moves**. The mean longest line rises from **14.201677416** to
**14.295983613 White moves**, an increase of about 0.094 moves.
Move-clock draw rules are excluded.

## Verification

All 27 targeted instruction tests pass, including the two examples above.
Formatting, Clippy with warnings denied and the release build pass.
The independent instruction checker verifies all 173,468 states, all
474,768 White choices and every next phase. It also checks that every H4
king step preserves a valid cage,
the corner finish and inversion guarantees, the phase-one and phase-two
move bounds, and the documented games.

The complete graph independently passes legal move replay, Black-reply
completeness, failure detection and recomputation of the longest-line values.

Evidence:

- [All-start measurement](evidence/kqk-h4-king-distance-audit.log).
- [Independent instruction alignment](evidence/kqk-h4-king-distance-alignment.log), produced
  by [review07_check.py](../tools/checks/review07_check.py).
- [Independent legal graph replay and maximum recomputation](evidence/kqk-h4-king-distance-graph.log),
  produced by [method_graph.py](../tools/method_graph.py).
- [A newly generated longest line](evidence/kqk-h4-king-distance-longest.pgn), independently
  replayed to checkmate in 32 White moves.

Other review08 findings remain pending in [TASKS.md](../TASKS.md), including
the phase-advance wording and the alternative valid-cage definition.
