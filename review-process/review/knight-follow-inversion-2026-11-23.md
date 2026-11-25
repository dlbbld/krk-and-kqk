# Knight Follow: what the edge inversion does

Asked by Daniel in chat on 2026-11-23, for a "how it works" passage in the
Knight Follow method book: the inversion shrinks the cage, without it the
method would not always mate, and the total of the cage's files and ranks
never increases.

Reviewer: Claude, 2026-11-23. Adopted graph of commit `9e03d172`, runtime
source identity `b3b10fc94a20f447` (144,508 legal starts, longest game 31).
The run without the inversion is an **experiment**; no instruction and no
controller is changed. This is not an independent instruction-first review
and does not count towards the two independent AI reviews of the
publication gate.

A quarter cage is counted as the instructions define it: the block from the
queen's square to the cage corner, both walls included.

## Files plus ranks never increase after the build

For every position the method reaches and every White move it permits, the
quarter cage before the move was compared with the quarter cage after it.

| Rule | Total falls | Total equal | Total rises |
| --- | ---: | ---: | ---: |
| 1.1 Build, from an invalid quarter cage | 24 | 0 | 5,640 |
| 2.1 Shrink | 61,296 | 5,280 | 0 |
| 3.1 Corner finish | 1,400 | 0 | 0 |
| 3.2 and 3.3 Invert | 4,344 | 0 | 0 |
| 3.4 Restore knight distance | 24,056 | 0 | 0 |
| 3.5 Follow | 0 | 11,816 | 0 |
| 3.6 King waiting move | 0 | 5,264 | 0 |
| 4.1 King to the support mating square | 0 | 2,520 | 0 |
| 4.2 Mate | 16 | 0 | 0 |

The counts are distinct moves per position-and-memory state. The remaining
1.1, 1.2 and 1.3 moves start without a quarter cage, and 24 mating moves
of 4.2 leave Black's king on the queen's rank or file. No move of phases two
to four leads back into phase one. So once the valid quarter cage is built,
the total of its files and ranks never increases. The number of squares can
increase on a follow: White Ka1/Qb2 against Kd1, 3.5 plays Qc3, the cage
goes from seven files and two ranks (14 squares) to six files and three
ranks (18 squares), total 9 both times.

## What an inversion saves

All 4,344 inversions change the cage corner. Each lowers the total of files
and ranks by 3 or by 5 and saves between 6 and 35 squares.

Example used in the book: White Kd2/Qa4 against Kb6, White to move. 3.3
plays Qc4.

| Valid quarter cage | Before | After | Saved |
| --- | ---: | ---: | ---: |
| Files | 8 | 3 | 5 |
| Ranks | 5 | 5 | 0 |
| Files + ranks | 13 | 8 | 5 |
| Squares | 40 | 15 | 25 |

## Experiment: Knight Follow without rules 3.2 and 3.3

Rules 3.2 and 3.3 switched off, every other rule unchanged; the queen on an
edge at knight distance then falls through to 3.5 and 3.6. Patched build
with the environment switch `KF_NOINVERT=1`, runtime source identity
`0874c3590ab0a05e`; with the switch unset and `KF_SUPPORT=1` the same build
reproduces the adopted graph apart from its source line.

| | Adopted | Without inversion |
| --- | ---: | ---: |
| Legal starts | 144,508 | 144,508 |
| Guaranteed to mate | 144,508 | 94,016 |
| Not guaranteed to mate | 0 | 50,492 |

A start counts as not guaranteed when permitted White moves and legal Black
replies can return to an earlier position-and-memory state. One such loop,
from White Kd2/Qa4 against Kb6: 1.Kc2 Kc5 2.Qb3 Kd4 3.Kd2 Kc5 4.Qa4 Kb6, and
the starting position is back with White to move. In the experiment graph
1.Kc2 and 3.Kd2 are king waiting moves of 3.6, and 2.Qb3 and 4.Qa4 are
follows of 3.5.

A second count asks whether White could still mate by choosing well among
the permitted moves, for example another king wait. A start counts as
winnable when some permitted White move leads to mate, or to a winnable
position, against every legal Black reply.

| Without inversion | Starts |
| --- | ---: |
| Mate guaranteed for every permitted White choice | 94,016 |
| Mate only if White chooses well among the permitted moves | 26,548 |
| Black can avoid mate against every permitted White choice | 23,944 |

White Kd2/Qa4 against Kb6 is in the last row: all eight king waits are
permitted, and none leads to a forced mate. On the adopted graph the same
count returns 144,508 winnable starts.

The method book shows the loop move by move in four diagrams and quotes the
figure of 50,492 starts (added on Daniel's request of 2026-11-23).

Later on 2026-11-23 Daniel decided that the book no longer explains that the
inversion shrinks the cage. The before-and-after diagrams, the table and the
paragraph on the total of files and ranks are removed from the book. The
passage is now "Why is the inversion necessary?": the loop in four diagrams
and the figure of 50,492 starts, followed by a note to remember, "On an edge,
look for the inversion".

## Reproduction

In [knight-follow-inversion-2026-11-23](knight-follow-inversion-2026-11-23):

- `sums.py <graph>`: the table of rises and falls and the inversion figures,
  on the graph from `kqk_daniel --knight-follow graph`.
- `experiment-switches.patch` on commit `f17b3a26`: the Knight Follow
  switches of the [slack scan](slack-scan-2026-11-23.md) plus `KF_NOINVERT`. Export with
  `KF_SUPPORT=1 KF_NOINVERT=1 kqk_daniel --knight-follow graph`.
- `worst.py <graph>`: starts guaranteed to mate, counting loops and dead ends
  as not guaranteed. On the adopted graph it returns 144,508 starts, longest
  31, mean 14.0477.
- `loop.py <graph>`: starts from which White can force mate by choosing among
  the permitted moves, and the permitted moves in the four loop positions.
