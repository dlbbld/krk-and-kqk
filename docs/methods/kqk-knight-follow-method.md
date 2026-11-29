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

1. Build a valid quarter cage, then bring the queen to knight distance from
   Black's king.
2. Follow Black's king with queen moves to knight distance until Black is confined to
   two neighbouring edge squares.
3. Bring our king to support the mate, then mate.

## Definitions

### Distances and squares

**Square guarded by our king.** A square next to our king, including
diagonally.

**Square attacked by Black's king.** A square next to Black's king, including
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

**Valid quarter cage.** A quarter cage in which the queen is neither
diagonally next to its corner nor a knight's move from its corner.

**Note:** With the queen a knight's move from its corner, the quarter cage
consists of two times three or three times two squares. With Black's king in
its corner and Black to move, Black has no legal move. With the queen
diagonally next to its corner, the quarter cage consists of two times two
squares, and Black's king in its corner is in check. The rules therefore
require a valid quarter cage.

### Finishing squares and cages

**Queen cage lock squares.** Each corner has two, listed in the table.

**Support mating square.** The square two diagonal steps from the quarter cage
corner.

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

## How to follow the instructions

Each rule begins with a bold heading that describes its purpose. The heading
adds no instruction.

Rule numbers identify the phase and the rule within it: **1.1** is the first
rule of phase one. **0.1** is the rule of phase zero.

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

**Scope of the move guarantees.** From every legal starting position, first
check the entry condition of phase zero. A guarantee about a rule applies only when the
instructions actually lead you to check that rule in that position. This
covers every permitted White choice and every legal Black reply. To test
a proposed counterexample, show how the method reaches both the board
position and the rule being checked.

Whenever you enter a phase or resume at a specified rule, one pass through
the applicable rules supplies a move. When you reach a rule whose condition
holds, it supplies at least one move. An instruction marked (*) allows
exactly one move when it applies. These guarantees add no check for the player.

**Exit state** describes the position in which a phase is left: after Black's
reply to the phase's last White move, or immediately after that White move if
it gives checkmate. A phase that can end the game
says so in its exit state. It adds no check for the player.

## Playing instructions

### Phase zero: corner mate

**Enter if:** Black's king is in a corner, our king guards the square
diagonally next to that corner, and the queen can move to that square.

**Exit state:** checkmate.
- **0.1 Corner mate.** * Move the queen to the square diagonally next to the
  corner of Black's king. This is mate.

### Phase one: build a valid quarter cage

**Enter if:** there is no valid quarter cage.

**Exit state:** a valid quarter cage, or checkmate by 1.2.
- **1.1 Build a valid quarter cage.** If a queen move to a square guarded by
  our king or a square not attacked by Black's king can build a valid quarter
  cage, play it - Then after any Black move, proceed to phase two.
- **1.2 Reach the edge.** If the queen is off the edge, move it to any edge
  square that Black's king does not attack, including a corner. If this move
  gives checkmate, the game is over. After any Black reply, proceed to phase
  two if there is a valid quarter cage. Otherwise, continue with 1.1.
- **1.3 Go to a corner.** If the queen is not in a corner, move it to any
  free corner not attacked by Black's king - Then after any Black move,
  continue with 1.1.
- **1.4 Go to another corner.** Move the queen to any other free corner not
  attacked by Black's king - Then after any Black move, continue with 1.1.

**Note:** Rules 1.3 and 1.4 are played at most once in total. After either
rule, 1.1 builds a valid quarter cage on our next move.

### Phase two: establish knight distance

**Enter if:** there is no target cage and the queen is not at knight distance.

**Exit state:** a valid quarter cage in which the queen is at knight distance
after Black's move, or in which the queen's last move went to knight distance.
Either 2.1 or 2.2 can already have built the target cage. In that case, skip
phase three and proceed to phase four.
- **2.1 Move to knight distance.** If you can move the queen to a square at
  knight distance, keeping a valid quarter cage with the same quarter cage
  corner, play it - Then after any Black move, proceed to phase three.
