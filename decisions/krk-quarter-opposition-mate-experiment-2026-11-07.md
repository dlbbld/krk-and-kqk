# KRK quarter-board with a forced-opposition mate: experiment — 2026-11-07

**Code removed, 2026-12-07.** The experiment's code and its command-line selector were removed from the controller; they are kept in [release 0.8.0](https://github.com/dlbbld/krk-and-kqk/tree/0.8.0).

**Experiment, not adopted.** Daniel asked whether this mate pattern helps the
quarter-board method. Rank play, White Kd5, Rc6 v Black Kd8, White to move:

| Move | White | Black |
| --- | --- | --- |
| 1 | Ke6 | Ke8 (forced) |
| 2 | Rc8# | |

## Rule as implemented

`src/krk/quarter_opposition_mate.rs`, run with
`krk_daniel --quarter-opposition-mate`. At the start of every ordinary
quarter-board turn (not inside 3.2, the Quick task or 5.R2/5.F2): if our king
can move so that Black's king has exactly one legal move and the rook then
mates, play that king move, and after Black's reply mate with the rook.
Otherwise the quarter-board method is played unchanged.

## Results

All 175,168 legal starts, every permitted choice and Black reply.

| Version | Starts that always mate | Longest | Mean |
| --- | ---: | ---: | ---: |
| With the forced-opposition mate | 175,168 | 36 | 24.765 |
| Quarter-board method unchanged | 175,168 | 36 | 25.038 |

Per start: 3,188 starts get shorter (by 1 to 33 White moves), 280 get one
move longer, and 171,700 are unchanged. The pattern is played in 3,332
reachable states.

Measured with source identity `69c1285a7ccd6bee` before commit; the commit adding this
record contains that source.
