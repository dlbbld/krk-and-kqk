# KQK cage size — verification

**Historical verification:** superseded by [review07-response.md](review07-response.md).
The results below describe runtime source identity `9c6dea06582f61fa`.

Checked implementation identity: `9c6dea06582f61fa`.

KQK cage size counts the complete rectangle, including its bordering queen
rank and file and the queen's square. The instruction document uses this
definition and separates playing instructions, practical explanations and
examples.

The size regression check counts every square accepted by `Cage::contains`
for every queen/Black placement that defines a rectangle. All counts agree
with `Cage::size`.

An exhaustive comparison with the implementation at `04ebafe` confirms that
all **144,508 legal KQK positions** retain identical deciding instructions
and complete permitted move sets. Including the walls changes the displayed
size, but no smaller-cage comparison used by the method changes its result.

All 13 position examples reproduce their full permitted move sets. Every
White move in the 13-move example game follows the instructions, and the
game ends in mate. All eight corner target bands agree with the code.

The complete public harness passes **38 Rust tests and 11 Python tests**,
independent complete-graph replay for all three methods, and **400 complete
longest games per method**. Every permitted White choice and every legal
Black reply counts in the graph calculation.

| Method | Mating legal starts | Reachable states | Mean longest line | Maximum White moves |
| --- | --- | --- | --- | --- |
| Half-board | 175,168 / 175,168 | 242,784 | 21.982188528 | 47 |
| Quarter-board | 175,168 / 175,168 | 178,044 | 23.828210632 | 33 |
| KQK | 144,508 / 144,508 | 144,508 | 13.425969496 | 33 |

All methods have zero failing starts. Measurements are unchanged.

Rust tests and independent graph checks ran from an exact source copy on
the WSL Linux filesystem. Native Windows formatting, static checks, release
build and KQK measurement also passed. The native executable reports the
same implementation identity and KQK measurement.

See [the complete harness and comparison log](kqk-cage-size-verification.log).
The public harness can be repeated with `python tests/evidence_harness.py`.

A separate exhaustive cage-entry check partitions the 144,508 legal KQK
positions into 2,448 with mate in one, 69,504 remaining positions with a valid
cage, 72,108 remaining positions where C1 builds a cage immediately, and
448 remaining positions needing a king march. This confirms that K1/K2 must
also apply before a cage exists. The cage-entry example and all three Black
replies agree with the current implementation. No method code changed in
this wording clarification.