- **2.2 Move to an adjacent rank or file.** Move the queen to a square on a
  rank next to Black's king's rank or on a file next to Black's king's file.
  The queen may move along such a rank or file if she is already on it.
  Choose a square guarded by our king or not attacked by Black's king,
  keeping a valid quarter cage with the same quarter cage corner.
  After any Black move, if the queen is at knight
  distance, proceed to phase three. Otherwise, continue with 2.1.

### Phase three: follow at knight distance until the target cage is reached

**Enter if:** there is no target cage.

**Exit state:** the target cage.
- **3.1 Corner finish.** * If Black's king is in a corner, move the queen to a queen cage lock square of that corner - Then after any Black move, continue with 4.1.

**Note:** In positions reached here, the queen can reach exactly one of the two
queen cage lock squares, and this move creates the target cage.
- **3.2 Invert from edge rank.** * If the queen stands on either edge rank
  (1 or 8) and is at knight distance, move the queen along its file to knight
  distance from Black's king - Then after any Black move, continue with 3.1.
- **3.3 Invert from edge file.** * If the queen stands on either edge file
  (the a-file or the h-file) and is at knight distance, move the queen along its rank to knight
  distance from Black's king - Then after any Black move, continue with 3.1.
- **3.4 Follow.** If you can move the queen to a square at knight distance,
  keeping a valid quarter cage with the same quarter cage corner, play it
  (also if the queen is already at knight distance). Immediately after moving
  the queen, check whether there is a target cage. If so, continue with 4.1
  after Black's reply. Otherwise, continue with 3.1 after Black's reply.
- **3.5 Keep the queen in place.** Move our king to any square outside the valid quarter cage - Then
  after any Black move, continue with 3.1.

### Phase four: mate

**Enter this phase whenever you reach it.**

**Exit state:** checkmate.

Use the support mating square and mating square of the target cage.
- **4.1 Mate.** * If our king is on the support mating square, move the queen
  to the mating square. This is mate.
- **4.2 Approach along a rank or file.** * If our king shares the support
  mating square's rank or file, move our king one square along that line
  towards the support mating square.
- **4.3 Walk around the queen.** * If our king is on the edge of the board
  and diagonally next to our queen, move our king one square straight off
  that edge.
- **4.4 Approach diagonally.** * Move our king one square diagonally, closer
  to both the support mating square's rank and its file.

After each king move and Black's reply, continue with 4.1.

## Explanations

### Phase zero: corner mate

With Black's king in a corner, a queen on the square diagonally next to it
gives check and covers the two other squares next to the corner. Guarded by
our king, it cannot be taken, so the move is mate.

The phase comes first, so it is also played when a valid quarter cage or a
target cage already exists. It applies to **192** of the legal starting
positions. Phases go forward only: if the shape arises later in a game, the
rules of the current phase are played.

### Phase one: build a valid quarter cage

**Information:** This phase takes at most three White moves.

The queen's rank and file make the walls. Any valid quarter cage will do; if
none can be built immediately, the edge and corner moves prepare one.

Black's reply to 1.2 can itself complete a valid quarter cage. With White Kb1/Qd7
against Kc3, 1.2 permits Qh3+; after Kb4 the queen's rank and file form a
valid quarter cage. 1.2's continuation then proceeds to phase two.

A valid quarter cage describes geometry, independently of whose turn it is or whether
the queen is guarded. 1.1 and 2.2 state their safety conditions explicitly.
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

A block with the queen diagonally next to its corner is not a valid quarter
cage either. It has four squares, and the queen stands next to the corner
square. The opening mate (0.1) and the final mate (4.1) both send the queen
to the square diagonally next to the mating corner.

### Phase two: establish knight distance

**Information:** This phase takes at most three White moves.

Phase three follows Black's king from knight distance, so the queen is
brought there first. If the queen can move to knight distance at once, 2.1
plays that move. Otherwise 2.2 moves it to a rank or file next to that of
Black's king, and after Black's reply the queen is at knight distance or 2.1
or 2.2 applies again. 2.2 is played at most twice in a game.

2.2 gives a choice of two to five moves. None of them has to be compared with
the others; the size of the valid quarter cage plays no part.

