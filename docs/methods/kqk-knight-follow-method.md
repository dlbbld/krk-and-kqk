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
- **0.1 Corner mate.** * Move the queen to that guarded square diagonally
  next to Black's king. This is mate.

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
- **3.1 Corner finish.** * If Black's king is in a corner, move the queen to the reachable queen cage lock square of that corner - Then after any Black move, continue with 4.1.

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
  and diagonally next to our queen, move our king one square orthogonally off
  that edge.
- **4.4 Approach diagonally.** * Move our king one square diagonally, closer
  to both the support mating square's rank and its file.

After each king move and Black's reply, continue with 4.1.

## Explanations

For the geometric argument and worked games, see the
[island book](illustrated/kqk-knight-follow-method-book.html) and
[illustrated companion](illustrated/kqk-knight-follow.md).

### Phase zero: corner mate

At the start, a guarded queen move diagonally next to the cornered king takes
priority even if the target cage already exists.

### Phase one: build a valid quarter cage

This phase takes at most three White moves.

A block with the queen a knight's move from its corner is excluded. For
example, place our king on h8 and queen on c2. With Black's king on a1 and
Black to move, it is stalemate. Move Black's king to b1 in the same diagram
and it is in check with two legal replies, **Ka1** and **Kxc2**. The queen
covers the same squares in both positions, but on b1 Black can capture her.

A single queen move can sometimes build the valid quarter cage and reach
knight distance from Black's king. If you spot such a move, you can do both at once.
Rule 1.1 also permits a move that builds a valid quarter cage without reaching
knight distance. Black's reply can itself complete a valid quarter cage after 1.2. With our
king on b1 and queen on d7 against Black's king on c3, **1.Qh3+ Kb4** brings
play to phase two.

### Phase two: establish knight distance

This phase takes at most three White moves, of which at most two use 2.2.

With our king on a1 and queen on g1 against Black's king on h8, **Qg6**
would stalemate. The queen is already on a file next to Black's file.
Rule 2.2 permits **Qg2, Qg3, Qg4, Qg5** on that file and **Qa7** on
the adjacent rank. Of those five choices, **Qg5** builds the target cage.

### Phase three: follow at knight distance until the target cage is reached

With our king on f1 and queen on a2 against Black's king on c3, both **Qe2**
and **Qd5** would reach knight distance. Rule 3.3 takes priority and plays the
inversion **Qe2**.

When 3.4 does offer two moves, their continuations can differ. Start with
our king on a1 and queen on a4 against Black's king on b6. Rule 3.3 gives
**1.Qc4**. After **1...Ka7**, resume at 3.1. Rule 3.4 now offers two moves:
**2.Qb5** builds the target cage, while **2.Qc6** keeps play in phase three.

When 3.5 is reached, the queen is already at knight distance. Our king either
occupies the intended diagonal follow square or would stand elsewhere in
the resulting quarter cage, including on a wall. The queen stays in place
while our king takes a permitted step outside the current valid quarter cage.

### Phase four: mate

With our king on e8 and queen on d7 against Black's king on a8, the queen
occupies the diagonal step towards the support mating square c6. Rule 4.3
plays **Ke7**. By comparison, with our king on h5 and queen on e7 against
Black's king on h8, the diagonal towards f6 is clear. Rule 4.4 plays **Kg6**.

### Verification and scope

The opening corner mate applies to **192** legal starting positions.
The [verification methodology](../verification-methodology.md) describes
the checks on move choices and continuations.
