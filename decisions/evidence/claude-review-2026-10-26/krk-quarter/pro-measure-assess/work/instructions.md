# KRK quarter-board

## Plan of play

1. Build a rook quarter cage.
2. Shrink it to one line.
3. Build the target cage and mate.

## The words

### Distances and squares

**King distance (Chebyshev distance).** Compare the file and rank differences.
Use the greater number; if they are equal, use that value.

**Opposition.** The kings share a rank or file with one square between them.

**Square guarded by our king.** A square next to our king, including
diagonally.

**Available square.** A square to which the named piece can legally move.

**Bordering edge.** An edge rank or file meeting at Black's corner.

**Inward.** Away from the specified board edge or edges, towards the board's
interior.

**Connected.** Our king and rook stand next to each other, including
diagonally.

### Rook quarter cages

**Rook quarter cage.** Consider the rectangular blocks of board squares whose
opposite corners are the rook's square and a board corner, including both. We
call such a block a rook quarter cage when Black's king occupies a square of
the block that is not on the rook's rank or file, and our king is outside the
whole block. The block's board corner is the rook quarter cage's corner.

**Quarter cage size.** The number of squares in the rook quarter cage. A
smaller rook quarter cage has fewer squares.

**One-line cage.** A rook quarter cage with exactly one interior rank or
exactly one interior file. The rook's rank and file are not counted.

**One-rank cage.** A one-line cage with exactly one interior rank.

**One-file cage.** A one-line cage with exactly one interior file.

**Rook shrink targets.** The two squares next to the rook towards Black: one
on the rook's file towards Black's rank, and one on the rook's rank towards
Black's file.

### Finishing squares

Once king and rook are connected and the rook quarter cage is one line,
determine the target corner and the final rook and king targets. These stay
fixed while building the target cage.

**Target corner.** The corner on Black's side of the rook along the confined
rank or file.

There are two squares a knight's move inward from the target corner.

**Final rook target.** For a one-rank cage, the knight-move square inward from
the target corner on the rook's rank. For a one-file cage, the knight-move
square inward from the target corner on the rook's file.

**Final king target.** The other knight-move square inward from the target
corner, outside the rook quarter cage.

**Target cage.** Our rook and king are on their final targets. Black's king is
confined to two neighbouring edge squares, one of them the target corner.

### Edges

**Empty edge line.** One of the four outer lines - rank 1, rank 8, the a-file
or the h-file - with neither king standing on it.

## How to play

### The method

We play White's king and rook against Black's king, with White to move,
in any legal position.

#### How to perform the instructions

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

#### Phase zero: check for an early finish

**Enter if:** Either:

- Black's king is in a corner and our king is at king distance two from it; or
- Black's king is one square from a corner along an edge, and our king is
  either in opposition two squares inward from that edge or two diagonal
  steps inward from that corner.

**Exit state:** mate.
- **Z1 Early finish.** Perform the mating task.

#### Phase one: connect king and rook

**Enter if:** our king and rook are not connected.

**Exit state:** our king and rook connected, or checkmate.
- **C1 Corner opposition.** If Black's king is in a corner and our king is in
  opposition along either bordering edge, with one square between the kings,
  perform the mating task.
- **C2 Build the rook quarter cage.** If the rook can
  move to a square guarded by our king, building a rook quarter cage, do so -
  Then after any Black move, proceed to phase three.
- **C3 Connect.** If the
  rook can move to a square guarded by our king, do so - Then after any Black
  move, proceed to phase two.
- **C4 Prepare the connection.** Move the rook to
  our king's file or an adjacent file, or to our king's rank or an adjacent
  rank, to a square not attacked by the black king - Then after any Black move,
  continue with C1.

#### Phase two: build the rook quarter cage

**Enter if:** there is no rook quarter cage.

**Exit state:** a rook quarter cage, or checkmate.
- **B1 Corner opposition.** If Black's king is in a corner and our king is in
  opposition along either bordering edge, with one square between the kings,
  perform the mating task.
- **B2 Build with the rook.** If the rook can move to a square guarded by our king
  which builds a rook quarter cage, do so - Then after any Black move, proceed to phase
  three.
- **B3 Build with the king.** If our king can move to a square where it
  guards the rook and creates a rook quarter cage, play it - Then after any Black move,
  proceed to phase three.
- **B4 Step the rook off the shared line.** Move the rook one square
  perpendicular to the rank or file it shares with our king - Then after
  Black's move, if there is a rook quarter cage, proceed to phase three. Otherwise,
  continue with B1.