With Black's king in a corner, the queen is never at knight distance in a
valid quarter cage, so 2.2 applies until Black's king has left the corner.

For example, with our king on a1, our queen on g1 and Black's king on h8,
**Qg6** would reach knight distance but stalemate Black. Under 2.2 the queen
may stay on the g-file with **Qg2, Qg3, Qg4 or Qg5**, or move to the seventh
rank with **Qa7**. Of these moves, **Qg5** builds the target cage.

A target cage already present skips phases two and three and enters phase
four. A move of 2.1 can itself establish the target cage; proceeding to phase
three then leads on to phase four.

### Phase three: follow at knight distance until the target cage is reached

After following the method into a phase-three position with Black's king in a corner,
the queen is one move from exactly one of that corner's two queen cage lock squares.
3.1 moves it there, establishing the target cage. With Black's king on h8, Qe6 moves
to e7; in the corresponding file-oriented position, Qf5 moves to g5.
This guarantee concerns positions reached by the method, rather than
arbitrary positions with Black's king in a corner.

A queen on either of the corner's two knight-distance squares would leave only one
unattacked square in the block. Such a block is not a valid quarter cage.

Otherwise, restore knight distance whenever Black steps out of it. 3.2/3.3
apply when the queen is on an edge and Black's king is already at knight
distance. Its destination away from the edge is unique. The queen may move more than
one square: with Qa4 against Kb6, play Qc4. This inversion always shrinks the
valid quarter cage: from an edge, the interior spans seven files or seven ranks. Moving
away from the edge shortens that span while the other wall stays where it is.

3.4 moves the queen to a square at knight distance. It restores knight
distance when Black has stepped out of it, and it moves the queen to another
square at knight distance when the queen already stands at knight distance.
The move keeps a valid quarter cage with the same quarter cage corner and
can establish the target cage. A move from knight distance to knight distance
can enlarge the valid quarter cage. If 3.4 offers two moves, one may establish
the target cage while the other continues phase three; either may be chosen.

When play reaches 3.5, the queen is already at knight distance. Our king
prevents the diagonal follow because it either occupies the queen's intended square
or would lie elsewhere in the resulting quarter cage, including on a wall.
The queen stays in place for this turn. Our king can take any permitted step
outside the current valid quarter cage. After any Black reply, the queen can continue on a
different square.

### Phase four: mate

The target cage holds Black's king on two neighbouring edge squares. Our queen stays on
the queen cage lock square while our king approaches the support mating square.
A diagonal step closes both the rank and file differences. Once one matches,
the king follows the shared line. When our king is on the edge diagonally
next to our queen, the queen occupies the square on the diagonal approach.
The straight step in 4.3 takes our king around her.

On the support mating square, our king guards the mating square. Moving the
queen there checkmates against either of Black's two remaining squares.
Rule 4.1 gives the mating square directly.

## Details and examples

### Phase one: preparing to build a quarter cage

White king e6, queen e2, Black king f8.

```text
1. Qe1 Ke8 2. Qa1 Kd8 3. Qa7
```

No queen move builds a valid quarter cage initially. Qe1 reaches the edge.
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

#### The queen diagonally next to the corner

With Black's king on a8, a queen on b7 makes a four-square block, which is not
a valid quarter cage. Guarded by our king, the queen on b7 mates. In a starting
position such as Kb6 and Qc7 against Ka8, phase zero plays **Qb7#**. The rules
of phases one and two never move the queen to that square.

### Phase two: establishing knight distance

With our king a1, queen b1 and Black d4, 2.1 permits **Qb3 or Qc2**. Both
squares are at knight distance from d4 and keep the valid quarter cage with
corner h8.

With our king a1, queen d1 and Black g7, the queen cannot move to knight
distance. 2.2 permits **Qd6, Qf1 or Qf3**: d6 is on the rank next to Black's
king, f1 and f3 are on the file next to it.

```text
1. Qf3 Kh8 2. Qg4 Kh7 3. Qg5
```

