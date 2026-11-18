# KQK knight follow

We play White's king and queen against Black's king, with White to move
in any legal position.

The KQK Knight Follow method gives concrete instructions for choosing White's
moves, including the mating manoeuvres. We assume that the halfmove clock
is zero in the starting position. Following the instructions leads to
checkmate within 50 White moves, whichever permitted moves White chooses
and however Black replies.

Text introduced by **Note** provides explanation outside the playing
instructions.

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

**Note:** It is a knight's move from the quarter cage corner.

**Mating square.** The square diagonally next to the quarter cage corner.

| Quarter cage corner | Queen cage lock square | Support mating square | Mating square |
| --- | --- | --- | --- |
| a8 | d7 | b6 | b7 |
| a8 | b5 | c7 | b7 |
| h8 | e7 | g6 | g7 |
| h8 | g5 | f7 | g7 |
| a1 | d2 | b3 | b2 |
| a1 | b4 | c2 | b2 |
| h1 | e2 | g3 | g2 |
| h1 | g4 | f2 | g2 |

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
