# Knight Follow experiment: going from 1.1 straight to phase three at knight distance

Asked by Daniel in chat on 2026-11-24, after a game in which he built the
quarter cage with the queen at knight distance and then followed instead of
shrinking. His question: what happens if 1.1 leads directly to phase three
when the queen is at knight distance, either after White's move or after
Black's reply? His expectation: phase two matters because, when the queen
cannot go to knight distance, one shrink lets it do so.

Reviewer: Claude, 2026-11-24. This is an **experiment**; no instruction and
no controller is changed. It is not an independent instruction-first review
and does not count towards the two independent AI reviews of the publication
gate.

## What was changed in the experiment

Only the step from phase one to phase two. The rules of phases one to four
and their order are unchanged. Four readings were measured:

- **A, after White's move.** After 1.1, if the queen is at knight distance
  from Black's king right after the building move, proceed to phase three
  after Black's reply. Otherwise proceed to phase two as now.
- **B, after Black's reply.** After 1.1 and Black's reply, if the queen is at
  knight distance, proceed to phase three. Otherwise proceed to phase two.
- **C, every entry.** As B, and also when phase two would be entered without
  1.1: at a start that already has a valid quarter cage, and when Black steps
  into one after 1.2 or 1.3.
- **No phase two.** Phase two is removed; play always proceeds to phase
  three.

Patched build of commit `70a9ac13` with the environment switch `KF_SKIP`,
runtime source identity `fe4d9966e2640e43`. With `KF_SKIP` unset the build
reproduces the adopted graph (source identity `b3b10fc94a20f447`) exactly
apart from its source line.

## Result

Every legal start with White to move. The longest game counts every
permitted White move and every legal Black reply.

| | Adopted | A | B | C | No phase two |
| --- | ---: | ---: | ---: | ---: | ---: |
| Legal starts | 144,508 | 144,508 | 144,508 | 144,508 | 144,508 |
| Guaranteed to mate | 144,508 | 144,508 | 144,508 | 144,508 | 105,032 |
| Longest game, White moves | 31 | 31 | 31 | 31 | no bound |
| Mean of each start's longest game | 14.048 | 14.063 | 14.077 | 14.078 | |
| Starts that get shorter | | 1,056 | 2,024 | 2,216 | |
| Starts that get longer | | 2,400 | 5,740 | 6,236 | |

Readings A, B and C still always mate, with the same longest game of 31.
Each makes slightly more starts longer than shorter.

A second count takes, at each turn, White's best permitted move instead of
every permitted move. The method's guarantee does not rest on it.

| White chooses its best permitted move | Adopted | A | B | C |
| --- | ---: | ---: | ---: | ---: |
| Longest game, White moves | 24 | 24 | 24 | 24 |
| Mean | 10.224 | 10.214 | 10.212 | 10.207 |

## Why phase two is needed

Without phase two, 39,476 starts are no longer guaranteed to mate. Phase
three has no move that brings a distant queen closer: 3.4 needs a square at
knight distance, and when there is none only 3.6 is left.

**Repeating position.** White Ka2, Qb1 against Black Kh4, White to move.
The quarter cage has corner h8. The queen is not at knight distance and
cannot reach it, so 3.6 moves the king, and the same happens next move.

| Move | White | Black |
| --- | --- | --- |
| 1 | Ka1 (3.6 King waiting move) | Kg4 |
| 2 | Ka2 (3.6 King waiting move) | Kh4 |

The position after move 2 is the starting one. In the adopted method phase
two plays 1. Qg1 here, the smallest cage. After 1...Kh5 the queen reaches
knight distance with 2. Qg3.

**No move at all.** White Ka1, Qb1 against Black Kh8, White to move. Black
is in a corner, so 3.1 asks for a queen cage lock square of h8, e7 or g5.
The queen reaches neither from b1. 2,440 positions have this form. In the
adopted method phase two plays 1. Qf5 first. After 1...Kg7 the queen reaches
knight distance with 2. Qe6.

This confirms the expectation as far as it was tested: the single shrink is
what brings the queen within reach of knight distance. Where the queen is
already at knight distance, the shrink can be left out without losing the
mate.

## The game that raised the question

White Ka2, Qh1 against Black Kc5, White to move, at move 6 of the game.

| Move | White | Black |
| --- | --- | --- |
| 6 | Qe4 (1.1, cage corner a8, queen at knight distance) | Kb6 |
| 7 | Qd5 | Kc7 |

After 6...Kb6 the queen is no longer at knight distance.

| Method | Permitted 7th move | Longest game from move 7 |
| --- | --- | ---: |
| Adopted | Qc4 (2.1, cage of 15 squares) | 9 |
| Reading A | Qc4 or Qd5 (3.4) | 10 |
| Readings B and C | Qc4 (2.1) | 9 |

Only reading A permits the move played.

## Two further readings, for discussion

Daniel's follow-up on 2026-11-24: the core idea is that a move restoring or
following knight distance is always permitted, and the shrink is there for
when no such move exists. Reading A permits 7. Qd5 in the game, but not from
the same position taken as a start, where the adopted phase two applies.
Two readings carry the idea through:

- **D, shrink only when knight distance is out of reach.** Phase two is kept
  as its own phase with one move. Its entry gets one more condition: the
  queen is not at knight distance and cannot move to a square at knight
  distance keeping a valid quarter cage with the same quarter cage corner.
- **E, shrink inside phase three.** There is no phase two. The shrink stands
  in phase three after 3.5 and before the king waiting move. Rule 3.1 then
  needs the condition that the queen can move to a queen cage lock square;
  without it the 1,736 positions with Black's king in a corner and no lock
  square in reach have no move.

| | Adopted | D | E |
| --- | ---: | ---: | ---: |
| Guaranteed to mate, of 144,508 starts | 144,508 | 144,508 | 144,508 |
| Longest game, White moves | 31 | 31 | 29 |
| Mean of each start's longest game | 14.048 | 14.324 | 13.573 |
| Starts that get shorter | | 9,776 | 47,000 |
| Starts that get longer | | 26,400 | 18,784 |
| Most shrink moves in one game | 1 | 1 | 3 |
| Best permitted move: longest game | 24 | 24 | 23 |
| Best permitted move: mean | 10.224 | 10.192 | 10.129 |

From White Ka2, Qe4 against Black Kb6 as a start, D and E permit Qc4 and
Qd5 (3.4); the adopted method and readings A, B and C permit only Qc4 (2.1).

In E the shrink is not a rule used once. By the most shrink moves a start
can see in one game: none for 64,248 starts, one for 44,660, two for 34,200
and three for 1,400. It is played in 7,424 positions: 4,936 with the queen
away from knight distance, 752 with the queen at knight distance and no
square to follow to, where the adopted method makes a king waiting move,
and the 1,736 corner positions above.

## Reproduction

In [knight-follow-skip-shrink-2026-11-24](knight-follow-skip-shrink-2026-11-24):

- `experiment-switch.patch` on commit `70a9ac13`. `KF_SKIP=1` reading A,
  `2` reading B, `3` reading C, `4` no phase two, `5` reading D, `6`
  reading E. Export with
  `KF_SKIP=<n> kqk_daniel --knight-follow graph`.
- `stuck.py <graph>`: positions with no instructed move and the shortest
  repeating line.
- `shrinks.py <graph>`: the most shrink moves in one game and the positions
  where the shrink is played.
- `worst.py` and `cross.py` from
  [knight-follow-crossing-2026-11-24](knight-follow-crossing-2026-11-24)
  give the guaranteed mates, longest games, means and the starts that get
  shorter or longer.
