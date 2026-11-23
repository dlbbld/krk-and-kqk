# The KQK Knight Follow method

We play White's king and queen against Black's king, with White to move
in any legal position.

The KQK Knight Follow method gives concrete instructions for choosing White's
moves, including the mating manoeuvres. We assume that the halfmove clock
is zero in the starting position. Following the instructions leads to
checkmate within 50 White moves, whichever permitted moves White chooses
and however Black replies.

The instructions are written in detail to minimize ambiguity. Their length
gives little indication of how difficult the individual steps are to play.
In my informal judgment, the steps are generally straightforward for an
average club player.

Text introduced by **Note** provides explanation outside the playing
instructions.

## Plan of play

This plan is an informal overview; the playing instructions follow under
Playing instructions.

1. Build a valid quarter cage, then make it as small as possible in one move,
   if it can be made smaller.
2. Follow Black's king with queen moves to knight distance until Black is confined to
   two neighbouring edge squares.
3. Bring our king to support the mate, then mate.

## Definitions

### Distances and squares

**Square guarded by our king.** A square next to our king, including
diagonally.

**Free corner.** An unoccupied board corner.

**Knight distance.** Our queen is at knight distance from Black's king when
a knight on our queen's square would attack Black's king.

### Quarter cages

**Quarter cage.** Consider the rectangular blocks of board squares whose
opposite corners are the queen's square and a board corner, including both.
We call such a block a quarter cage when Black's king occupies a square of
the block that is not on the queen's rank or file and our king is outside the
whole block. The block's board corner is the quarter cage's corner.

**Valid quarter cage.** A quarter cage in which the queen is not a knight's
move from its corner.

**Invalid quarter cage.** A quarter cage in which the queen is a knight's
move from its corner.

**Note:** An invalid quarter cage consists of two times three or three times
two squares. With Black's king in its corner and Black to move, Black has no
legal move. The ordinary building and
shrinking rules therefore require a valid quarter cage.

**Quarter cage size.** The number of squares in the quarter cage. A
smaller quarter cage has fewer squares.

**One-rank quarter cage.** A valid quarter cage whose squares are contained
on exactly two ranks.

**One-file quarter cage.** A valid quarter cage whose squares are contained
on exactly two files.

**One-line quarter cage.** A one-rank quarter cage or a one-file quarter cage.

### Finishing squares and cages

**Queen cage lock squares.** Each corner has two, listed in the table.

**Queen cage lock square of a one-line quarter cage.** For a one-rank quarter cage,
the queen cage lock square of its quarter cage corner on the queen's rank. For a
one-file quarter cage, the queen cage lock square of its quarter cage corner on
the queen's file.

**Support mating square.** The square in the table row of the one-line quarter cage's
queen cage lock square.

**Note:** It is two diagonal steps from the quarter cage corner, and the same
square for both queen cage lock squares of that corner.

**Mating square.** The square diagonally next to the quarter cage corner.

| Quarter cage corner | Queen cage lock square | Support mating square | Mating square |
| --- | --- | --- | --- |
| a8 | d7 | c6 | b7 |
| a8 | b5 | c6 | b7 |
| h8 | e7 | f6 | g7 |
| h8 | g5 | f6 | g7 |
| a1 | d2 | c3 | b2 |
| a1 | b4 | c3 | b2 |
| h1 | e2 | f3 | g2 |
| h1 | g4 | f3 | g2 |

**Target cage.** A valid quarter cage with our queen on a queen cage lock square of
its quarter cage corner.

### Edges

**King-free edge line.** One of the four outer lines - rank 1, rank 8, the
a-file or the h-file - with neither king standing on it. Each line includes
its two corner squares.

**Note:** A king elsewhere on the other edge line through a corner does not
affect whether the chosen line is king-free.

## How to follow the instructions

Each rule begins with a bold heading that describes its purpose. The heading
adds no instruction.

Rule numbers identify the phase and the rule within it: **1.1** is the first
rule of phase one.

Start with the first phase. Enter it only if its entry condition holds;
otherwise proceed to the next phase. Whenever you proceed to a phase,
including when a rule tells you to do so, check its entry condition. If it
does not hold, proceed to the next phase and apply the same check.

**Note:** Phases go forward only. Once you leave or skip a phase, the
instructions never lead you back to it.

When an instruction refers you to a rule, resume checking at the rule you
are referred to, without rechecking the phase's entry condition. This applies
both within the current phase and when a rule in the current phase refers
you to a rule in a later phase. From there, check the rules in order and use
the first one that supplies a candidate.

On entering a phase, check its rules in order and use the first one that
supplies a candidate. If it supplies several candidates, any may be chosen.

