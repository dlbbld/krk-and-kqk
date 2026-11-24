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
runtime source identity `438ea4a5d5efde1e`. With `KF_SKIP` unset the build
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

## A move to an adjacent rank or file instead of the shrink

Daniel's next proposal on 2026-11-24: the shrink is only there to let the
queen establish knight distance on the following move, so replace it. If the
queen is not at knight distance and cannot establish it, move the queen to a
rank or file adjacent to Black's king, keeping a valid quarter cage. This
spares the player the count of cage squares.

Read here as: a queen move to a square whose rank is next to Black's king's
rank or whose file is next to Black's king's file, keeping a valid quarter
cage with the same quarter cage corner, to a square guarded by our king or
not attacked by Black's king. Every such move is permitted. Two placements:

- **G, as phase two.** One move, entered as in reading D.
- **H, in phase three.** No phase two. The rule stands after 3.5 and before
  the king waiting move and applies when the queen is not at knight distance.
  As in reading E, rule 3.1 gets the condition that the queen can move to a
  queen cage lock square.

| | Adopted | G | H |
| --- | ---: | ---: | ---: |
| Guaranteed to mate, of 144,508 starts | 144,508 | 127,352 | 144,508 |
| Longest game, White moves | 31 | no bound | 31 |
| Mean of each start's longest game | 14.048 | | 14.359 |
| Starts that get shorter | | | 10,088 |
| Starts that get longer | | | 28,696 |
| Most uses of the rule in one game | 1 | 1 | 2 |
| Best permitted move: longest game | 24 | | 24 |
| Best permitted move: mean | 10.224 | | 10.153 |

H always mates. G does not: 17,156 starts reach one of 744 positions with
no instructed move. Those are exactly the starts that use the rule twice
in H.

**Where G fails.** White Ka1, Qb1 against Black Kg8, White to move, cage
corner h8.

