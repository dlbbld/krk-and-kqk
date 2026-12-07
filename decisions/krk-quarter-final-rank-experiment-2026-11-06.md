# KRK quarter-board: final-rank pattern experiment — 2026-11-06

**Code removed, 2026-12-07.** The experiment's code and its command-line selector were removed from the controller; they are kept in [release 0.8.0](https://github.com/dlbbld/krk-and-kqk/tree/0.8.0).

**Experiment, not adopted.** Daniel asked whether the quarter-board method can
finish with another mating pattern instead of keeping king and rook connected
to the end. Phases one to three stay; when the quarter cage is one line, the
pattern replaces phases four and five. His example, rank play, White Ka6,
Rb7 v Black Kc8, White to move:

| Move | White | Black |
| --- | --- | --- |
| 1 | Kb6 | Kd8 |
| 2 | Rc7 | Ke8 |
| 3 | Kc6 | Kd8 |
| 4 | Kd6 | Ke8 |
| 5 | Rd7 | Kf8 |
| 6 | Ke6 | Ke8 |
| 7 | Kd6 | Kf8 |
| 8 | Re7 | Kg8 |
| 9 | Ke6 | Kf8 |
| 10 | Kf6 | Kg8 |
| 11 | Rf7 | Kh8 |
| 12 | Kg6 | Kg8 |
| 13 | Rf6 | Kh8 |
| 14 | Rf8# | |

with the side line 2.Kc6 Kc8 3.Rb4 Kd8 4.Re4 Kc8 5.Re8#. Daniel's correction:
with the kings in opposition, mate if possible; if not (the rook is next to
our king), play the mate in three. Under it, move 7 becomes 7.Rd1 Kf8 8.Rg1
Ke8 9.Rg8#.

## Rules as implemented (reading confirmed by Daniel)

`src/krk/quarter_final_rank.rs`, run with `krk_daniel --quarter-final-rank`.
Rank play: Black on the 8th rank, the rook on the 7th, the cage's corner on
Black's side; file play is the same pattern turned. Once entered, the pattern
is used to the end. White to move, first applicable:

- **4.1 Walk.** Our king is not on the 6th rank: step towards it, keeping the
  rook guarded (Daniel's option A).
- **4.2 Mate.** The kings are in opposition and the rook can move to the 8th
  rank on a square not next to Black's king.
- **4.3 Mate in three.** The kings are in opposition otherwise. (1) The rook
  moves down its file, to any square. (2) After Black's reply, mate if Black
  is in the corner; otherwise the rook moves along its rank to the file beyond
  Black's king. (3) Mate on the 8th rank.
- **4.4 Chase.** Our king one square along the 6th rank, or the rook one square
  along the 7th, towards Black's king, so that the rook stays on our king's
  file or the next file. Either move may be chosen.

## Results

All 175,168 legal starts, every permitted choice and Black reply.
`KRK_FR` selects the labelled diagnostic variants; the default is the reading
above.

| Variant (`KRK_FR`) | Starts that always mate | Longest | Mean |
| --- | ---: | ---: | ---: |
| As read | 592 | (fails) | |
| C, K, M or S alone | 592–732 | (fails) | |
| C+K+M | 1,808 | (fails) | |
| any three of the four with S | 868–2,340 | (fails) | |
| **C+K+M+S** | **175,168** | **37** | **25.893** |
| Quarter-board method (phases four and five) | 175,168 | 36 | 25.038 |

From the 912 positions where phase three ends, the finish takes at most 14
White moves with C+K+M+S (mean 8.73), against 13 (mean 8.55) with phases four
and five. The longest start is the same in both: White Kb1, Rd3 v Black Ke1.
python-chess confirms every move of the pattern in the C+K+M+S graph (1,136
states, 2,048 moves, 248 mates; every Black reply present).

## The four gaps (proposed corrections, not agreed)

All rank play, White to move.

- **C: the chasing rook gives check.** White Kc6, Rc7 v Black Kd8: 4.4 allows
  1.Rd7+, and Black escapes behind the rook with 1...Kc8. Correction: the
  rook does not step onto Black's file.
- **K: the waiting rook blocks itself.** White Ke6, Rd7 v Black Ke8: 4.3 allows
  1.Rd6 Kf8, and the rook on d6 cannot pass our king to reach the g-file.
  Correction: the waiting move does not go to our king's rank.
- **M: only the chase is available, and it stalemates, though mate exists.**
  White Kg6, Rf7 v Black Kh8: 4.4 allows only 1.Rg7, stalemate; 1.Rf8# is
  available. Correction: mate first whenever a mate is available.
- **S: a chase move stalemates.** White Kf6, Rf7 v Black Kh8: 4.4 allows 1.Kg6
  and 1.Rg7; 1.Rg7 is stalemate. Correction: no chase move that stalemates.

Each of the four is needed; without any one of them some starts fail.

Measured with source identity `ef73574390b2bf91` before commit; the commit
adding this record contains that source.
