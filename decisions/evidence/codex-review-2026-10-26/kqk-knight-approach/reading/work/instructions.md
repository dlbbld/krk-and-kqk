# KQK knight approach

## Plan of play

1. Build a queen quarter cage.
2. Follow Black with queen moves to knight distance until Black is confined to
   two neighbouring edge squares.
3. Bring our king to support the mate, then mate.

## The words

### Distances and squares

**King distance (Chebyshev distance).** Compare the file and rank differences.
Use the greater number; if they are equal, use that value.

**Opposition.** The kings share a rank or file with one square between them.

**Square guarded by our king.** A square next to our king, including
diagonally.

**Available square.** A square to which the named piece can legally move.

**Free corner.** An unoccupied board corner.

**Bordering edge.** An edge rank or file meeting at Black's corner.

**Inward.** Away from the specified board edge or edges, towards the board's
interior.

**Queen knight distance.** Our queen is two squares along a rank and one along
a file from the black king, or two along a file and one along a rank. We also
say the queen is at knight distance from Black.

### Queen quarter cages

**Queen quarter cage.** Consider the rectangular blocks of board squares whose
opposite corners are the queen's square and a board corner, including both. We
call such a block a queen quarter cage when Black's king occupies a square of
the block that is not on the queen's rank or file, our king is outside the whole
block, and the queen is not a knight's move from the block's corner. The block's
board corner is the queen quarter cage's corner.

**Quarter cage size.** The number of squares in the queen quarter cage. A
smaller queen quarter cage has fewer squares.

**One-line cage.** A queen quarter cage with exactly one interior rank or
exactly one interior file. The queen's rank and file are not counted.

**One-rank cage.** A one-line cage with exactly one interior rank.

**One-file cage.** A one-line cage with exactly one interior file.

**Final cage.** A queen quarter cage with our queen on a cage lock square of
its corner.

### Finishing squares

**Cage lock squares.** Each corner has two, listed in the table.

**Cage lock square of a one-line cage.** For a one-rank cage, the cage lock
square of its corner on the queen's rank. For a one-file cage, the one on the
queen's file.

**Support mating square.** The square in the table row of the one-line cage's
cage lock square. It is a knight's move from the corner.

**Mating square.** The square one step diagonally inward from the corner.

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

### Edges

**Empty edge line.** One of the four outer lines - rank 1, rank 8, the a-file
or the h-file - with neither king standing on it.

## How to play

We play White's king and queen against Black's king, with White to move,
in any legal position.

### How to perform the instructions

Start with the first phase. Enter a phase if its entry condition holds;
otherwise skip it.

Phases go forward only. Once you leave or skip a phase, never return to it.

Check a phase's entry condition when starting the method or when told to
proceed to that phase. When told to proceed to a phase, enter it only if
its entry condition holds; otherwise continue to the next phase and apply
the same check.

When an instruction names a rule, continue at that rule without rechecking
a phase's entry condition. This applies both within a phase and when
continuing in a later phase. From there, check the rules in order and use
the first one that supplies a candidate.

On entering a phase, check its rules in order and use the first one that
supplies a candidate. If it supplies several candidates, any may be chosen.

(*) When this instruction applies, it allows exactly one move.
This describes positions reached by following the method and adds no check
for the player.

**Exit state** describes the position when a phase is left: after Black's
reply to the phase's last White move, or at mate. It adds no check for the
player.

**Note:** The instructions are designed so that, whenever you enter a phase,
one pass through its rules provides a move. We assume that the
half-move clock is zero in the starting position. Following the rules leads
to mate within 50 White moves, whichever permitted candidates and Black
replies are chosen.

### Phase zero A: corner opposition

**Enter if:** Black's king is in a corner and our king stands on a bordering
edge with one square between the kings.

**Exit state:** mate.
- **ZA1 Corner opposition mate.** Play any mate in one.

### Phase zero B: guarded corner mate

**Enter if:** Black's king is in a corner, our queen is at knight distance
from Black, and our king guards the square one step diagonally inward from
that corner.

**Exit state:** mate.
- **ZB1 Guarded corner mate.** * Move the queen to the square one step
  diagonally inward from Black's corner. This is mate.

### Phase one: build a queen quarter cage

**Enter if:** there is no queen quarter cage.

**Exit state:** a queen quarter cage.
- **C1 Build a queen quarter cage.** If a queen move to a square guarded by our
  king or a square not attacked by the black king can build a queen quarter
  cage, play it - Then after any Black move, proceed to phase two.
- **C2 Reach
  an empty edge line.** If the queen is neither in a corner nor on an empty edge
  line, move it to any empty edge line, to a square not attacked by the black
  king - Then after Black's move, if there is a queen quarter cage, proceed to
  phase two. Otherwise, continue with C1.
- **C3 Reach a corner.** Move the
  queen to any free corner not attacked by the black king - Then after any Black
  move, continue with C1.

### Phase two: bring the queen to knight distance

**Enter if:** there is no final cage and our queen is not at knight distance.

**Exit state:** the final cage, or a queen quarter cage in which our last move put the
queen at knight distance. Black's reply may have left knight distance.
- **K1 Bring the queen to knight distance.** If the queen can reach knight
  distance while keeping a queen quarter cage with the same corner, play it -
  Then after any Black move, proceed to phase three.
- **K2 Reposition the queen.** If Black's king is adjacent to neither the
  queen's rank nor the queen's file, move the queen to a square guarded by our
  king or a square not
  attacked by the black king, keeping a queen quarter cage with the same corner
  and with Black's king adjacent to the queen's rank or file - Then if after
  White's move there is a final cage, after any Black move, continue with M1.
  Otherwise, after any Black move, continue with K1.
- **K3 Create the final cage.** * There is a one-line cage: move the queen to
  its cage lock square -
  Then after any Black move, continue with M1.

### Phase three: reach the final cage

**Enter if:** there is no final cage.

**Exit state:** the final cage.
- **F1 Corner finish.** * If Black is in a corner, move the queen to a cage
  lock square of that corner - Then after any Black move, continue with M1.

Note: In positions reached here, the queen can reach exactly one of the two
cage lock squares, and this move creates the final cage.
- **F2 Invert.** * If the queen stands on a board edge and Black's king is at
  knight distance, move the queen orthogonally inward to knight distance
  from Black's king - Then after any Black move, continue with F1.
- **F3 Follow.** If you can move the queen to another square at knight
  distance, keeping a queen quarter cage with the same corner, play it - Then if after
  White's move there is a final cage, after any
  Black move, continue with M1. Otherwise, after any Black move,
  continue with F1.
- **F4 King march.** Move our king to any square outside the queen quarter cage - Then
  after any Black move, continue with F1.

### Phase four: mate

**Enter if:** the final cage is present.

**Exit state:** checkmate.

Use the support mating square and mating square of the final cage.
- **M1 Reach the support mating square.** If our king is not on the support
  mating square, move it to an available square outside the queen quarter cage with the
  smallest king distance to the support mating square - Then after any
  Black move, continue with M1.
- **M2 Mate.** * Move the queen to the mating square. This is mate.
