# KQK half-board: opposition method experiment — 2026-11-02

**Experiment, not adopted.** Daniel asked whether two strategies alone always
mate: (1) whenever the queen can give a check that tightens the cage, give it;
(2) otherwise bring our king into opposition, or to knight distance from Black
when Black is on an edge, so that the queen can check next. He supplied an
example game from White Kb1/Qa1 against Kd2.

## Rules as implemented

`src/kqk/half_opposition.rs`, run with `kqk_daniel --half-opposition`. Phase
one is the adopted phase one. Phase two, rank play (file play mirrored),
checked in order:

1. **Check.** The queen gives a safe check (not next to Black unless our king
   guards the square), stays between the kings, and every Black reply goes to
   the next rank further from the queen's rank.
2. **Tighten the half cage.** The adopted 2.R1, including the knight-distance
   preference.
3. **King approach.** With Black on the rank next to the queen's rank, our
   king steps towards the opposition square (Black's file, on the rank behind
   the queen's rank); with Black on an edge file or the far edge rank, towards
   a square at knight distance from Black on that rank.

Nothing else: a position where no rule applies has no move.

Daniel's example game is legal and every completed line mates. Its White moves
follow these rules except 10.Qf4 (a queen move to knight distance, the adopted
2.R6 idea; the rules play Kg2), 11.Kf2 in the 9...Kf6 line (the rules step
diagonally, Kg2) and 19.Qc6+ (it lets Black step sideways with ...Ka7; the
rules play Qb6+).

## Results

All 144,508 legal starts, every permitted choice and Black reply.

| Variant (`KQK_OPP`) | Starts that always mate | Failing | Cause |
| --- | ---: | ---: | --- |
| Rules above | 38,244 | 106,264 | 1,944 states without a move |
| O: always opposition | 38,244 | 106,264 | the same |
| E: either target anywhere | 37,924 | 106,584 | the same |
| L: looser check (any protected check next to Black) | 2,428 | 142,080 | the same states |
| P: check only with the kings in opposition | 31,568 | 112,940 | 2,976 states without a move, 800 states in loops |
| PF: P plus the adopted rules when none applies | 39,764 | 104,744 | 912 states in loops |
| C: add the adopted 2.R2 crossing | 39,380 | 105,128 | 80 loops, 24 states without a move |
| F: the adopted rules when none of the three applies | 39,380 | 105,128 | 88 loops |

**No move.** Black stands two ranks beyond the queen's rank and every square
where the queen could tighten is next to Black; usually the queen is on an edge
line. No check is available, the queen cannot tighten, and the king approach
has no target because Black is not on the next rank. Example: White Ka1/Qa2
against Kb4 (a3 and b3 are next to Black).

**Loops.** With a fallback, the check still comes first. White Kd2/Qe3 against
Kf1 in file play: Qe1+ Kg2 (forced back), then the queen cannot tighten
(f1, f2 and f3 are next to Black) and crosses back, Qe3, Kf1, Qe1+, and so on.

Measured with source identity `0c110401acef8408` before commit; the commit
adding this record contains that source.

## Follow-up: check only in opposition (switch P)

Daniel clarified that the check with the kings in opposition is intended, and
asked first whether that check alone (with tightening and the king approach)
always mates, and then whether adding checks that shrink the cage without
opposition does. His example of the second kind: White Kb3/Qe4 against Kc5,
1.Qe5+ (Black must go to rank 6).

- **Opposition check only (P).** Switch P keeps rule 1 only when our king is on
  Black's file two ranks behind Black. It does not always mate (table above).
  Black steps away from the opposition and our king follows, for ever: White
  Ke2/Qf5 against Kg3 in file play, Ke3 Kg2, Ke2 Kg3, and so on. At an edge it
  also stops: from Daniel's position the rules play 1.Kc3 Kb5 2.Kb3 Ka5, and
  White Kb3/Qe4 against Ka5 has no move (our king is already at knight
  distance; no opposition check, and no square tightens).
- **With the shrinking checks added.** This is the rule 1 measured above
  (default): it plays 1.Qe5+ or 1.Qc4+ in Daniel's position. It does not
  always mate either: the checks themselves take the queen to the edge line and
  into the gap described above. 1.Qe5+ Kb6 2.Kb4 Ka6 3.Qa5+ Kb7, and White
  Kb4/Qa5 against Kb7 has no move; 1.Qe5+ Kc6 2.Kc4 Kb6 3.Qb5+ Kc7 4.Qa6 Kb8,
  and Kc4/Qa6 against Kb8 has no move.

Measured on the commit that adds this section (`KQK_OPP=P` and `KQK_OPP=PF`).
