# KQK cage-knight

## Plan of play

1. Build a quarter-board cage.
2. Follow Black with queen moves to knight distance until Black is confined to
   two neighbouring edge squares.
3. Bring our king to support the mate, then mate.

## The words

### Distances

**King distance (Chebyshev distance).** The larger of the file difference
and the rank difference.

**Queen knight distance.** Our queen is two squares along a rank and one
along a file from the black king, or two along a file and one along a rank.
We also say the queen is at knight distance from Black.

### Cages

**Cage.** Consider the rectangular blocks of board squares whose opposite
corners are the queen's square and a board corner, including both.

We call such a block a **cage** when Black's king
occupies a square of the block that is not on the queen's rank or file,
and our king is outside the whole block.

**Cage size.** The number of squares in the cage.

**Valid cage.** A cage with a cage size greater than six.

**Final cage.** A valid cage confining Black to exactly two neighbouring
edge squares: a corner and the square next to it. With our pieces in place,
Black can only move from one to the other.

### Edges and finishing squares

**Empty edge line.** A board-edge rank or file occupied by neither king.
The line includes its two corner squares.

**Cage lock square.** The queen's square in the final cage. Keep the queen
there while our king approaches the support mating square.

**Support mating square.** The inward knight-distance square from the final
cage's corner that is not on the queen's rank or file.

**Mating square.** The square one step diagonally inward from that corner.

Use the row matching the final cage's corner and queen square. Black's king
continues alternating between the corner and its neighbouring edge square;
the three finishing squares stay the same.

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

## How to play

We play White's king and queen against Black's king, with White to move,
in any legal position.

### How to perform the instructions

Start with phase zero. Enter a phase if its entry condition holds;
otherwise skip it.

Check a phase's entry condition when starting the method or when told to
proceed to that phase. When an instruction names a rule, continue at that
rule, in the same or another phase, without rechecking the phase's entry
condition.

Use the first rule in the phase that supplies a candidate. If it supplies
several candidates, any may be chosen.

**Note:** The instructions are designed so that, in phases that play moves,
one pass through the rules always provides a move. We assume that the
half-move clock is zero in the starting position. Following the rules leads
to mate within 50 White moves, whichever permitted candidates and Black
replies are chosen.

### Phase zero: quick check

- **Z1 Corner opposition.** If Black is in a corner and our king stands
  on a bordering edge with one square between the kings, play the mate in one.
  Otherwise proceed to phase one.

### Phase one: build a valid cage

**Enter if:** there is no valid cage.

**Result:** a valid cage.

- **C1 Build a valid cage.** If a queen move to a guarded square or a square
  not attacked by the black king can build a valid cage, play it - Then
  after any Black move, proceed to phase two.
- **C2 Reach an empty edge line.** If the queen is neither in a corner
  nor on an empty edge line, move it to any empty edge line, to a square
  not attacked by the black king - Then after any Black move, proceed to
  phase two if there is a cage; otherwise continue with C1.
- **C3 Reach a corner.** Move the queen to any free corner
  not attacked by the black king - Then after any Black move, continue with C1.

### Phase two: bring the queen to knight distance

**Enter if:** there is no final cage and our queen is not at knight distance.

**Result:** queen knight distance or the final cage.

- **K1 Bring the queen to knight distance.** If the queen, without crossing
  Black's rank or file, can reach knight distance while keeping a valid cage,
  play it - Then after any Black move, proceed to phase three.
- **K2 Move a wall next to Black.** If neither queen wall is next to Black's
  king, move the queen to a guarded square or a square not attacked by the
  black king, without crossing Black's rank or file, to a valid cage with
  a wall next to Black - Then if there is a final cage, after any Black
  move, proceed to phase four. Otherwise, after any Black move, continue with K1.
- **K3 Create the final cage.** Move the queen to create the final cage - Then
  after any Black move, proceed to phase four.

### Phase three: reach the final cage

**Enter if:** there is no final cage.

**Result:** the final cage.

- **F1 Corner finish.** If Black is in a corner, move the queen one square
  straight towards the nearest board edge - Then after any Black move,
  proceed to phase four.
- **F2 Invert.** If the queen stands on a board edge and Black is at knight
  distance, move the queen orthogonally inward to knight distance - Then
  after any Black move, continue with F1.
- **F3 Follow.** If you can move the queen, without crossing Black's rank or
  file, to another square at knight distance, while keeping a valid cage,
  play it - Then if there is a final cage, after any Black move,
  proceed to phase four. Otherwise, after any Black move, continue with F1.
- **F4 King march.** Move our king to any square outside the cage - Then
  after any Black move, continue with F1.

### Phase four: mate

**Enter if:** the final cage is present.

**Result:** checkmate.

- **M1 Reach the support mating square.** If our king is not on the support
  mating square, move it to an available square outside the cage with the
  smallest king distance to the support mating square - Then after any
  Black move, continue with M1.
- **M2 Mate.** Move the queen to the mating square. This is mate.
