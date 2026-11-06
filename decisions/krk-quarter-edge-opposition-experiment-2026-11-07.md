# KRK quarter-board with an edge-opposition finish: experiment — 2026-11-07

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