The instructions guarantee that a rule whose condition holds supplies at
least one move. They also guarantee that, whenever you enter a phase or
resume checking at the rule you are referred to, one pass through the
applicable rules supplies a move.

An instruction marked (*) allows exactly one move when it applies. This
applies to positions reached by following the method and adds no check
for the player.

**Exit state** describes the position in which a phase is left: after Black's
reply to the phase's last White move, or immediately after that White move if
it delivers the phase's prescribed checkmate. A phase that can end the game
says so in its exit state. It adds no check for the player.

## Playing instructions

### Phase one: build a quarter cage

**Enter if:** there is no quarter cage or there is an invalid quarter cage.

**Exit state:** a valid quarter cage, or checkmate.
- **1.1 Build a quarter cage.** If a queen move to a square guarded by our
  king or a square not attacked by Black's king can build a valid quarter
  cage, play it - Then if this move produces mate, we are finished. Otherwise,
  after any Black move, proceed to phase two.
- **1.2 Reach a king-free edge line.** If the queen is neither in a corner nor
  on a king-free edge line, move it to any king-free edge line, to a square
  not attacked by Black's king, including a corner - Then after Black's move,
  if there is a valid quarter cage, proceed to phase two. Otherwise,
  continue with 1.1.
- **1.3 Reach a corner.** Move the
  queen to any free corner not attacked by Black's king - Then after any Black
  move, continue with 1.1.

### Phase two: shrink the quarter cage as much as possible

**Enter if:** there is a valid quarter cage and a queen move to a square guarded
by our king or a square not attacked by Black's king can make a smaller valid quarter
cage with the same quarter cage corner.

**Exit state:** a smaller valid quarter cage, or checkmate.
- **2.1 Shrink as much as possible.** Move the queen along its rank, file or
  diagonal to a square guarded by our king or a square not attacked by Black's king
  to make the smallest valid quarter cage available with the same quarter cage corner -
  Then if this move produces mate, we are finished. Otherwise, after any
  Black move, proceed to phase three.

### Phase three: reach the target cage

**Enter if:** there is no target cage.

**Exit state:** the target cage.
- **3.1 Corner finish.** * If Black's king is in a corner, move the queen to a queen cage lock square of that corner - Then after any Black move, continue with 4.1.

**Note:** In positions reached here, the queen can reach exactly one of the two
queen cage lock squares, and this move creates the target cage.
- **3.2 Invert from edge rank.** * If the queen stands on an edge rank and
  the queen is at knight distance, move the queen along its file to knight
  distance from Black's king - Then after any Black move, continue with 3.1.
- **3.3 Invert from edge file.** * If the queen stands on an edge file and
  the queen is at knight distance, move the queen along its rank to knight
  distance from Black's king - Then after any Black move, continue with 3.1.
- **3.4 Restore knight distance.** If the queen is not at knight distance and
  you can move it to a square at knight distance, keeping a valid quarter cage
  with the same quarter cage corner, play it - Then if after White's move there is a target
  cage, after any Black move, continue with 4.1. Otherwise, after any Black
  move, continue with 3.1.
- **3.5 Follow.** * If the queen is at knight distance and you can move it to
  another square at knight distance, keeping a valid quarter cage with the same
  quarter cage corner, play it - Then if after White's move there is a target cage, after any
  Black move, continue with 4.1. Otherwise, after any Black move, continue with
  3.1.
- **3.6 King waiting move.** Move our king to any square outside the valid quarter cage - Then
  after any Black move, continue with 3.1.

### Phase four: mate

**Enter if:** the target cage is present.

**Exit state:** checkmate.

Use the support mating square and mating square of the target cage.
- **4.1 Reach the support mating square.** * If our king is not on the support
  mating square, move it one square, staying outside the valid quarter cage.

  - If our king shares the support mating square's rank or file, step along
    that line towards it.
  - Otherwise, step diagonally towards the support mating square. If that step
    would enter the valid quarter cage, take a straight step towards the
    support mating square along a rank or file, staying outside the valid
    quarter cage.

  Then after any Black move, continue with 4.1.
- **4.2 Mate.** * Move the queen to the mating square. This is mate.

## Explanations

### Phase one: build a quarter cage

**Information:** This phase takes at most three White moves.

The queen's rank and file make the walls. Any valid quarter cage will do; if
none can be built immediately, the edge and corner moves prepare one.

Black's reply to 1.2 can itself complete a valid quarter cage. With White Kb1/Qd7
against Kc3, 1.2 permits Qh3+; after Kb4 the queen's rank and file form a
valid quarter cage. 1.2's continuation then proceeds to phase two.

