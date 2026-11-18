# KRK quarter-board

We play White's king and rook against Black's king, with White to move
in any legal position.

The KRK quarter-board method gives concrete instructions for choosing White's
moves, including the mating manoeuvres. We assume that the halfmove clock
is zero in the starting position. Following the instructions leads to
checkmate within 50 White moves, whichever permitted moves White chooses
and however Black replies.

Text introduced by **Note** provides explanation outside the playing
instructions.

## Definitions

### Distances and squares

**King distance (Chebyshev distance).** Compare the file and rank differences.
Use the greater number; if they are equal, use that value.

**Opposition.** The kings share a rank or file with one square between them.

**Square guarded by our king.** A square next to our king, including
diagonally.

**Connected.** Our rook is on a square guarded by our king.

### Quarter cages

**Quarter cage.** Consider the rectangular blocks of board squares whose
opposite corners are the rook's square and a board corner, including both.
We call such a block a quarter cage when Black's king occupies a square of
the block that is not on the rook's rank or file and our king is outside the
whole block. The block's board corner is the quarter cage's corner.

**Valid quarter cage.** A quarter cage that does not consist of two times two squares.

**Invalid quarter cage.** A quarter cage consisting of two times two squares.

**Note:** With our king guarding the rook, Black's king in the corner of an
invalid quarter cage and Black to move, Black has no legal move. The ordinary
building and shrinking rules
therefore require a valid quarter cage.

**Quarter cage size.** The number of squares in the quarter cage. A
smaller quarter cage has fewer squares.

**One-rank quarter cage.** A valid quarter cage whose squares are contained
on exactly two ranks.

**One-file quarter cage.** A valid quarter cage whose squares are contained
on exactly two files.

**One-line quarter cage.** A one-rank quarter cage or a one-file quarter cage.

**King shrink targets.** They exist only when there is a valid quarter cage.
They are the two squares next to the rook towards the quarter cage's
corner: one on the rook's file and one on the rook's rank.

### Finishing squares

**Rook cage lock square.** For a one-line quarter cage, the square of the quarter
cage a knight's move from the quarter cage's corner.

**King cage lock square.** For a one-line quarter cage, the square outside the
quarter cage a knight's move from the quarter cage's corner.

**Target cage.** A one-line quarter cage with our rook on the rook cage lock square
and our king on the king cage lock square.

**Note:** In the target cage, only two squares of the quarter cage are not on the
rook's rank or file: the quarter cage's corner and one square next to it.
Black's king is confined to these two squares.

## How to follow the instructions

A **manoeuvre** is a sequence of numbered White moves, with a Black reply
between successive moves. Perform its steps in order before resuming the
rule checks as instructed.

Each rule and each manoeuvre step begins with a bold heading that describes
its purpose. The headings add no instruction.

Rule numbers identify the phase and the rule within it: **1.1** is the first
rule of phase one. **R** and **F**, where present, identify rank and file play.
The numbered steps in 3.2, 5.R2, 5.F2 and the corner mating task are the
moves of a manoeuvre within their rule or task.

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

### Phase one: connect king and rook

**Enter if:** our king and rook are not connected.

**Exit state:** our king and rook connected, or checkmate.
- **1.1 Stalemate prevention.** If Black's king is in a corner and the kings
  are in opposition, perform the corner mating task.
- **1.2 Build the quarter cage.** If the rook can move to a square guarded by
  our king so that there is a valid quarter cage, do so - Then after any Black
  move, proceed to phase three.
- **1.3 Connect.** If the
  rook can move to a square guarded by our king, do so - Then after any Black
  move, proceed to phase two.
- **1.4 Prepare the connection.** Move the rook to
  our king's file or an adjacent file, or to our king's rank or an adjacent
  rank, to a square not attacked by Black's king - Then after any Black move,
  continue with 1.1.

### Phase two: build the quarter cage

**Enter if:** there is no quarter cage or there is an invalid quarter cage.

**Exit state:** a valid quarter cage, or checkmate.
- **2.1 Stalemate prevention.** If Black's king is in a corner and the kings
  are in opposition, perform the corner mating task.
- **2.2 Build with the rook.** If the rook can move to a square guarded by our king
  which builds a valid quarter cage, do so - Then after any Black move, proceed to phase
  three.
- **2.3 Step the rook off the shared line.** If the rook is on our king's
  rank, move it one square along its file, in either direction. Otherwise the
  rook is on our king's file: move it one square along its rank, in either
  direction - Then after Black's move, if there is a valid quarter cage, proceed
  to phase three. Otherwise, continue with 2.1.

### Phase three: reduce the quarter cage to one line

**Enter if:** there is no one-line quarter cage.

**Exit state:** a one-line quarter cage.

Before checking rules 3.2-3.4, determine the king shrink targets from the
rook's current square.

- **3.1 Shrink.** * If the rook can move to a square guarded by our king which
  creates a smaller valid quarter cage with the same quarter cage corner, play the move
  creating the smallest such valid quarter cage - Then if after White's move
  there is a one-rank quarter cage or a one-file quarter cage, after any Black
  move, proceed to phase four. Otherwise, after any Black move, continue with
  3.1.
- **3.2 Shrink with king and rook.** If our king can move to a king shrink
  target, perform this two-move manoeuvre:

  1. **King to shrink target.** Move our king to the king shrink target. *
  2. **Shrink with rook.** After Black's reply, if our king is on the rook's rank, move the rook
     one square along its file towards Black's king's rank. Otherwise move
     the rook one square along its rank towards Black's king's file. *

  If after the rook move there is a one-rank quarter cage or a one-file
  quarter cage, then after Black's reply proceed to phase four. Otherwise,
  after Black's reply continue with 3.1.
