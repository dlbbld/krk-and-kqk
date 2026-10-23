# KRK quarter-board

## Plan of play

1. Build a quarter-board cage.
2. Shrink it to one line.
3. Build the final cage and mate.

## The words

### Distances

**King distance (Chebyshev distance)** is the larger of the file difference
and the rank difference.

**Connected** means that our king and rook stand next to each other, including
diagonally. A **guarded square** is a square next to our king.

### Cages

**Cage.** Consider the rectangular blocks of board squares whose opposite
corners are the rook's square and a board corner, including both.

In a legal position, we call such a block a **cage** when Black's king
occupies a square of the block that is not on the rook's rank or file,
and our king is outside the whole block.

**Cage size.** The number of squares in the cage. **Smaller** means fewer squares.

**One-line cage.** A cage confining the black king to a single rank or file.

**Rank cage.** A one-line cage along rank 1 or rank 8, with the rook on the
neighbouring rank.

**File cage.** A one-line cage along the a-file or h-file, with the rook on
the neighbouring file.

**Shrink targets.** The two squares next to the rook towards Black:
one on the rook's file towards Black's rank, and one on the rook's rank
towards Black's file.

### Edges and finishing squares

Once king and rook are connected and the cage is one line, determine the
target corner and the two final target squares. These stay fixed while
building the final cage.

**Target corner.** The corner on Black's side of the rook along the confined
rank or file.

There are two squares a knight's move inward from the target corner.
They are the final targets:

**For a rank cage:**

- **Final rook target:** the knight-move square on the rook's rank.
- **Final king target:** the other knight-move square, outside the cage.

**For a file cage:**

- **Final rook target:** the knight-move square on the rook's file.
- **Final king target:** the other knight-move square, outside the cage.

**Final cage.** Our rook and king are on their final targets. Black's king
is confined to two neighbouring edge squares, one of them the target corner.

## How to play

### The method

We play White's king and rook against Black's king, with White to move,
in any legal position.

#### How to perform the instructions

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

#### Phase zero

**Mating task:** Find a forced mate in at most three White moves and play
it through to checkmate. The limit applies to the whole task. Once started,
complete it instead of continuing with another rule or phase.

- **Q1 Corner opposition.** If Black's king is in a corner and our king is in
  opposition along either bordering edge, with one square between the kings,
  perform the mating task.
- **Q2 Corner diagonal and knight distance.** If Black's king is in a corner
  and our king is either two squares inward on the diagonal, with one diagonal
  square between the kings, or at one of the two inward knight-distance posts,
  perform the mating task.
- **Q3 Beside the corner.** If Black's king is one square from a corner along
  an edge and our king is either in opposition two squares inward from that
  edge or at knight distance (two squares inward and one square farther along
  the edge away from the corner), perform the mating task.
  Otherwise proceed to phase one.

#### Phase one: connect king and rook

**Enter if:** our king and rook are not connected.

**Result:** our king and rook connected, or checkmate.

- **C1 Corner opposition.** If Q1 applies, follow Q1.
- **C2 Build the cage.** If the rook can move to a guarded square, building
  a cage, do so - Then after any Black move, proceed to phase three.
- **C3 Connect.** Move the rook to a guarded square - Then after any Black
  move, proceed to phase two.
- **C4 Prepare the connection.** If no guarded square is one rook move
  away, choose a guarded target that the rook can reach in two moves:
  first along a file and then along a rank, or first along a rank and then
  along a file. The first destination must not be attacked by the black
  king. Play the first move only - Then after any Black move, continue with C1.

#### Phase two: build the cage

**Enter if:** there is no cage.

**Result:** a cage, or checkmate.

- **B1 Corner opposition.** If Q1 applies, follow Q1.
- **B2 Build with the rook.** If the rook can move to a guarded square
  which builds a cage, do so - Then after any Black move, proceed to phase
  three.