| Move | White | Black |
| --- | --- | --- |
| 1 | Qf1 (to the f-file, next to Black's g-file) | Kh8 |

Black's king is in the corner. Rule 3.1 asks for the queen cage lock square
e7 or g5, and the queen on f1 reaches neither. The one move of phase two is
spent. In H the rule applies again: 2. Qg1 or 2. Qg2, and after 2...Kh7
3. Qg5 reaches the lock square.

**Daniel's example.** White Kh2, Qa3 against Black Kg7, White to move, after
1. Qa3 Kg7 from White Kh2, Qa8 against Black Kf7. G and H permit Qa6 and Qd6
(rank 6) and Qf3 (f-file). The adopted method permits only Qd6.

In H the rule offers two, three or four moves. It is played in 7,416
positions: 4,936 with Black's king off the corners and 2,480 with Black's
king in a corner and no lock square in reach. After the move and Black's
reply the next move is always a queen move: restore 39,776 times, follow
6,808, corner finish 4,928, an inversion 256, and the rule itself again
2,512 times, each time after Black has stepped into a corner. A king
waiting move never follows. The counts are of move-and-reply pairs.

## A diagonal move first

Daniel's question on 2026-11-24, for the one-move phase two entered only when
the queen is not at knight distance and cannot move to it (the entry of
readings D and G): among the moves to an adjacent rank or file, does a
diagonal queen move always tighten the cage more than a move along a rank or
file? And if a diagonal move is taken whenever there is one, is the queen on
White's next move at knight distance or able to move to it?

Read here as **reading I**: as G, and if one or more of the permitted moves
is a diagonal queen move, only the diagonal moves are permitted. Since this
experiment was started, rules 3.4 Restore and 3.5 Follow have been merged
into 3.4 Follow; the counts below name the two cases separately.

11,136 positions meet the entry condition and have such a move: 4,936 with
Black's king off the corners and 6,200 with Black's king in a corner, where
the queen is never at knight distance.

**A diagonal move does not always tighten more.** 10,168 positions have both
a diagonal move and a move along a rank or file; 16 have only diagonal moves
and 952 only moves along a rank or file. Cage sizes are counted as the method
counts them, with the walls and the queen's square.

| Among the 10,168 positions with both kinds | Positions |
| --- | ---: |
| Every diagonal move gives a smaller cage than every other move | 1,984 |
| The smallest diagonal cage is smaller than the smallest other cage | 3,360 |
| The two are equal | 1,304 |
| A move along a rank or file gives the smaller cage | 5,504 |

White Ka1, Qb1 against Black Kg4, White to move, cage corner h8.

| Queen move | Kind | Reaches | Cage squares |
| --- | --- | --- | ---: |
| Qd3 | diagonal | rank 3, next to Black's rank 4 | 30 |
| Qf1 | along rank 1 | f-file, next to Black's g-file | 24 |
| Qb3 | along the b-file | rank 3, next to Black's rank 4 | 42 |

A diagonal move can also move one wall away from Black's king: with White
Ka1, Qc1 against Black Kh4, Qa3 reaches rank 3 and gives up two files. 6,176
of the diagonal moves are of that kind.

**The next move.** After the diagonal-first move and Black's reply, by pair
of move and reply:

| White's next move | Pairs |
| --- | ---: |
| Move the queen to knight distance (not at knight distance) | 20,088 |
| Follow (already at knight distance) | 3,128 |
| Corner finish | 1,968 |
| Reach the support mating square | 1,880 |
| Black is mated by the move | 88 |
| No instructed move | 768 |

With Black's king off the corners after the reply, the answer is yes without
exception: the queen is at knight distance or can move to it, and a king
waiting move never follows. That already holds for every move to an adjacent
rank or file (reading G); the diagonal preference is not needed for it.

The 768 failures are all the same case: Black steps into a corner and the
queen reaches neither queen cage lock square. Diagonal first lowers the
count from 2,512 pairs (G) to 768 but does not remove it.

White Ka1, Qd1 against Black Kg7, White to move, cage corner h8.

| Move | White | Black |
| --- | --- | --- |
| 1 | Qf3 (diagonal, to the f-file, next to Black's g-file) | Kh8 |

Rule 3.1 asks for e7 or g5, and the queen on f3 reaches neither. The move
along the d-file, 1. Qd6, would have reached e7 after 1...Kh8.

| All 144,508 starts | Adopted | G | I |
| --- | ---: | ---: | ---: |
| Guaranteed to mate | 144,508 | 127,352 | 133,348 |
| Not guaranteed | 0 | 17,156 | 11,160 |

Two further counts over the 11,136 positions. Every position has at least
one move to an adjacent rank or file that cannot fail in this way; 1,784
positions have at least one that can. A move that gives the smallest cage
among the moves to an adjacent rank or file never fails in this way; a
diagonal move is such a move in 4,680 of the 10,184 positions that have a
diagonal move. The whole method was not measured with that selection.

Reading H permits every move to an adjacent rank or file and always mates,
so the same placement with diagonal first also always mates, in at most 31
White moves: it only removes choices.

## A repeating phase two

Daniel's next question on 2026-11-24: let phase two repeat. As long as the
queen can move to a rank or file adjacent to Black's king, keeping a valid
quarter cage with the same corner, do so, without looking for the smallest
cage; leave the phase only then. Is the queen then always at knight distance
or able to move to it?

Two readings were measured. In both, every move to an adjacent rank or file
is permitted, as in reading G, and the phase is never entered again once
left.

- **J, with the entry condition of readings D and G.** Phase two is played
  again on every turn on which the queen is not at knight distance and
  cannot move to it. It is left as soon as the queen is at knight distance
  or can move to it.
- **K, without a condition on knight distance.** Phase two is played on
  every turn on which the queen stands on no rank or file adjacent to
  Black's king and can move to one.

| All 144,508 starts | Adopted | J | K |
| --- | ---: | ---: | ---: |
| Guaranteed to mate | 144,508 | 144,508 | 58,924 |
| Longest game, White moves | 31 | 31 | no bound |
| Mean of each start's longest game | 14.048 | 14.394 | |
| Starts that get shorter | | 10,088 | |
| Starts that get longer | | 33,016 | |
| Most phase-two moves in one game | 1 | 2 | no bound |

**J always mates, with no other rule changed.** Rule 3.1 keeps its wording:
in every position where it applies, the queen reaches exactly one lock
square. By the most phase-two moves a start can see in one game: none for
94,836 starts, one for 29,404 and two for 20,268. The phase is played in
11,136 positions and offers between one and six moves.

Where phase two is left after a move and Black's reply, by position:

| White's first move after phase two | J | K |
| --- | ---: | ---: |
| Move the queen to knight distance | 16,736 | 18,720 |
| Follow, the queen already at knight distance | 3,336 | 7,864 |
| King waiting move, the queen at knight distance | 0 | 560 |
| Inversion from an edge | 192 | 1,344 |
| Corner finish | 0 | 1,472 |
| Phase four | 448 | 832 |
| No instructed move | 0 | 0 |

So the answer to the question is yes in both readings: where the phase is
left, the queen is at knight distance or can move to it, or the corner
finish or phase four applies.

The case that failed as a one-move phase two is now covered. White Ka1, Qd1
against Black Kg7, White to move, cage corner h8.

| Move | White | Black |
| --- | --- | --- |
| 1 | Qf3 (to the f-file, next to Black's g-file) | Kh8 |
| 2 | Qg4 (to the g-file, next to Black's h-file) | Kh7 |
| 3 | Qg5 (3.4, knight distance) | |

At move 2 the queen is not at knight distance and cannot move to it, so
phase two is played again; Qg2, Qg3 and Qb7 are also permitted.

**K does not always mate.** The difficulty is not where the phase is left
but that it need not be left: 85,584 starts are not guaranteed. White Ka1,
Qc1 against Black Ke4, White to move, cage corner h8.

| Move | White | Black |
| --- | --- | --- |
| 1 | Qa3 (to rank 3, next to Black's rank 4) | Kd5 |
| 2 | Qc1 (to the c-file, next to Black's d-file) | Ke4 |

The position after move 2 is the starting one. At move 1 the queen could
have moved to knight distance with Qc3; K permits that move but does not
require it.

J differs from reading H only in where the rule stands. H has it in phase
three and needs the added condition on 3.1; J keeps it as phase two and
needs no other change. No start is shorter in J than in H and 4,496 are
longer (mean 14.394 against 14.359). In J, 6,200 of the 11,136 positions
have Black's king in a corner, where the queen is never at knight distance;
there phase two is played before the corner finish.

## Daniel's draft of the new phases

Dictated by Daniel on 2026-11-24 as the direction for the instructions. It is
a draft under discussion; nothing is adopted.

- **Phase one, build a valid quarter cage.** Enter if there is no valid
  quarter cage. Rule 1.1 is renamed "Build a valid quarter cage". The mate
  that 1.1 can give is to be looked at.
- **Phase two, establish knight distance.** Enter if there is a valid
  quarter cage and the queen is not at knight distance. Exit state: a valid
  quarter cage with the queen at knight distance, reached by the queen's
  move or by Black's.
  - 2.1: if the queen can move to knight distance, keeping a valid quarter
    cage with the same corner, play it; then phase three.
  - 2.2: move the queen to a rank or file adjacent to Black's king, keeping
    a valid quarter cage with the same corner; then 2.1.
- **Phase three, reach the target cage,** unchanged in its rules.

Move for move this is reading J: J leaves phase two when the queen can move
to knight distance and 3.4 then plays that move; the draft plays it as 2.1.
The measured figures of J therefore apply: every start mates, in at most 31
White moves, mean 14.394. Three points of the draft were filled in from J:

- 2.2 moves the queen to a square guarded by our king or not attacked by
  Black's king, as 1.1 and the present 2.1 do. Without that, White Ka1, Qd1
  against Black Kg4 permits 1. Qf3, and Black takes the queen.
- After 2.2 and Black's reply, the queen can already be at knight distance
  (3,528 positions). Play then proceeds to phase three, so that 3.2 and 3.3
  are checked before 3.4. This is the second half of the drafted exit state.
- 2.1 proceeds to phase three, not to a named rule. The entry condition of
  phase three is then checked, and a target cage made by 2.1 leads on to
  phase four without more words in 2.1. That happens in 4,304 of the 47,048
  positions where 2.1 applies.

**Checkmate inside phase two.** 2.1 never mates: a queen at knight distance
gives no check. 2.2 mates in 120 positions, all of one kind: Black's king in
a corner, the queen moves to the square diagonally next to it, guarded by
our king. White Kc1, Qb4 against Black Ka1: 1. Qb2 mate; Qb5 to Qb8 are also
permitted.

**Checkmate by 1.1.** The same kind of move is the only way 1.1 mates. 72
starts have such a move, none of them reached from another position by the
method. The quarter cage built there has the corner square as its only
interior square.

**A target cage already on the board.** With Black's king in a corner and
the queen on a queen cage lock square, the queen is not at knight distance,
so the drafted entry sends 448 starts into phase two, and 2.2 moves the queen
off the lock square. White Ka1, Qe2 against Black Kh1 is one. **Reading L**
is J with the entry "and there is no target cage" added:

| All 144,508 starts | Adopted | J | L |
| --- | ---: | ---: | ---: |
| Guaranteed to mate | 144,508 | 144,508 | 144,508 |
| Longest game, White moves | 31 | 31 | 31 |
| Mean of each start's longest game | 14.048 | 14.394 | 14.386 |
| Positions where 2.2 is played | | 11,136 | 10,688 |

520 starts are shorter in L than in J and none is longer.

On 2026-11-25 Daniel agreed to the three points filled in from J and L: the
safe square in 2.2, phase three after 2.2 when the queen is already at
knight distance, and no phase two while a target cage is on the board.
Adoption into the instructions and the controller has not been started.

## The mate by 1.1 and by phase two

Daniel's question on 2026-11-25: a cage of one square that mates is an odd
thing to build. Would a rule "if you can mate in one, play it" be better, and
would the player then have to look for a mate again after 1.2 and after 1.3?

**Mates by 1.1 occur only on the first move of a game.** No position reached
by a move of the method has a mating 1.1 move; all 72 are starts. A look for
mate after 1.2 or 1.3 would never find one.

**Correction, 2026-11-25.** This paragraph first said the same of phase two.
That was wrong, as Codex showed in
[its follow-up](knight-follow-opening-mate-scope-2026-11-25.md). In reading
L, White Kc1, Qf1 against Black Ka2 has no mate in one, and the permitted
line 1. Qb5 Ka1 2. Qb2 ends in a phase-two mate. The count behind the claim
looked only for positions that are not starts, but every legal position is a
start, and a position reached during a game is the same entry in the graph.
As starts, 120 positions have a mating 2.1 move in the adopted method and 96
a mating phase-two move in reading L; some of them are also reached later.
Reading O, which excludes the two-by-two block, has no later mate.

**Reading M** is L with one more exclusion in the definition: a block with
the queen diagonally next to its corner, which has the corner as its only
interior square, is not a valid quarter cage. **Reading N** is the adopted
method with the same exclusion. Neither 1.1 nor phase two can then mate.

| All 144,508 starts | Adopted | N | L | M |
| --- | ---: | ---: | ---: | ---: |
| Guaranteed to mate | 144,508 | 144,500 | 144,508 | 144,500 |
| Longest game, White moves | 31 | 31 | 31 | 31 |
| Starts with a longer longest game | | 176 | | 0 |

Eight starts lose the guarantee, two for each corner. White Kc1, Qc2 against
Black Ka1, White to move: the mating 1. Qb2 was the only move of 1.1. Without
it 1.2 applies, and one of its moves is 1. Qh2, stalemate. The other seven
are of the same form. So the mate cannot be removed by the definition alone;
1.2 would need a condition against stalemate.

`worst.py` counts a stalemating move as a mate and reports these eight
starts as guaranteed. The figures of this section are the values the program
writes into the graph. By those values the results of the other readings
stand: no start of the adopted graph or of A, B, C, D, E, H, J and L lacks a
guaranteed mate.

## A first rule for the two-by-two mate

Daniel's proposal on 2026-11-25: make the mate explicit. Phase one begins
with a rule of its own: if you can build a two-by-two quarter cage, do it,
and the game is finished.

Read here as: Black's king is in a corner and the queen can move to the
square diagonally next to it, a square guarded by our king. Counted with its
walls and the queen's square the block is two by two. The move is always
mate. The present rules of phase one follow it.

- **Reading O.** L with this first rule, and the two-by-two block is not a
  valid quarter cage, as in reading M. Only the new rule can play that move.
- **Reading P.** L with this first rule; the two-by-two block stays a valid
  quarter cage.

| All 144,508 starts | Adopted | L | O | P |
| --- | ---: | ---: | ---: | ---: |
| Guaranteed to mate | 144,508 | 144,508 | 144,508 | 144,508 |
| Longest game, White moves | 31 | 31 | 31 | 31 |
| Mean of each start's longest game | 14.048 | 14.386 | 14.385 | 14.385 |
| Starts mated by the new first rule | | | 72 | 72 |
| Starts where phase two can mate | 120 | 96 | 0 | 96 |

The new rule applies in the 72 starts where 1.1 can mate today, and only on
the first move of a game. In 64 of them other building moves are permitted
today; there the longest game falls to one move. The eight starts that failed
in reading M are mated by the new rule. No start is longer than in L.

In O neither the building rule nor phase two can give mate, so their
continuations and exit states need no mention of it. In the 96 starts where
phase two could mate, the longest game is the same as in L. In P phase two
can still mate by accident in those 96 starts.

In the experiment build the new rule carries the label of 1.1.

## Reproduction

In [knight-follow-skip-shrink-2026-11-24](knight-follow-skip-shrink-2026-11-24):

- `experiment-switch.patch` on commit `70a9ac13`. `KF_SKIP=1` reading A,
  `2` reading B, `3` reading C, `4` no phase two, `5` reading D, `6`
  reading E, `7` reading G, `8` reading H, `9` reading I, `10` reading J, `11` reading K, `12`
  reading L, `13` reading M, `14` reading N, `15` reading O,
  `16` reading P.
  In G to L the adjacent-line move carries the label of 2.1. Export with
  `KF_SKIP=<n> kqk_daniel --knight-follow graph`.
- `stuck.py <graph>`: positions with no instructed move and the shortest
  repeating line.
- `diag.py <graph of reading G>`: the counts of the section on the diagonal
  move, read from the graph of reading G.
- `exits.py <graph>`: the positions where a repeating phase two is left and
  the most phase-two moves in one game. The last count is not meaningful for
  a graph with repeating lines, as for reading K.
- `shrinks.py <graph>`: the most shrink moves in one game and the positions
  where the shrink is played.
- `worst.py` and `cross.py` from
  [knight-follow-crossing-2026-11-24](knight-follow-crossing-2026-11-24)
  give the guaranteed mates, longest games, means and the starts that get
  shorter or longer.