After 1...Kh8 the queen is not at knight distance and cannot move to it, so
2.2 applies again and permits Qb7, Qg2, Qg3 or Qg4. After 2...Kh7, 2.1 supplies
Qg5, which also establishes the target cage.

An edge-file preparation can lead to both 2.2 and 3.5 in
one game. With White Ke7/Qf7 against Kc6, the queen reaches the h-file on
move 1 and builds a valid quarter cage on move 2. On move 3, Qb3 puts the queen on
the file next to Black’s a-file. After ...Ka5 the queen is at knight
distance, so play proceeds to following. On move 6, Qe6 would leave our king
on the e-file wall of the proposed quarter cage. Under 3.5 the queen stays on d5 and our king
plays Ke6. After ...Kb8 the queen follows with Qd7.

```text
1. Qh5 Kb6 2. Qd1 Ka6 3. Qb3 Ka5 4. Qc4 Kb6 5. Qd5 Kc7
6. Ke6 Kb8 7. Qd7 Ka8 8. Kd6 Kb8 9. Kc6 Ka8 10. Qb7#
```

### Phase three: following until the target cage is reached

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
h8. Rule 3.4 gives **Qa4**. Both a4 and d3 are at knight distance from c5,
but Qd3 crosses the black king’s file and changes the quarter cage corner to a8.
The edge inversions in 3.2 and 3.3 have their own conditions.

Allowing corner changes during ordinary following would permit repetition.
For example, **1.Qd3 Kb6 2.Qd5 Kc7 3.Qb5 Kd6 4.Qc4 Ke5 5.Qd3 Kf4
6.Qh3 Ke5 7.Qf3 Kd4 8.Qb3 Kc5** restores the starting position with White
to move in the same phase.

#### Following can enlarge the quarter cage

Follow can enlarge the valid quarter cage. With our king a1, queen b2 and Black d1, 3.4
requires **Qc3**: the valid quarter cage grows from 14 to 18 squares.

#### Choosing a king step

With our king d1, queen f2 and Black d3, phase three permits **Kc1 or Ke1**
under 3.5: both stay outside the valid quarter cage.

With our king c3, queen g4 and Black e5, 3.5 permits **Kb2, Kc2, Kd2, Kb3 or
Kd3**. Kb2 moves our king farther from Black's king, but is still permitted. The
valid quarter cage's fourth-rank wall excludes Kb4 and Kc4; Kd4 is also next
to Black.

### Phase four: mate

#### Approaching the support mating square

With our king e8, queen d7 and Black a8, the target cage is ready.
The support mating square is c6. Our king is on the edge diagonally next
to our queen, so 4.3 supplies **Ke7**. From there 4.4 supplies **Kd6**.

With our king h5, queen e7 and Black h8, the support mating square is f6.
Our king is on the edge but the queen is several squares away. Rule 4.4
supplies **Kg6**, one step closer to both the f-file and the sixth rank.

With our king d6, queen d7 and Black a8, 4.2 supplies **Kc6** along the shared
rank. Our king is then on the support mating square, and 4.1 follows.

#### The mating square

With our king c3, queen b4 and Black a2, our king has reached the support
mating square. 4.1 supplies **Qb2#**. Other available mates are outside 4.1.

### A complete game

White king f2, queen g2, Black king c4.

[FEN "8/8/8/8/2k5/8/5KQ1/8 w - - 0 1"].

```text
1. Qh3 Kd4 2. Qf3 Kc4 3. Qe3 Kd5
4. Qf4 Ke6 5. Qg5 Kf7 6. Qh6 Ke8
7. Qf6 Kd7 8. Qe5 Kc6 9. Qd4 Kb5
10. Qc3 Ka4 11. Qb2 Ka5 12. Qb3 Ka6
13. Qb4 Ka7 14. Qb5 Ka8 15. Ke3 Ka7
16. Kd4 Ka8 17. Kc5 Ka7 18. Kc6 Ka8
19. Qb7#
```

The queen builds a valid quarter cage with Qh3, then 2.1 moves it to knight
distance with Qf3. Phase three follows Black's king from move 3. Qb5
establishes the target cage; our king then reaches c6 and 4.1 finishes with
Qb7#.
