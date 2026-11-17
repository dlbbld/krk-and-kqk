# KRK half-board

We play White's king and rook against Black's king, with White to move
in any legal position.

The KRK half-board method gives concrete instructions for choosing White's
moves, including the mating manoeuvres. We assume that the halfmove clock
is zero in the starting position. Following the instructions leads to
checkmate within 50 White moves, whichever permitted moves White chooses
and however Black replies.

Text introduced by **Note** provides explanation outside the playing
instructions.

## Definitions

### Distances and squares

**Opposition.** The kings share a rank or file with one square between them.

**Inward.** Away from the specified board edge or edges, towards the board's
interior.

### Half cages

**Rank cage.** When Black's king and our king are on opposite sides of the
rook's rank, we call the ranks on Black's king's side, including the rook's
rank, the rank cage.

**File cage.** When Black's king and our king are on opposite sides of the
rook's file, we call the files on Black's king's side, including the rook's
file, the file cage.

**Half cage.** A rank cage or a file cage.

**Depth.** The number of ranks in a rank cage or files in a file cage.
A smaller half cage has a smaller depth.

**Tightening.** Reducing the depth of a half cage.

### Edges

**King-free edge line.** One of the four outer lines - rank 1, rank 8, the
a-file or the h-file - with neither king standing on it. Each line includes
its two corner squares.

**Note:** A king elsewhere on the other edge line through a corner does not
affect whether the chosen line is king-free.

### King approach

**King approach square.** For rank play, this square is defined only when
Black's king is on a rank immediately next to the rook's rank. Locate it in
two steps.

1. Find the square on Black's king's file, on the rank immediately next to
   the rook's rank on the opposite side from Black's king.
2. The king approach square is the neighbouring square on that rank towards
   file h if Black's king is on files a-d, or towards file a if Black's king
   is on files e-h.

For file play, this square is defined only when Black's king is on a file
immediately next to the rook's file. Locate it in two steps.

1. Find the square on Black's king's rank, on the file immediately next to
   the rook's file on the opposite side from Black's king.
2. The king approach square is the neighbouring square on that file towards
   rank 8 if Black's king is on ranks 1-4, or towards rank 1 if Black's king
   is on ranks 5-8.

**Note:** The king approach square is a knight's move from Black's king.

**Moving our king towards a square.** Step towards it along the shared rank or
file. If neither is shared, step diagonally, reducing both coordinate
differences.

## How to follow the instructions

A **manoeuvre** is a sequence of numbered White moves, with a Black reply
between successive moves. Perform its steps in order before resuming the
rule checks as instructed.

Each rule and each manoeuvre step begins with a bold heading that describes
its purpose. The headings add no instruction.

Rule numbers identify the phase and the rule within it: **1.1** is the first
rule of phase one. **R** and **F**, where present, identify rank and file play.
**0.1** and **0.2** are the rules of phase zero.
The numbered steps in 0.1, 0.2, 2.R5 and 2.F5 are the moves of a manoeuvre
within their rule.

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

**Exit state** describes the position in which a phase is left: the position
after Black's reply to the phase's last White move. A phase that can end the
game says so in its exit state. It adds no check for the player.

## Playing instructions

### Phase zero: stalemate prevention

**Enter if:** Black's king is in a corner, the kings are in opposition, and
either the kings share a file and the rook stands on the neighbouring file,
or the kings share a rank and the rook stands on the neighbouring rank.

**Exit state:** checkmate.
- **0.1 Stalemate prevention - sharing a file.** If the kings share a file,
  perform this three-move manoeuvre:

  1. **Prepare rook waiting move.** Move the rook along its rank one square further
     from the kings' file. *
  2. **Rook waiting move.** After Black's reply, move the rook one square along its
     file farther from Black's king's rank. If that would leave the board,
     move it one square the other way instead. *
  3. **Rank mate.** After Black's reply, move the rook along its file onto
     Black's king's rank: mate. *
- **0.2 Stalemate prevention - sharing a rank.** Perform
  this three-move manoeuvre:

  1. **Prepare rook waiting move.** Move the rook along its file one square further
     from the kings' rank. *
  2. **Rook waiting move.** After Black's reply, move the rook one square along its
     rank farther from Black's king's file. If that would leave the board,
     move it one square the other way instead. *
  3. **File mate.** After Black's reply, move the rook along its rank onto
     Black's king's file: mate. *

### Phase one: build a half cage

**Enter if:** there is no half cage.

**Exit state:** a half cage.
- **1.1 Half cage now.** If the rook can make a half cage by moving to a square that
  Black's king does not attack or that our king guards, make the smallest
  rank cage or the smallest file cage such a move can make. If both can be
  made, either may be chosen, even when their depths differ - Then after any
  Black move, proceed to phase two.
- **1.2 Reach a king-free edge line.** If the rook is not on a king-free edge
  line and can move to a king-free edge line where Black's king does not
  attack it, move it to any such square, including a corner - Then after any
  Black move, continue with 1.1.