- **3.3 King waiting move.** * If our king is at king distance one from a king shrink
  target but cannot move onto it because Black's king attacks it:

  - If our king is on the rook's file, move our king along its rank onto
    Black's king's file.
  - Otherwise, if the kings share a file, move our king along its rank onto
    the rook's file, guarding the rook.
  - Otherwise, if our king is on the rook's rank, move our king along its
    file onto Black's king's rank.
  - Otherwise, move our king along its file onto the rook's rank, guarding
    the rook.

  Then after any Black move, continue with 3.1.
- **3.4 Approach.** Move our king along its rank onto the rook's file, or along
  its file onto the rook's rank. Either move may be chosen. Then after any
  Black move, continue with 3.1.

### Phase four: build the target cage

On entering this phase, determine the rook cage lock square and the king
cage lock square. Together they define the target cage. Use these same
squares throughout the phase without recalculating them.

**Note:** They do not change while the one-line quarter cage keeps its corner.

**Enter if:** there is no target cage.

**Exit state:** the target cage.

**For a one-rank quarter cage, follow 4.R1–4.R4.**
- **4.R1 Approach or reach the rook cage lock square.** * If the rook is not on the rook cage lock square and can move to a square guarded by our king which creates a
  smaller valid quarter cage with the same quarter cage corner, play the move creating the
  smallest such valid quarter cage - Then after any Black move, continue with
  4.R1.
- **4.R2 Build the target cage.** * If the rook is on the rook cage lock square and our king can move onto the king cage lock square, do so - Then
  after any Black move, continue with 5.R1.
- **4.R3 King backward step to force shrinking.** * If the kings share a
  file with one square between them, move our king onto the rook's file,
  guarding the rook - Then after any Black move, continue with 4.R1.
- **4.R4 Approach the king cage lock square.** *

  - If our king is on the king cage lock square's rank, move our king one
    square along that rank towards the king cage lock square.
  - Otherwise, if our king is on the rook's rank, move our king diagonally to
    the square that guards the rook and is outside the valid quarter cage.
  - Otherwise, move our king one square along its file onto the rook's rank.

  Then after any Black move, continue with 4.R1.

**Otherwise, follow 4.F1–4.F4.**
- **4.F1 Approach or reach the rook cage lock square.** * If the rook is not on the rook cage lock square and can move to a square guarded by our king which creates a
  smaller valid quarter cage with the same quarter cage corner, play the move creating the
  smallest such valid quarter cage - Then after any Black move, continue with
  4.F1.
- **4.F2 Build the target cage.** * If the rook is on the rook cage lock square and our king can move onto the king cage lock square, do so - Then
  after any Black move, continue with 5.F1.
- **4.F3 King backward step to force shrinking.** * If the kings share a
  rank with one square between them, move our king onto the rook's rank,
  guarding the rook - Then after any Black move, continue with 4.F1.
- **4.F4 Approach the king cage lock square.** *

  - If our king is on the king cage lock square's file, move our king one
    square along that file towards the king cage lock square.
  - Otherwise, if our king is on the rook's file, move our king diagonally to
    the square that guards the rook and is outside the valid quarter cage.
  - Otherwise, move our king one square along its rank onto the rook's file.

  Then after any Black move, continue with 4.F1.

### Phase five: mate

**Enter if:** there is the target cage.

**Exit state:** checkmate.

**For a one-rank quarter cage, follow 5.R1–5.R2.**
- **5.R1 Mate.** * If Black's king is in the quarter cage's corner, move the
  rook along its file onto Black's king's rank. That is mate.
- **5.R2 Wait and mate.** Perform this two-move manoeuvre:

  1. **Rook waiting move.** Move the rook one square along its file to the square guarded
     by our king. *
  2. **Rank mate.** After Black's reply, move the rook along its file onto Black's
     king's rank. That is mate. *

**Otherwise, for a one-file quarter cage, follow 5.F1–5.F2.**
- **5.F1 Mate.** * If Black's king is in the quarter cage's corner, move the
  rook along its rank onto Black's king's file. That is mate.
- **5.F2 Wait and mate.** Perform this two-move manoeuvre:

  1. **Rook waiting move.** Move the rook one square along its rank to the square guarded
     by our king. *
  2. **File mate.** After Black's reply, move the rook along its rank onto Black's
     king's file. That is mate. *

### Corner mating task

Follow A if the kings share a file; follow B if the kings share a rank.

#### A: kings sharing a file

If the rook is on the kings' file or an adjacent file, perform this
three-move manoeuvre:

1. **Prepare rook waiting move.** Move the rook along its rank to the file two
   files away from the kings' edge file. *
2. **Rook waiting move.** After Black's reply, move the rook one square along its
   file farther from Black's king's rank. If that would leave the board, move
   it one square the other way instead. *
3. **Rank mate.** After Black's reply, move the rook along its file onto
   Black's king's rank. This is mate. *

Otherwise:

1. **Rank mate.** Move the rook along its file onto Black's king's rank.
   This is mate. *

#### B: kings sharing a rank

If the rook is on the kings' rank or an adjacent rank, perform this
three-move manoeuvre:

1. **Prepare rook waiting move.** Move the rook along its file to the rank two
   ranks away from the kings' edge rank. *
2. **Rook waiting move.** After Black's reply, move the rook one square along its
   rank farther from Black's king's file. If that would leave the board, move
   it one square the other way instead. *
3. **File mate.** After Black's reply, move the rook along its rank onto
   Black's king's file. This is mate. *

Otherwise:

1. **File mate.** Move the rook along its rank onto Black's king's file.
   This is mate. *

**Note:** In either three-move manoeuvre, Black has exactly one legal reply after
the first move and exactly one after the second. No mating search is required.
