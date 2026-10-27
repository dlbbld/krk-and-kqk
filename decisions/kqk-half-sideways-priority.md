# KQK half-board: higher-priority sideways shrink

Development experiments requested by Daniel on 2026-10-25. No playing
instruction or production controller change is adopted.

Daniel closed this investigation on 2026-10-25 and retained the adopted
KQK half-board method exactly as it stands. The experimental proposals
below are retained as history, with no adoption or further work pending.

The preceding [crossing experiment](kqk-half-close-wait.md) allows FR7/FF7
to minimise the whole corner rectangle, including by crossing Black's
line, while keeping the queen on its current rank/file. It mates from
all legal starts in at most 45 White moves.

Daniel then asked to try that move immediately after FR1, as FR2, only
when it strictly reduces the queen-box area, and to determine whether
FR7 is still needed. These runs replace the former FR2. The checks,
king approach, all continuations and startup handling otherwise remain.
No-check and six-square-box exclusions apply to the new queen moves.
All tied smallest boxes are retained. File play is the mirror.

## Measurements

| Experimental order | Starts mating under every permitted choice and reply | Failing starts |
| --- | ---: | ---: |
| FR1, strict sideways shrink, checks, king approach, waiting | 61,616 / 144,508 | 82,892 |
| Same order, no FR7/FF7 waiting move | 61,008 / 144,508 | 83,500 |
| Separate proposed correction: FR1, checks, strict sideways shrink, king approach, waiting | 64,280 / 144,508 | 80,228 |

Each controller reports maximum 17 White moves among successful starts
only. None has an overall mating bound. With waiting retained, the
exported graphs have no local failures: the failures are permitted cycles.
Removing waiting leaves 640 reachable states with no instructed move.

The main higher-priority variant was independently replayed in Python,
including every legal Black reply and a fresh all-successor fixpoint;
it agrees with the Rust measurement. The independent move model matches
all 50,040 changed-rule/source-state pairs, including strict size reduction
for the new FR2/FF2. The other two variants have controller audits,
source reconstruction checks and concrete legal witnesses, without a
separate complete Python replay.

## Why the priority matters

**It can pre-empt mate.** White Kb3/Qd2 against Black Ka1, rank play:

```text
8/8/8/8/8/1K6/3Q4/k7 w - - 0 1
1. Qe2 Kb1 2. Qd2 Ka1
```

FR7 supplies Qe2 because no smaller eligible box exists. The new early
FR2 then supplies Qd2, reducing the box from ten squares to eight, and
the position repeats. At move two, unchanged FR5 instead has Qe1 mate.
The new FR2 takes precedence over it.

**Putting checks first is insufficient.** White Kc3/Qd2 against Black Kb1:

```text
8/8/8/8/8/2K5/3Q4/1k6 w - - 0 1
1. Qe2 Ka1 2. Qd2 Kb1
```

This also restores the position. After 1...Ka1 no checking rule applies,
but the existing king approach would play Kb3. The sideways shrink instead
undoes the waiting move before the king can respond. Both cycles and the
available mating/king moves were independently checked for legality.

Retaining the former attacked-square FR2 as FR3 would not fix either
example: Black is on the rank immediately next to the queen, so that old
rule's condition is false. This observation does not claim identical
global counts for an unmeasured FR3-retaining version.

## When the box cannot shrink

The new FR2 must supply no move, allowing the later rules to be checked.
Checks and king approach can then make progress. If neither applies, a
waiting instruction is still needed and may have to enlarge the box.

For example, White Kb1/Qc2 against Black Ka3, rank play:

```text
8/8/8/8/8/k7/2Q5/1K6 w - - 0 1
```

The current corner rectangle has 21 squares. No legal nonchecking move
on rank 2 makes a smaller permitted rectangle. Neither checking rule
applies, and the king already occupies its approach square. Without FR7
there is no instructed move. The tested FR7 plays Qd2, temporarily
enlarging the rectangle to 28 squares.

The experiments therefore do not justify promoting the sideways shrink
ahead of checking or king approach, or removing FR7. A corrected early
priority would need another progress mechanism and Daniel's agreement
before adoption. The earlier 40- and 45-move variants remain separate
research alternatives, not adopted instructions.

## Reproducible source and retained evidence

All sources are retained base commit
`111d58c152d99e340395f57b1ce57f264dde217f` plus a permanent patch.
Each was reconstructed again from the base and patch, and its runtime
source identity matches the measured native Windows binary.

| Variant | Patch | Runtime source identity | Result |
| --- | --- | --- | --- |
| Early strict shrink with waiting | [priority-area.patch](evidence/kqk-half-close-wait/priority-area.patch) | `8d6e07fcb8ad432d` | [independent replay](evidence/kqk-half-close-wait/priority-area-results.json) |
| No waiting | [priority-area-no-wait.patch](evidence/kqk-half-close-wait/priority-area-no-wait.patch) | `3c1fa5c0bc40aa75` | [controller audit](evidence/kqk-half-close-wait/priority-area-no-wait-audit.json) |
| Checks before strict shrink | [area-after-checks.patch](evidence/kqk-half-close-wait/area-after-checks.patch) | `d2b938635b6c4bf7` | [controller audit](evidence/kqk-half-close-wait/area-after-checks-audit.json) |

The [main move-model result](evidence/kqk-half-close-wait/priority-area-move-alignment.json)
and failure witnesses for [early shrink](evidence/kqk-half-close-wait/priority-area-failures.json),
[no waiting](evidence/kqk-half-close-wait/priority-area-no-wait-failures.json)
and [checks first](evidence/kqk-half-close-wait/area-after-checks-failures.json)
are retained separately. Their source states include the selected direction
and remembered method phase; startup is not re-entered mid-game.

Reproduce with the commands in the [preceding record](kqk-half-close-wait.md),
selecting the relevant patch and experimental source/binary/graph paths.
For the move model use `--crossing-area --priority`.
The prior crossing-area model's exact bytes are retained as
[crossing-area-model.py](evidence/kqk-half-close-wait/crossing-area-model.py),
preserving its recorded hash before adding the new priority option.