#### Phase three: reduce the rook quarter cage to one line

**Enter if:** there is no one-line cage.

**Exit state:** a one-line cage.
- **R1 Shrink.** * If the rook can move to a square guarded by our king which
  creates a smaller rook quarter cage with the same corner, play the move
  creating the smallest such rook quarter cage - Then if after White's move
  there is a one-rank cage or a one-file cage, after any Black move, proceed to
  phase four. Otherwise, after any Black move, continue with R1.
- **R2 Shrink with king and rook.** If our king can move to a rook shrink target,
  perform this two-move manoeuvre:

  1. Move our king to the rook shrink target. *
  2. After Black's reply, move the rook to a square guarded by our king that
     re-establishes the rook quarter cage with the same corner. *

  If after the rook move there is a one-rank cage or a one-file cage, then after
  Black's reply proceed to phase four. Otherwise, after Black's reply
  continue with R1.
- **R3 Move aside.** * If our king is at king distance one from a rook shrink
  target but cannot step onto it because Black attacks it, move our king
  one step, keeping the rook guarded and staying at king distance one
  from that same rook shrink target - Then after any Black move, continue with R1.
- **R4 Approach.** Move our king orthogonally to a square that guards
  the rook - Then after any Black move, continue with R1.

#### Phase four: build the target cage

**Enter if:** there is no target cage.

**Exit state:** the target cage.

**For a one-rank cage, follow FR1–FR5.**
- **FR1 Reach the final rook target.** * If the rook can move along its rank
  onto the **final rook target**, to a square guarded by our king, retaining the
  one-line cage with the same corner, do so - Then after any Black move,
  continue with FR1.
- **FR2 Approach the final rook target.** * If the rook is not on the
  **final rook target** and can move along its rank towards the black king to
  a square guarded by our king **before the final rook target**, retaining the one-line
  cage with the same corner, move to such a square nearest the final rook
  target - Then after any Black move, continue with FR1.
- **FR3 Build the target cage.** * If the rook is on the **final rook target**
  and our king can move onto the **final king target**, do so - Then after
  any Black move, continue with MR1.
- **FR4 King opposition.** * If the kings share a file with one square
  between them, move our king onto the rook's file, guarding the rook -
  Then after any Black move, continue with FR1.
- **FR5 Approach.** * Among the squares our king can move to that **guard the
  rook** and are **outside the rook quarter cage**, move to the square nearest
  the **final king target** by **king distance** - Then after any Black move,
  continue with FR1.

**For a one-file cage, follow FF1–FF5.**
- **FF1 Reach the final rook target.** * If the rook can move along its file
  onto the **final rook target**, to a square guarded by our king, retaining the
  one-line cage with the same corner, do so - Then after any Black move,
  continue with FF1.
- **FF2 Approach the final rook target.** * If the rook is not on the
  **final rook target** and can move along its file towards the black king to
  a square guarded by our king **before the final rook target**, retaining the one-line
  cage with the same corner, move to such a square nearest the final rook
  target - Then after any Black move, continue with FF1.
- **FF3 Build the target cage.** * If the rook is on the **final rook target**
  and our king can move onto the **final king target**, do so - Then after
  any Black move, continue with MF1.
- **FF4 King opposition.** * If the kings share a rank with one square
  between them, move our king onto the rook's rank, guarding the rook -
  Then after any Black move, continue with FF1.
- **FF5 Approach.** * Among the squares our king can move to that **guard the
  rook** and are **outside the rook quarter cage**, move to the square nearest
  the **final king target** by **king distance** - Then after any Black move,
  continue with FF1.

#### Phase five: mate

**Enter if:** there is the target cage.

**Exit state:** checkmate.

**For a one-rank cage, follow MR1–MR2.**
- **MR1 Mate.** * The black king is in the target corner: move the rook along
  its file onto the black king's edge rank. That is mate.
- **MR2 Wait for the corner.** * The black king is on the other square of the
  target cage: move the rook one square along its file away from the edge -
  Then after any Black move, play MR1.

**For a one-file cage, follow MF1–MF2.**
- **MF1 Mate.** * The black king is in the target corner: move the rook along
  its rank onto the black king's edge file. That is mate.
- **MF2 Wait for the corner.** * The black king is on the other square of the
  target cage: move the rook one square along its rank away from the edge -
  Then after any Black move, play MF1.

#### Mating task

Find a forced mate in at most three White moves and play it through to
checkmate. The limit applies to the whole task. Once started, complete it
instead of continuing with another rule or phase.
