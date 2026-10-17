# The KQK quarter-board method — development draft

2026-10-17. **Development draft.** These are the instructions for a method
that does not require our king and queen to be connected. R4 keeps support
for the same queen shrink target.

The complete method was tested on 2026-10-17: from every legal start, under
every permitted choice and Black reply, it mates within 36 White moves, and
one pass through each phase's rules always supplies a move. The controller in
`src/kqk/quarter.rs` implements every phase. See the
[complete verification](../../decisions/kqk-quarter-complete.md). Human
practice and independent instruction-only review are still pending.

## The words

**King distance.** The larger of the file difference and the rank difference.

**Cage.** Consider the rectangular blocks of board squares whose opposite
corners are the queen's square and a board corner, including both.

In a legal position, we call such a block a **cage** when Black's king
occupies a square of the block that is not on the queen's rank or file,
and our king is outside the whole block.

With **White to move**, these conditions are sufficient.

With **Black to move**, if Black's king is adjacent to the queen, our queen
must also be guarded by our king.

**Note:** If White establishes a cage, it remains a cage after any legal
Black move.

**Cage size.** The number of squares including the queen walls. **Interior
size** excludes those walls. **Smaller** compares cage sizes.

**Forbidden cages.** Do not build either of these two-square-interior
cages (rotate or reflect the a8 examples):

- Black is on a8, with our queen on c7 or b6: stalemate.
- Black is on b8 with Qc7+, or on a7 with Qb6+: the check forces Ka8 and
  leaves the same trapped position. Checking does not make this cage usable.

**One-line cage.** A cage with exactly one interior rank or exactly one
interior file. The queen's rank and file are not counted.

**Queen shrink targets.** The squares next to the queen towards Black that
reduce a dimension still larger than one: the square on the queen's rank
when more than one interior file remains, and the square on its file when
more than one interior rank remains. There may be one or two targets.

**King distance to a queen shrink target.** Count the steps in a shortest
king route whose intermediate squares are outside the cage, including its
walls. The queen's square is forbidden. Allow the target itself only as the
route's endpoint. Distance one means guarding the target from outside the
cage.

**Final cage.** The queen and board edges confine Black to two neighbouring
edge squares, one a corner. Our king is outside the inclusive rectangle;
the queen is unattacked or guarded, and the interior has more than two squares.

**Cage lock square.** The queen's square in the final cage, where it stays
during our king's final approach.

**Support mating square.** The inward knight-distance square from the final
cage's corner that is not on the queen's rank or file.

**Mating square.** The square one step diagonally inward from that corner.

Use the row matching the corner and cage lock square. These finishing squares
stay fixed while Black alternates between its two edge squares.

| Corner | Cage lock square | Support mating square | Mating square |
| --- | --- | --- | --- |
| a8 | d7 | b6 | b7 |
| a8 | b5 | c7 | b7 |
| h8 | e7 | g6 | g7 |
| h8 | g5 | f7 | g7 |
| a1 | d2 | b3 | b2 |
| a1 | b4 | c2 | b2 |
| h1 | e2 | g3 | g2 |
| h1 | g4 | f2 | g2 |

**Opposition.** The kings share a rank or file with one square between them.
**Knight distance.** Two files and one rank apart, or one file and two ranks.

## Assembled instruction draft

We play White's king and queen against Black's king. We assume White has
the move.

### How to perform the instructions

Start with phase zero. Enter a phase if its entry condition holds;
otherwise skip it.

Use the first rule in the phase that supplies a candidate. If it supplies
several candidates, any may be chosen.

**Note:** The design goals are to supply a move with one pass through the
rules in phases that play moves, and to reach mate within 50 White moves.
We assume that the half-move clock is zero in the starting position. Both
goals hold for this draft: the longest line is 36 White moves.

### Phase zero: finish from the corner starting pictures

**Enter if:** Black is in a corner and either the kings are in opposition
or our queen is at knight distance from Black.

**Result:** mate, through
the explicit finishing continuation. Remember the original corner.

- **Z1 Corner opposition mate.** If the kings are in opposition, play any
  mate in one.
