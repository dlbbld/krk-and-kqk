# Knight Follow experiment: crossing Black's file or rank when the cage shrinks

Asked by Daniel in chat on 2026-11-24. The adopted method lets the queen
cross the file or rank of Black's king, and so change the cage corner, only
by the inversion from an edge (3.2 and 3.3). His question: what happens if a
restore (3.4) or a follow (3.5) may also cross, from any square, whenever
the move keeps a valid quarter cage and the cage gets smaller? Does the
method still always mate, and what is the longest game?

Reviewer: Claude, 2026-11-24. This is an **experiment**; no instruction and
no controller is changed. It is not an independent instruction-first review
and does not count towards the two independent AI reviews of the publication
gate.

## What was changed in the experiment

In 3.4 and 3.5 the queen may also move to a square at knight distance on
another side of Black's king, if the valid quarter cage after the move is
smaller than the one before it. Rules 3.1, 3.2, 3.3 and 3.6 and their order
are unchanged. Two readings were measured:

- **Allowed.** The crossing moves are added to the moves 3.4 and 3.5 permit
  now. White may choose any of them.
- **Required.** When a crossing move exists, only crossing moves are
  permitted.

"Smaller" was measured in squares and, separately, as files plus ranks. Both
measures give the same figures in the table.

Patched build of commit `f17b3a26` with the environment switches
`KF_SUPPORT=1` and `KF_CROSS`, runtime source identity `cc96ba56c9472715`.
With `KF_CROSS` unset the build reproduces the adopted graph of commit
`9e03d172` exactly apart from its source line.

## Result

Every legal start with White to move and the halfmove clock at zero. The
longest game counts every permitted White move and every legal Black reply.

| | Adopted | Crossing allowed | Crossing required |
| --- | ---: | ---: | ---: |
| Legal starts | 144,508 | 144,508 | 144,508 |
| Guaranteed to mate | 144,508 | 144,508 | 144,508 |
| Longest game, White moves | 31 | 39 | 32 |
| Mean of each start's longest game | 14.05 | 17.02 | 14.91 |
| Starts that get shorter | | 784 | 18,672 |
| Starts that get longer | | 80,988 | 57,516 |

The method still always mates in both readings. It gets longer in both.

A second count takes, at each turn, White's best permitted move instead of
every permitted move. It shows what the extra moves could give a player who
chooses well; the method's guarantee does not rest on it.

| White chooses its best permitted move | Adopted | Crossing allowed | Crossing required |
| --- | ---: | ---: | ---: |
| Longest game, White moves | 24 | 22 | 29 |
| Mean | 10.22 | 9.98 | 11.28 |

So a crossing is sometimes the better move and often the worse one, and the
condition "the cage gets smaller" does not tell the two apart.

## Example

White Ka1, Qc2 against Black Kd4, White to move. The queen is at knight
distance, the cage corner is h8, the cage has 42 squares.

| Move | Cage after the move | Adopted | Crossing allowed | Crossing required |
| --- | --- | ---: | ---: | ---: |
| Qb3, follow with the same corner | corner h8, 42 squares | 20 | 34 | not permitted |
| Qc6, crosses Black's rank | corner h1, 36 squares | not permitted | 29 | 23 |
| Qe2, crosses Black's file | corner a8, 35 squares | not permitted | 32 | 27 |

The figures are the longest game from this position after that move. In the
adopted method this position mates within 20 White moves. With crossing
allowed it can take 34, with crossing required 27.

Positions at the longest game: White Kd1, Qc1 against Black Kf2 with crossing
allowed (39, adopted 28); White Ka1, Qh3 against Black Kc2 with crossing
required (32, adopted 31).

Crossing moves appear in 7,752 of the 176,756 position-and-memory states
when allowed, 8,080 moves in all.

## Reproduction

In [knight-follow-crossing-2026-11-24](knight-follow-crossing-2026-11-24):

- `experiment-switches.patch` on commit `f17b3a26`. `KF_CROSS=1` allowed,
  smaller in squares; `2` allowed, smaller in files plus ranks; `3` and `4`
  the same two measures with crossing required. Export with
  `KF_SUPPORT=1 KF_CROSS=<n> kqk_daniel --knight-follow graph`.
- `worst.py <graph>`: starts guaranteed to mate, longest game and mean.
- `cross.py <adopted graph> <experiment graph>`: both counts, starts shorter
  and longer, and the states with a new move.
- `look.py <graph> <fen> ...`: the longest game after each permitted move in
  a position.