A valid quarter cage describes geometry, independently of whose turn it is or whether
the queen is guarded. 1.1 and 2.1 state their safety conditions explicitly.
The knight-distance moves are not attacked by Black's king, and the prescribed
target-cage moves also keep the queen safe. Any valid quarter cage formed after 1.2 has
at least 16 squares: its queen remains on an edge, so it is never a
knight's move from the block's corner.

Our king stays outside the valid quarter cage because standing on a wall can block the
queen's control and let Black through. Our king must also stay off the
wall ends on the board edges.

A block with the queen a knight's move from its corner is not a valid quarter
cage. Such a block has six squares and leaves only the corner square unattacked.
With Black's king in the corner, it has no legal move. On the neighbouring edge square,
Black's king is in check and can only move into the corner.

### Phase two: shrink the quarter cage as much as possible

This phase makes at most one White move. Keep the valid quarter cage's corner and choose
its smallest available size, including any tied diagonal queen move. If no
smaller valid quarter cage is available, skip the phase. After Black replies, proceed to
phase three; never return to shrinking.

The queen need not finish at knight distance. Phase three's rule 3.4
can restore it; if Black reaches a corner, Corner finish creates the
target cage. After phase two has been played or skipped, a target cage already
present skips phase three and enters phase four. Phase two still comes first:
with White Kb6/Qd7 against Ka8 the target cage is on the board, and 2.1's
Qb7 mates at once.

### Phase three: reach the target cage

After following the method into a phase-three position with Black's king in a corner,
the queen is one move from exactly one of that corner's two queen cage lock squares.
3.1 moves it there, establishing the target cage. With Black's king on h8, Qe6 moves
to e7; in the corresponding file-oriented position, Qf5 moves to g5.
This guarantee concerns positions reached by the method, rather than
arbitrary positions with Black's king in a corner.

A queen on either of the corner's two knight-distance squares would leave only one
unattacked square in the block. Such a block is an invalid quarter cage.

Otherwise, restore knight distance whenever Black steps out of it. 3.2/3.3
apply when the queen is on an edge and Black's king is already at knight
distance. Its destination away from the edge is unique. The queen may move more than
one square: with Qa4 against Kb6, play Qc4. This inversion always shrinks the
valid quarter cage: from an edge, the interior spans seven files or seven ranks. Moving
away from the edge shortens that span while the other wall stays where it is.

3.4 restores knight distance; 3.5 moves the queen to another square at
knight distance. Both keep a valid quarter cage with the same quarter cage corner, and both
can establish the target cage. Following under 3.5 can enlarge the valid
quarter cage. If 3.4 offers two moves, one may establish the target cage while
the other continues phase three; either may be chosen.

Our king waits while a permitted queen move is available. Otherwise move it to
any square outside the valid quarter cage, staying off its walls. In positions
reached by the method, every such king step lets the queen move again after any
Black reply. There is no need to compare distances to Black.

### Phase four: mate

The target cage holds Black's king on two neighbouring edge squares. Our queen stays on
the queen cage lock square while our king approaches the support mating square.
A diagonal step closes both the rank and file differences. Once one matches,
the king follows the shared line. If a wall of the valid quarter cage blocks
the diagonal, the straight step takes our king around it.

On the support mating square, our king guards the mating square. Moving the
queen there checkmates against either of Black's two remaining squares.
There is no search among mating moves: 4.2 names the destination directly.

## Details and examples

### Phase one: preparing to build a quarter cage

White king e6, queen e2, Black king f8.

```text
1. Qe1 Ke8 2. Qa1 Kd8 3. Qa7
```

No queen move builds a valid quarter cage initially. Qe1 reaches a king-free edge line;
Qa1 reaches a corner. Qa7 then builds the valid quarter cage. At each turn, try 1.1
before making the next preparation move.

#### The queen a knight's move from the corner

For the a8 corner, these blocks have six squares and are not valid quarter cages:

| Black king | Queen |
| --- | --- |
| a8 | b6 |
| a8 | c7 |
| a7 | b6 |
| b8 | c7 |

Use the same pictures at the other corners, rotated or reflected.
A four-square block is a valid quarter cage: the queen on b7 is not a knight's move from
a8. With Black's king on a8 and the queen on b7,
guarded by our king outside the valid quarter cage, it is checkmate. In a
starting position such as Kb6 and Qc7 against Ka8, 1.1 therefore permits Qb7#;
no preparatory rule reaches such a mate later.

### Phase two: one maximum shrink

With our king a1, queen b1 and Black d4, 2.1 permits **Qb3 or Qc2**. Both
create a valid quarter cage of 42 squares, the smallest available with the
same quarter cage corner.