- **Z2 Shift the queen.** If the cage lock square and its orthogonal neighbour
  on the board edge are both unoccupied, move the queen one square along its
  rank or file away from the corner, to the cage lock square. With Ka8,
  Qc7 goes to d7 if d7 and d8 are unoccupied; Qb6 goes to b5 if b5 and a5
  are unoccupied - Then after any Black move, proceed to phase five.
- **Z3 Leave the blocked line.** Our king occupies either the cage lock
  square or its orthogonal neighbour on the board edge. Move the queen one
  square perpendicularly away from the nearer board edge. With Ka8, Qc7 or
  Qb6 goes to c6 - Then after any Black move, continue with Z4.
- **Z4 Complete the corner cage.** Move diagonally to the other cage lock square:
  with Ka8, Qc6-b5 if our king occupies d7 or d8, or Qc6-d7 if it occupies
  b5 or a5 - Then after any Black move, proceed to phase five.

### Phase one: build the cage

**Enter if:** there is no cage.

**Result:** a cage.

- **B1 Build with the queen.** Move the queen to make a cage, excluding
  the forbidden cages - Then after any Black move, proceed to phase two.
- **B2 Enter an empty edge line.** If the queen is neither on an empty edge
  rank or file nor in a corner, move it to an unattacked square on an edge
  rank or file containing neither king - Then after any Black move,
  continue with B1.
- **B3 Go to a corner.** Move the queen to an unattacked corner - Then
  after any Black move, continue with B1.

### Phase two: shrink the cage as much as possible

**Enter if:** there is a cage and a queen move can make a
smaller cage without crossing Black's rank or file, excluding the forbidden
cages.

**Result:** a smaller cage.

- **A1 Shrink as much as possible.** Move the queen along its rank, file or
  diagonal to make the smallest cage available without crossing Black's rank or file,
  excluding the forbidden cages - Then after any Black move, proceed to
  phase three.

### Phase three: reduce the cage to one line

**Enter if:** there is no one-line cage.

**Result:** a one-line cage, possibly already the final cage.

- **R1 Make the one-line cage.** If the queen can create a one-line cage,
  create the smallest available, excluding the forbidden cages - Then after
  any Black move, proceed to phase five if there is a final cage; otherwise
  proceed to phase four.

- **R2 Shrink by one square.** If you can move the queen one square along
  its rank or file towards Black without crossing Black's rank or file,
  preserving the cage and excluding the forbidden cages, do so - Then
  after any Black move, continue with R1.
- **R3 Approach a queen shrink target.** If our king's distance to the nearest
  queen shrink target is greater than one, move our king to a square outside
  the cage, including its walls, that reduces its distance to the nearest
  queen shrink target - Then after any Black move, continue with R1.
- **R4 Keep supporting a queen shrink target.** If our king's distance to the
  nearest queen shrink target is one, move it to another square outside the
  cage, including its walls, that continues to guard the same queen shrink
  target - Then after any Black move, continue with R1.

### Phase four: reach the cage lock square

**Enter if:** there is a one-line cage that is not the final cage.

**Result:** the final cage.

- **L1 Reach the cage lock square.** If you can move the queen to the cage
  lock square and that square is unattacked or guarded by our king, without
  going past Black's rank or file, do so - Then after any Black move,
  proceed to phase five.
- **L2 Follow along the line.** If you can move the queen along its rank or
  file to a square that is unattacked or guarded by our king and reduces
  its king distance to the cage lock square without going past Black's rank
  or file, do so, reducing that distance as much as possible, retaining a
  one-line cage and excluding the forbidden
  cages - Then after any Black move, continue with L1.
- **L3 Approach the support mating square.** Move our king to an available
  square outside the cage, including its walls, with the smallest king
  distance to the support mating square. If our king is already on the
  support mating square, move it to an available square outside the cage,
  including its walls, at king distance one from the support mating square
  - Then after any Black move, continue with L1.

### Phase five: reach the support mating square and move the queen

**Enter if:** the final cage is present.

**Result:** mate.

- **M1 Mate.** If our king is on the support mating square, move the queen
  to the mating square. This is mate.
- **M2 Reach the support mating square.** Move our king to an available square
  outside the inclusive rectangle with the smallest king distance to the
  support mating square - Then after any Black move, play M1 if our king
  reached the support mating square; otherwise continue with M2.
