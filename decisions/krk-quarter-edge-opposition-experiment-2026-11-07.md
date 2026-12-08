# KRK quarter-board with an edge-opposition finish: experiment — 2026-11-07

**Code removed, 2026-12-07.** The experiment's code and its command-line selector were removed from the controller; they are kept in [release 0.8.0](https://github.com/dlbbld/krk-and-kqk/tree/0.8.0).

**Experiment, not adopted.** Daniel proposed a finish that uses the quarter
cage and king opposition. His game, rank play, White Kc4, Rc5 v Black Kd6,
White to move:

| Move | White | Black |
| --- | --- | --- |
| 1 | Kd4 | Kd7 |
| 2 | Kd5 | Ke7 |
| 3 | Rc6 | Kd7 |
| 4 | Kc5 | Kd8 |
| 5 | Kd6 | Ke8 |
| 6 | Ke6 | Kd8 |
| 7 | Rc5 | Ke8 |
| 8 | Rc8# | |

Side lines: 6...Kf8 7.Kf6 Ke8 8.Rd6 Kf8 9.Rd8#; 7...Kg8 8.Kg6 Kf8 9.Re6 Kg8
10.Re8#; 8...Kh8 9.Rc8#.

## Rules as implemented

`src/krk/quarter_edge_opposition.rs`, run with
`krk_daniel --quarter-edge-opposition`. The quarter-board method is played
until, at the start of an ordinary turn, Black's king stands on the edge rank
of the quarter cage with the rook on the third rank from that edge (rank play:
Black on the 8th, rook on the 6th). From then on, White to move, first
applicable:

- **E.1 Mate.** A rook move that mates.
- **E.2 Cut.** Our king is on the 6th rank and Black's king is one file nearer
  the rook than our king: the rook moves along its rank to the file next to
  Black's king on the rook's side; if it already stands there, one square down
  its file.
- **E.3 Opposition.** Our king steps towards the square two ranks below
  Black's king.

These rules play every White move of the game above from move 5, and all side
lines; moves 1–4 are the quarter-board rules 3.3, 3.2, 3.2(2) and 3.3.

## Results

All 175,168 legal starts, every permitted choice and Black reply.
`KRK_EO` selects the labelled diagnostic entry conditions.

| Version | Starts that always mate | Longest | Mean |
| --- | ---: | ---: | ---: |
| As read | 1,272 | (fails) | |
| N: start only with our king at most one step from the opposition square | 8,628 | (fails) | |
| C: do not start with Black's king in the corner | 8,440 | (fails) | |
| **N+C** | **175,168** | **36** | **25.004** |
| Quarter-board method unchanged | 175,168 | 36 | 25.038 |

**Gap N.** If the pattern starts while our king is far away, Black's king
steps off the edge rank and no rule applies.

**Gap C.** File play, White Kd1, Rc2 v Black Ka1 (reached after 1.2 or 2.2):
E.3 plays 1.Kc1, stalemate. Rank play this is White Kh5, Rg6 v Black Kh8:
1.Kh6 is stalemate.

With N+C the pattern is reached rarely: following one longest line from each
start, 504 starts finish with E.1 and almost all others with phase five,
because phase three usually shrinks the cage to one line first.

Measured with source identity `b442a23d1f3fafb8` before commit; the commit
adding this record contains that source.

## Follow-up: phase three never shrinks to one rank or file (switch T)

Daniel's intention: the cage is no longer shrunk to one rank or one file;
the pattern finishes instead. Starts that already are one-line cages keep
phases four and five for now. Switch T removes from 3.1 every shrink that
leaves one rank or file, and from 3.2 the king shrink target whose
restoring rook step would do so (3.3 and 3.4 follow the remaining target).

| Variant | Starts that always mate |
| --- | ---: |
| T | 1,272 |
| T+N | 7,936 |
| T+C | 8,096 |
| T+N+C | 8,176 |

No version mates from every start. The failures are loops in a cage two
lines deep. Rank play, White Ka6, Rb6 v Black Kc7, White to move: the only
allowed target is b7, which Black attacks, so 3.3 plays 1.Ka7; 1...Kc8
2.Ka6 (3.3 again) Kc7, and so on. Black shuttles between the 7th and 8th
ranks next to the rook; our king cannot pass the rook, and the pattern does
not start because our king is not near the opposition square c6.

Measured with source identity `b442a23d1f3fafb8` before commit; the commit adding this
section contains that source.

## Follow-up: in a cage two lines deep, only the target on the rook's line (R)

Daniel's proposal: once Black has only two ranks, only the king shrink target
on the rook's rank is used, not the one on the rook's file (file play the
same with files). His game, rank play, White Ka6, Rb6 v Black Kc8, White to
move: 1.Kb5 Kd8 2.Kc6 Kc8 3.Rb5 Kd8 4.Re5 Kc8 5.Re8#, with 2...Ke8 3.Kd6
and the king following Black along the 6th rank to Rb8#.

Letters (`KRK_EO`, diagnostic, combined with T):

- R: Daniel's rule. In a cage two lines deep only the target on the rook's
  barrier line; the king steps onto it and the rook stays (no 3.2(2)).
- A (his 1.Kb5): 3.4 steps towards that target, walking round the rook over
  squares next to it and not next to Black's king.
- S (his 2.Kc6): no 3.1 rook shrink in a cage two lines deep.
- O (his 3.Rb5 and 4.Re5): kings in opposition without mate, the rook waits
  one square down its file; Black one file beyond our king, the rook moves
  along its rank to the file beyond Black.
- B: when Black leaves the edge rank, phase three resumes.
- Q: in a cage two lines by two lines, the quarter-board method unchanged.

| Variant | Starts that always mate | Longest | Mean |
| --- | ---: | ---: | ---: |
| T+R+N+C | 8,192 | (fails) | |
| T+R+A+O+N+C | 7,832 | (fails) | |
| T+R+A+O+B+N+C | 7,952 | (fails) | |
| T+R+A+O+B+C+S (replays Daniel's game) | 7,888 | (fails) | |
| T+R+A+O+B+N+C+S | 7,968 | (fails) | |
| T+R+A+O+B+N+C+Q | 175,168 | 36 | 25.100 |

R alone barely helps. With A, S and O Daniel's game and its side lines replay
exactly (without N, since our king starts two squares from c6), but the
method loops. Rank play, White Kb5, Ra6 v Black Kb7, White to move: the
target b6 is guarded by Black, so 3.3 plays 1.Ka5 Kc7 2.Kb5 Kb7 and so on.
The 2×2 corner loops the same way: White Kf5, Rf6 v Black Kg7: 1.Kg5 Kh7
2.Kf5 Kg7.

T+R+A+O+B+N+C+Q mates from every start (python-chess confirms the graph:
176,760 states, 2,608,352 moves, every Black reply present), but it does not
play Daniel's game (after 1.Kb5 Kd8 phase three plays 2.Rc6, 3.1), and it
almost never reaches the pattern: following one longest line per start,
174,592 starts end with 5.R1 or 5.F1 and 144 with E.1. O is not needed
there. Dropping R, A, B, N, C or Q makes it fail.

Measured on the source of commit 183afc1. The build identity
(`b442a23d1f3fafb8`) does not include the experiment modules, so it does not
identify this experiment's source.
