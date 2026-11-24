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
runtime source identity `4334af79337bf56e`. With `KF_SKIP` unset the build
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

## Reproduction

In [knight-follow-skip-shrink-2026-11-24](knight-follow-skip-shrink-2026-11-24):

- `experiment-switch.patch` on commit `70a9ac13`. `KF_SKIP=1` reading A,
  `2` reading B, `3` reading C, `4` no phase two. Export with
  `KF_SKIP=<n> kqk_daniel --knight-follow graph`.
- `stuck.py <graph>`: positions with no instructed move and the shortest
  repeating line.
- `worst.py` and `cross.py` from
  [knight-follow-crossing-2026-11-24](knight-follow-crossing-2026-11-24)
  give the guaranteed mates, longest games, means and the starts that get
  shorter or longer.