With our king a1, queen b1 and Black g7, 2.1 permits **Qf5**. After
**1. Qf5 Kh8**, neither a one-line quarter cage nor knight distance is present.
Phase three's 3.1 supplies **2. Qg5**, creating the target cage. Moving instead
to f7 or g6 would leave the queen a knight's move from the corner and stalemate
Black, so those destinations do not create valid quarter cages.

### Phase three: reaching the target cage

#### Moving from an edge

White king f1, queen a2, Black king c3. 3.3 requires **Qe2**.
It reaches knight distance inside the board by a move along the
queen's rank.
Qd5 also reaches knight distance while keeping a valid quarter cage, but
the inversion takes priority.

A move away from the edge is not always available after Black's reply. With our
king a1, queen b1 and Black e2, phase two permits **1. Qc1 Kf2**.
3.4 then requires **2. Qd1**, restoring knight distance along the edge.

#### Finishing when Black enters a corner

White king e5, queen d3, Black king b2. After **1. Qc4 Ka1**, 3.1 requires
**2. Qb4**, building the target cage. Qb3 and Qc2 would restore knight
distance, but each puts the queen a knight's move from the corner: there is
no valid quarter cage, and Black is stalemated.

The same corner pictures, reflected around the board:

| Black's corner | Queen positions leaving only one unattacked square |
| --- | --- |
| a1 | b3, c2 |
| a8 | b6, c7 |
| h1 | f2, g3 |
| h8 | f7, g6 |

#### Restoring knight distance can also establish the target cage

White king a1, queen c4, Black king a7; White to move, already in phase three.
3.4 permits **Qb5 or Qc6**. Qb5 establishes the target cage a7/a8 and completes
phase three. Qc6 keeps a valid quarter cage but continues phase
three, with Black's only reply being Kb8. 3.1 applies only when Black's king is in a corner.

#### Choosing a following square that keeps the quarter cage corner

With White Kd2 and Qb3 against Black Kc5 in phase three, the quarter cage corner is
h8. Rule 3.5 gives **Qa4**. Both a4 and d3 are at knight distance from c5,
but Qd3 crosses the black king’s file and changes the quarter cage corner to a8.
The edge inversions in 3.2 and 3.3 have their own conditions.

Allowing corner changes during ordinary following would permit repetition.
For example, **1.Qd3 Kb6 2.Qd5 Kc7 3.Qb5 Kd6 4.Qc4 Ke5 5.Qd3 Kf4
6.Qh3 Ke5 7.Qf3 Kd4 8.Qb3 Kc5** restores the starting position with White
to move in the same phase.

#### Following can enlarge the quarter cage

Follow can enlarge the valid quarter cage. With our king a1, queen b2 and Black d1, 3.5
requires **Qc3**: the valid quarter cage grows from 14 to 18 squares.

#### Choosing a king step

With our king d1, queen f2 and Black d3, phase three permits **Kc1 or Ke1**
under 3.6: both stay outside the valid quarter cage.

With our king c3, queen g4 and Black e5, 3.6 permits **Kb2, Kc2, Kd2, Kb3 or
Kd3**. Kb2 moves our king farther from Black's king, but is still permitted. The
valid quarter cage's fourth-rank wall excludes Kb4 and Kc4; Kd4 is also next
to Black.

### Phase four: mate

#### Approaching the support mating square

With our king e8, queen d7 and Black a8, the target cage is ready.
The support mating square is c6. The diagonal Kd7 enters the wall of the
valid quarter cage, so 4.1 supplies **Ke7**. From there the king can step
diagonally to d6.

With our king d6, queen d7 and Black a8, 4.1 supplies **Kc6** along the shared
rank. Our king is then on the support mating square, and 4.2 follows.

#### The mating square

With our king c3, queen b4 and Black a2, our king has reached the support
mating square. 4.2 supplies **Qb2#**. Other available mates are outside 4.2.

### A complete game

White king f2, queen g2, Black king c4.

[FEN "8/8/8/8/2k5/8/5KQ1/8 w - - 0 1"].

```text
1. Qh3 Kd4 2. Qe3+ Kd5 3. Qf4 Ke6
4. Qg5 Kf7 5. Qh6 Ke8 6. Qf6 Kd7
7. Qe5 Kd8 8. Qe6 Kc7 9. Qd5 Kc8
10. Qd6 Kb7 11. Qc5 Kb8 12. Qc6 Ka7
13. Qb5 Ka8 14. Ke3 Ka7 15. Kd4 Ka8
16. Kc5 Ka7 17. Kc6 Ka8 18. Qb7#
```

The queen builds a valid quarter cage with Qh3, then 2.1 shrinks it with Qe3. Phase three
continues with the existing queen-following instructions. Qb5 establishes the
target cage; our king then reaches c6 and 4.2 finishes with Qb7#.
