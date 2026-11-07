# KRK quarter-board: last-rank chase experiment — 2026-11-07

**Experiment, not adopted.** Daniel found this manoeuvre in the tablebase:
phases one to three push Black's king onto the last rank (or file); then our
king walks round the rook onto that rank and chases Black's king along it.
It replaces phases four and five.

His game, rank play, White Ka6, Rb6 v Black Kc8, White to move:

| Move | White | Black |
| --- | --- | --- |
| 1 | Rb7 | Kd8 |
| 2 | Ka7 | Kc8 |
| 3 | Ka8 | Kd8 |
| 4 | Kb8 | Ke8 |
| 5 | Kc8 | Kf8 |
| 6 | Kd8 | Kg8 |
| 7 | Ke8 | Kh8 |
| 8 | Kf7 | Kh7 |
| 9 | Rb6 | Kh8 |
| 10 | Rh6# | |

with 2...Ke8 3.Kb8 Kd8 4.Ra7 Ke8 5.Kc8 and the other side lines of his PGN.
With the rook on the edge file, White Ka6, Ra7 v Black Kb8, White to move:
1.Kb6 Kc8 2.Rb7 Kd8 3.Ka7 Kc8 4.Ka8.

## Rules as implemented

`src/krk/quarter_rank_chase.rs`, run with `krk_daniel --quarter-rank-chase`.
Rank play: Black on the 8th rank, the rook on the 7th; file play is the same
pattern turned. White to move, first applicable:

- **C.1 Behind.** Our king is not on the 8th rank: it walks round the rook, on
  the side away from Black, onto the 8th rank, keeping the rook guarded. If it
  cannot (rook on the edge file), it goes to the 6th rank on the file next to
  the rook towards Black, and then the rook steps onto that file.
- **C.2 Corner.** Black in the corner, our king three squares away on the 8th
  rank: the king steps diagonally onto the 7th rank towards Black; after
  Black's reply the rook moves one square down its file, then mates along its
  rank.
- **C.3 Chase.** Our king steps along the 8th rank towards Black, if it does
  not then stand next to Black's king.
- **C.4 Wait.** Otherwise the rook moves along the 7th rank away from Black,
  any distance; on the edge file, one square back.

In every rule: no move that stalemates (S), and a rule without a possible
move gives way to the next rule (F). Daniel agreed to S and F on 2026-11-07
and gave the play he wants (C.4 widened to include it; reading not yet
confirmed by him):

- Rank play, White Kd7, Rc7 v Black Ka8, White to move: 1.Kd8 Kb8 2.Rd7 Ka8
  3.Kc7 Ka7 4.Rd6 Ka8 5.Ra6#.
- Rank play, White Ke8, Rf7 v Black Kh8, White to move: 1.Ra7 Kg8 2.Rb7 Kh8
  3.Kf7 Kh7 4.Rb6 Kh8 5.Rh6#.

All four games and all side lines replay exactly.

## Results

All 175,168 legal starts, every permitted choice and Black reply. `KRK_RC`
selected the corrections before they were agreed; the rows below were
measured with the one-square wait.

| Variant (`KRK_RC`) | Starts that always mate | Longest | Mean |
| --- | ---: | ---: | ---: |
| As read | 7,236 | (fails) | |
| S | 7,496 | (fails) | |
| F | 7,236 | (fails) | |
| S+F | 132,808 | (fails) | |
| S+F with the widened wait (current rules) | 132,808 | (fails) | |
| Quarter-board method | 175,168 | 36 | 25.038 |

- **S: no move that stalemates.** File play, White Kd2, Rc2 v Black Ka1: C.1
  allows 1.Kc1, stalemate.
- **F: if the corner step is blocked by our own rook, or the chase step is
  not allowed, the next rule applies.** Rank play, White Ke8, Rf7 v Black
  Kh8: C.2 wants 1.Kf7, where the rook stands; with S+F, 1.Re7 Kg8 2.Rd7 Kh8
  3.Kf7 Kh7 4.Rd6 Kh8 5.Rh6# (with the widened wait 1.Ra7 is allowed too).

**Still open (current rules).** Rank play, White Kb6, Ra7 v Black Kb8, White to move,
reached from phases one and two: the edge manoeuvre plays 1.Rb7+, and Black
escapes behind the rook with 1...Ka8. A king step instead (1.Kc6) leaves the
rook to be taken. No rule is proposed yet.

Measured on the source of the commit adding this record. The build identity
does not include the experiment modules.