- **B3 Build with the king.** If our king can move to a square where it
  guards the rook and creates a cage, play it - Then after any Black move,
  proceed to phase three.
- **B4 Step the rook off the shared line.** Move the rook one square
  perpendicular to the rank or file it shares with our king - Then after
  any Black move, proceed to phase three if there is a cage; otherwise
  continue with B1.

#### Phase three: reduce the cage to one line

**Enter if:** there is no one-line cage.

**Result:** a one-line cage.

- **R1 Shrink.** If the rook can move to a guarded square which creates a
  smaller cage without crossing Black's rank or file, play the move creating
  the smallest such cage - Then if there is a rank cage or a file cage,
  after any Black move, proceed to phase four. Otherwise, after any Black
  move, continue with R1.
- **R2 Restore the cage.** If the cage was lost, play the only rook move
  to a guarded square that re-establishes it - Then if there is a rank cage
  or a file cage, after any Black move, proceed to phase four. Otherwise,
  after any Black move, continue with R1.
- **R3 Reach a shrink target.** If our king can move to a shrink target,
  play it - Then after any Black move, continue with R2.
- **R4 Move aside.** If our king is at king distance one from a shrink
  target but cannot step onto it because Black attacks it, move to the
  other square that guards the rook and is also at king distance one from
  this target - Then after any Black move, continue with R1.
- **R5 Approach.** Move our king orthogonally to a square that guards
  the rook - Then after any Black move, continue with R1.

#### Phase four: build the final cage

**Enter if:** there is no final cage.

**Result:** the final cage.

**For a rank cage, follow FR1–FR4.**

- **FR1 Shrink along the rank.** If the rook is not on the **final rook
  target** and can move along its rank to a guarded square towards the
  black king, without crossing Black's file, making the cage smaller, do so
  as far as possible **without passing the final rook target** - Then after
  any Black move,
  continue with FR1.
- **FR2 Build the final cage.** If the rook is on the **final rook target**
  and our king can move onto the **final king target**, do so - Then after
  any Black move, proceed to phase five.
- **FR3 King opposition.** If the kings share a file with one square
  between them, move our king onto the rook's file, guarding the rook -
  Then after any Black move, continue with FR1.
- **FR4 Approach.** Among the squares our king can move to that **guard the
  rook** and are **outside the cage**, move to the square nearest the **final
  king target** by **king distance** - Then after any Black move, continue
  with FR1.

**For a file cage, follow FF1–FF4.**

- **FF1 Shrink along the file.** If the rook is not on the **final rook
  target** and can move along its file to a guarded square towards the
  black king, without crossing Black's rank, making the cage smaller, do so
  as far as possible **without passing the final rook target** - Then after
  any Black move,
  continue with FF1.
- **FF2 Build the final cage.** If the rook is on the **final rook target**
  and our king can move onto the **final king target**, do so - Then after
  any Black move, proceed to phase five.
- **FF3 King opposition.** If the kings share a rank with one square
  between them, move our king onto the rook's rank, guarding the rook -
  Then after any Black move, continue with FF1.
- **FF4 Approach.** Among the squares our king can move to that **guard the
  rook** and are **outside the cage**, move to the square nearest the **final
  king target** by **king distance** - Then after any Black move, continue
  with FF1.

#### Phase five: mate

**Enter if:** there is the final cage.

**Result:** checkmate.

**For a rank cage, follow MR1–MR2.**

- **MR1 Mate.** The black king is in the target corner: move the rook along
  its file onto the black king's edge rank. That is mate.
- **MR2 Wait for the corner.** The black king is on the other square of the
  final cage: move the rook one square along its file away from the edge -
  Then after any Black move, play MR1.

**For a file cage, follow MF1–MF2.**

- **MF1 Mate.** The black king is in the target corner: move the rook along
  its rank onto the black king's edge file. That is mate.
- **MF2 Wait for the corner.** The black king is on the other square of the
  final cage: move the rook one square along its rank away from the edge -
  Then after any Black move, play MF1.
