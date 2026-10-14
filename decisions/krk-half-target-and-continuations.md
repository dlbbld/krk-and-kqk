# Half-board king target and file continuations

Development check, 2026-10-13. Production source identity:
`2e054edc95ffb422`, on `further-grinding` with local instruction edits.
The playing source is unchanged by this work. The target and approach
definitions move under "The words"; the approach and waiting rules refer
to them. CF2–CF6 explicitly return to CF1 after Black's reply.

## Definition agrees with the existing method

King distance is Chebyshev distance. An approach follows the shared rank
or file; otherwise it takes a diagonal step reducing both coordinate
differences. Our king stays on its side of the rook's rank or file.
The king target is defined separately for rank and file play, as the final
definition. It is recalculated from Black's current position.

An independent coordinate calculation derived from these definitions agrees
with every approach choice in the baseline graph: 25,268 CR6 choices and
25,268 CF5 choices. Each target is a knight's move from Black when its
approach rule is reached, each step is legal, and it reduces king distance.
All 40 existing instruction examples also pass.

## Any target-distance reduction is a different method

The experiment replaces both approach rules with every legal king step
that reduces Chebyshev distance to the same target, keeps the cage, and
leaves the rook safe. Every other rule, optional choice and memory stays fixed.

| Method | Starts with universal mate | Mean longest line | Maximum | States |
| --- | ---: | ---: | ---: | ---: |
| Existing approach | 175,168 / 175,168 | 21.982188528 | 47 | 242,784 |
| Any safe target-distance reduction | 175,168 / 175,168 | 28.702137377 | 59 | 242,784 |

The unchanged state count does not mean unchanged choices. Extra king steps
lengthen the worst permitted lines. Daniel explicitly chose to retain the
existing rank/file/diagonal steps after seeing the 59-move result.
The variant source identity is `fc16ec4ec9ab704c`.

## CF4 must restart at CF1

The existing graph has 2,280 non-mating Black reply edges after CF4:

- 2,040 continue with CF5 King approach.
- 240 continue with CF3 Evade rook.

The direct-CF5 experiment remembers that CF4 just ran, skips CF1–CF4 on
the next turn and attempts the existing canonical CF5 approach. It keeps
the legal-move, cage and rook-safety requirements.

Only 74,180 starts retain universal mate; 100,988 lose it. The graph has
243,924 states and 60 local move gaps. The maximum of 23 applies only to
the starts still guaranteed to mate, not to the whole method. Its source
identity is `646b076061c302c6`.

A concrete counterexample starts with White Ka3/Rb1 and Black Kc3:

```pgn
[SetUp "1"]
[FEN "8/8/8/8/8/K1k5/8/1R6 w - - 0 1"]
[Result "*"]

1. Rc1+ Kd2 2. Kb3? Kxc1 *
```

The proposed approach leaves Rc1 unguarded and capturable. With the general
rook-safety requirement, that approach supplies no allowed move. The existing
method instead reaches CF3 and plays Rc8, then starts again at CF1 after
Black's reply. Keep CF4-to-CF1.

## Reproduction and verification

[krk_half_target_check.py](../tools/checks/krk_half_target_check.py) builds throw-away source
copies under the ignored `target/` directory. It does not edit production
source. It exports both full graphs, checks source identities, independently
replays every edge with python-chess and recomputes the all-successor longest
line fixpoint. Both independent graph results agree with Rust:
`(175168, 175168, 59)` and `(175168, 74180, 23)`.

Recorded working-tree command (Ubuntu/WSL), not a reproduction instruction
for today's source. The measured baseline `2e054edc95ffb422` has no matching
retained Git snapshot, so this experiment cannot currently be reproduced
from Git alone:

```bash
python3 review/krk_half_target_check.py
```

With the matching historical source and caches, `--reuse` replays already
generated variant graphs. The relocated driver refuses today's source. `--skip-replay`
only summarizes their recorded values and is not independent graph verification.
[Saved results](evidence/krk-half-target-and-continuations-results.json) record the
measurements, identities, definition counts and independent replay outcomes.

This is development evidence, not publication-readiness approval.
