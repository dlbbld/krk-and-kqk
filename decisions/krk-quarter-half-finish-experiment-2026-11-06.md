# KRK quarter-board with the half-board finish: experiment — 2026-11-06

**Code removed, 2026-12-07.** The experiment's code and its command-line selector were removed from the controller; they are kept in [release 0.8.0](https://github.com/dlbbld/krk-and-kqk/tree/0.8.0).

**Experiment, not adopted.** Daniel asked what happens if the quarter-board
method switches to the KRK half-board play for the last ranks once our king
stands on the rank next to the rook's rank (rank play; file play the same with
files). His illustration, rank play, White Kd5, Rd6 v Black Ke8, White to
move: 1.Ke6 Kf8 2.Rd7 Ke8 3.Rh7 Kf8 4.Ra7 Kg8 5.Kf6 Kh8 6.Kg6 Kg8 7.Ra8#.
The current half-board rules play differently there (1.Ra6, 2.R2), so the
measurement uses the half-board rules as written, not that move order.

## Rules as implemented

`src/krk/quarter_half_finish.rs`, run with `krk_daniel --quarter-half-finish`.
The quarter-board method is played until, at the start of an ordinary turn
(not inside 3.2, the Quick task or 5.R2/5.F2), there is a half cage with our
king on the rank next to the rook's rank (or file next to the rook's file).
From then on the half-board phase two (2.R1–2.R7 or 2.F1–2.F7) is played to
mate with that direction held. If both directions qualify, either may be
chosen.

## Results

All 175,168 legal starts, every permitted choice and Black reply.

| Version | Starts that always mate | Longest | Mean |
| --- | ---: | ---: | ---: |
| Switch as above | 175,168 | 38 | 26.225 |
| Switch only with Black on the edge line (`KRK_QH=E`) | 175,168 | 43 | 30.879 |
| Quarter-board method unchanged | 175,168 | 36 | 25.038 |
| Half-board method unchanged | 175,168 | 37 | 18.146 |

python-chess confirms every move after the switch (67,536 states, 261,208
moves, 208 mating moves; every Black reply present).

Measured with source identity `786d43276a952eb6` before commit; the commit
adding this record contains that source.