- **1.3 Go to a corner.** If the rook is not in a corner, move it to a corner
  where Black's king does not attack it - Then after any Black move,
  continue with 1.1.
- **1.4 Go to another corner.** Move the rook to another corner where Black's
  king does not attack it - Then after any Black move, continue with 1.1.

### Phase two: shrink the half cage and mate

**Enter if:** there is a half cage.

**Exit state:** checkmate.

#### Select rank or file

Before your first move in this phase, select the playing direction:

- If only a rank cage exists, the playing direction is rank play.
- Otherwise, if only a file cage exists, it is file play.
- Otherwise, both half cages exist: choose either direction.

Keep the chosen playing direction for the rest of the game. Continue
immediately with the corresponding rank or file instructions below and
make a move.

#### Rank Instructions
- **2.R1 Tighten the rank cage.** * If you can tighten the rank cage by moving
  the rook to a square Black's king does not attack, tighten as much as
  possible - Then after any Black move, continue with 2.R1.
- **2.R2 Tightening square attacked.** * If moving the rook one square along
  its file towards Black's king would tighten the rank cage, but Black's king attacks that square,
  move the rook along its rank to the edge file farthest from Black's
  king's file - Then after any Black move, continue with 2.R1.
- **2.R3 Evade rook.** *  If Black's king attacks the rook (it does not matter
  whether our own king guards it or not), move the rook along its rank to the
  edge file farthest from Black's king's file - Then after any Black move,
  continue with 2.R1.
- **2.R4 Check in king opposition.** * If the kings stand in opposition, move
  the rook along its file onto Black's king's rank to check. A check on rank
  1 or rank 8 is mate. If the check is on another rank, then after any Black
  move, continue with 2.R1.
- **2.R5 Check with mate trap.** * If the rank cage has depth greater than two,
  Black's king is two ranks from our king with the rook on the rank between
  them, and either our king is on file c with Black's king on file a or b, or our
  king is on file f with Black's king on file g or h, move the rook along its file
  onto Black's king's rank to check - Then after Black's reply, if we still have a rank
  cage, continue with 2.R1. Otherwise continue with this two-move manoeuvre:

  1. **Rook waiting move.** Move the rook along its rank to the edge file farthest
     from Black's king's file. If it is already on that file, move it one
     square inward instead. *
  2. **File mate.** After Black's reply, move the rook along its rank onto
     Black's king's file: mate. *
- **2.R6 King approach.** * Determine the king approach square anew from
  Black's king's current position. If our king is not on it, move it towards that
  square - Then after any Black move, continue with 2.R1.
- **2.R7 Rook waiting move.** * Move the rook along its rank to the edge file farthest from
  Black's king's file. If it is already on that file, move it one square
  inward instead - Then after any Black move, continue with 2.R1.

#### File Instructions
- **2.F1 Tighten the file cage.** * If you can tighten the file cage by moving
  the rook to a square Black's king does not attack, tighten as much as
  possible - Then after any Black move, continue with 2.F1.
- **2.F2 Tightening square attacked.** * If moving the rook one square along
  its rank towards Black's king would tighten the file cage, but Black's king attacks that square,
  move the rook along its file to the edge rank farthest from Black's
  king's rank - Then after any Black move, continue with 2.F1.
- **2.F3 Evade rook.** *  If Black's king attacks the rook (it does not matter
  whether our own king guards it or not), move the rook along its file to the
  edge rank farthest from Black's king's rank - Then after any Black move,
  continue with 2.F1.
- **2.F4 Check in king opposition.** * If the kings stand in opposition, move
  the rook along its rank onto Black's king's file to check. A check on the
  a-file or h-file is mate. If the check is on another file, then after any
  Black move, continue with 2.F1.
- **2.F5 Check with mate trap.** * If the file cage has depth greater than two,
  Black's king is two files from our king with the rook on the file between
  them, and either our king is on rank 3 with Black's king on rank 1 or 2, or our
  king is on rank 6 with Black's king on rank 7 or 8, move the rook along its rank
  onto Black's king's file to check - Then after Black's reply, if we still have a file
  cage, continue with 2.F1. Otherwise continue with this two-move manoeuvre:

  1. **Rook waiting move.** Move the rook along its file to the edge rank farthest
     from Black's king's rank. If it is already on that rank, move it one
     square inward instead. *
  2. **Rank mate.** After Black's reply, move the rook along its file onto
     Black's king's rank: mate. *
- **2.F6 King approach.** * Determine the king approach square anew from
  Black's king's current position. If our king is not on it, move it towards that
  square - Then after any Black move, continue with 2.F1.
- **2.F7 Rook waiting move.** * Move the rook along its file to the edge rank farthest from
  Black's king's rank. If it is already on that rank, move it one square
  inward instead - Then after any Black move, continue with 2.F1.
