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

## Follow-up: queen to knight distance at the edge (2.R5)

Daniel asked to build in a queen move: with Black on an edge line, the queen
moves to knight distance from Black, so that the next move shrinks the cage.
His example: White Kb3/Qe4 against Ka5, 1.Qc4 (knight distance from a5).

Added as 2.R5, after tightening and before the king approach: with Black on an
edge file or the far edge rank, a queen move to a square at knight distance from
Black that keeps the cage and leaves Black a move. The rules now play 1.Qc4
there. Switch N removes it (and reproduces the earlier numbers). Further
labelled variants: K tries 2.R5 before the check; X uses 2.R5 only with Black on
the line next to the queen's line; Y only with our king at knight distance from
Black or in opposition.

| Variant | Opposition check only (P) | All shrinking checks |
| --- | ---: | ---: |
| without 2.R5 (N) | 31,568 | 38,244 |
| with 2.R5 | 17,304 | 22,748 |
| 2.R5 before the check (K) | 12,480 | 16,036 |
| 2.R5 only with Black on the next line (X) | 17,040 | 22,396 |
| 2.R5 only with our king placed (Y) | 20,048 | 38,244 |

Starts that always mate, of 144,508. With 2.R5 the check and the knight move
undo each other: White Kb5/Qc6 against Ka7, Qa6+ Kb8, Qc6 Ka7, and so on. With
X the queen shuttles between knight squares and our king never comes: White
Kc3/Qh2 against Ke1, Qc2 Kf1, Qh2 Ke1. With Y the rule never changes the
result of the all-checks version. No variant always mates.

## Follow-up: king waiting move (2.R6) and the corner knight squares

Daniel's answer to the loop White Kb5/Qc6 against Ka7: with Black on an edge
file (rank play), on the rank next to the queen's rank, and the queen at knight
distance on its rank, White to move makes a king waiting move. On the king
target our king steps one square along its rank towards Black (Ka5);
otherwise it steps towards the target. Black must go back (Kb8), and the queen
tightens (Qd7). The queen never goes to a knight's move from the corner.

Added as 2.R6, tried first in phase two (switch V turns it off). The queen
knight move 2.R5 now also excludes squares a knight's move from a corner with
Black in or next to it (switch Q allows them). The rules now play 1.Ka5 Kb8
2.Qd7 from Kb5/Qc6 against Ka7.

| Variant | Opposition check only (P) | All shrinking checks |
| --- | ---: | ---: |
| with 2.R5 and 2.R6 | 17,368 | 22,820 |
| the same, corner squares allowed (Q) | 17,368 | 22,820 |
| R: 2.R5 only with Black on an edge file | 6,600 | 45,708 |
| R with the adopted rules as fallback (RF) | 9,680 | 47,932 |

Without R the queen still shuttles between knight squares with Black on the
edge rank beyond the queen's rank, and our king never comes: White Kc3/Qc2
against Kf1, Qh2 Ke1, Qc2 Kf1. R (proposed, not agreed) uses 2.R5 only with
Black on an edge file across the queen's rank, as in Daniel's examples. With
all checks and R there are no loops; the 1,944 states without a move are the
gap described above (White Ka1/Qa2 against Kb4). With the opposition check
only, Black keeps stepping away from the opposition (White Kf6/Qg4 against
Kh7: Kf7 Kh6, Kf6 Kh7).

## Follow-up 2026-11-03: the two knight conditions, and checks near a corner

Daniel fixed the queen knight move (rank play; file play mirrored): it applies
only with Black on the a-file or h-file. He added the inversion, as in the
knight approach method: with the queen on the a-file or h-file and Black at
knight distance from it, the queen moves along its rank inwards to the square
at knight distance from Black on the other side. Rank play, White Ka1/Qa2
against Kb4: Qc2.

Implemented: 2.R5 only with Black on an edge file (switch A restores the
earlier any-edge reading); 2.R7 Inversion after 2.R5 (switch J turns it off).

| Variant | Opposition check only (P) | All shrinking checks |
| --- | ---: | ---: |
| 2.R5 on the edge file, no inversion (J) | 6,600 | 45,708 |
| with the inversion | 6,264 | 47,060 |
| G: and no check from a corner's knight square (proposed) | 6,264 | **144,508** |

Starts that always mate, of 144,508. With the inversion and all checks there
are no loops; every failure is in a corner: a check drives Black into the
corner and leaves the queen a knight's move from it. Rank play, White Kh4/Qe3
against Kh2: Qf2+ Kh1, and the king approach Kg3 is stalemate. In other corner
positions White has no move, e.g. rank play, White Kh4/Qg3 against Kh1.

**Proposed, not agreed:** switch G applies Daniel's "never a knight's move from
the corner" to the check as well: no check from a square a knight's move from
a corner with Black in or next to that corner. With it, the all-checks version
mates from every start under every permitted choice and reply, with no loops;
longest line 34 White moves (from White Ka1/Qh3 against Kc2), mean 12.75. The
opposition-only version still loops (Black steps away from the opposition).

**Agreed 2026-11-03.** Daniel accepted the correction: the check, too, never
goes to a square a knight's move from a corner with Black in or next to that
corner. It is now part of the experiment's rule 2.R1 (switch H restores the
earlier check). Rechecked: all 144,508 starts mate under every permitted choice
and reply; longest line 34 White moves; mean longest line 12.75. The method
remains an experiment, not adopted.

## Follow-up 2026-11-03: queen along the rank (2.R8, switch S)

Daniel's new experimental rule (rank play; file play mirrored), after the
inversion and before the king approach, with Black on the rank next to the
queen's rank. Compare files only. Case 1: Black's king between our king and
the queen, or on our king's file: the queen moves along its rank towards Black
to the nearest square not next to Black (White Kb1/Qh2 against Kd3: Qf2).
Case 2, otherwise: the queen moves to the other side of Black's king, to the
nearest square there not next to Black (White Kb1/Qa2 against Ke3: Qg2). No
move if the queen is already there.

| Variant | Starts that always mate | Longest line | Mean |
| --- | ---: | ---: | ---: |
| without 2.R8 (current) | 144,508 | 34 | 12.75 |
| S: both cases | 62,580 | (loops) | |
| SU: case 1 only | 144,508 | 33 | 12.95 |
| SZ: case 2 only | 144,508 | 31 | 12.93 |

With both cases the queen alternates between them and our king never comes.
File play, White Ke5/Qg2 against Kh5: Qg3 Kh6 (case 1), Qg8 Kh5 (case 2),
Qg7 Kh4 (case 1), Qg2 Kh5 (case 2), and so on. Each case alone mates from every
start. Not decided; the current rules stay without 2.R8.

**Decided 2026-11-03: case 2 only.** Daniel chose case 2. 2.R8 is now "Queen
to the other side" and part of the experiment's rules (switch M turns it off,
B adds case 1 back, D keeps only case 1). Rechecked: all 144,508 starts mate
under every permitted choice and reply; longest line 31 White moves (from
White Ka1/Qd1 against Kc5); mean longest line 12.93. Still an experiment, not
adopted.
