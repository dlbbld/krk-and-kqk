# The KRK quarter-board method

We play White's king and rook against Black's king, with White to move
in any legal position without castling rights.

The KRK quarter-board method gives concrete instructions for choosing White's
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

1. Connect our king and rook.
2. Build a valid quarter cage.
3. Shrink it to one line.
4. Build the target cage and mate.

**Note:** Once our king and rook are connected, they stay connected, except
during the rare corner start mate and on the mating move of phase five.

## Definitions

### Distances and squares

**King distance (Chebyshev distance).** Compare the file and rank differences.
Use the greater number; if they are equal, use that value.

**Opposition.** The kings share a rank or file with one square between them.

**Square guarded by our king.** A square next to our king, including
diagonally.

**Square attacked by Black's king.** A square next to Black's king, including
diagonally.

**Connected.** Our rook is on a square guarded by our king.

### Quarter cages

**Quarter cage.** Consider the rectangular blocks of board squares whose
opposite corners are the rook's square and a board corner, including both.
We call such a block a quarter cage when Black's king occupies a square of
the block that is not on the rook's rank or file and our king is outside the
whole block. The block's board corner is the quarter cage's corner.

**Valid quarter cage.** A quarter cage that does not consist of two times two squares.

**Note:** If our king guards the rook in a quarter cage of two times two squares
and Black's king is in the corner, Black has no legal move when it is Black's
turn. This is stalemate.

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
The numbered steps in 3.2, 5.R2, 5.F2 and the rare corner start mate are the
moves of a manoeuvre.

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
- **1.1 Rare corner start.** If Black's king is in a corner and the kings
  are in opposition, perform the rare corner start mate.
- **1.2 Connect with a valid quarter cage.** If the rook can move to a square guarded by
  our king so that there is a valid quarter cage, do so - Then after any Black
  move, proceed to phase three.
- **1.3 Connect.** If the
  rook can move to a square guarded by our king, do so - Then after any Black
  move, proceed to phase two.
- **1.4 Prepare the connection.** Move the rook to
  our king's file or an adjacent file, or to our king's rank or an adjacent
  rank, to a square not attacked by Black's king - Then after any Black move,
  continue with 1.1.

### Phase two: build a valid quarter cage

**Enter if:** there is no valid quarter cage.

**Exit state:** a valid quarter cage, or checkmate.
- **2.1 Rare corner start.** If Black's king is in a corner and the kings
  are in opposition, perform the rare corner start mate.
- **2.2 Build a valid quarter cage.** If the rook can move to a square guarded by our king
  which builds a valid quarter cage, do so - Then after any Black move, proceed to phase
  three.
- **2.3 Step the rook off the shared line.** Move the rook to a square
  diagonally next to our king - Then after Black's move, if there is a valid
  quarter cage, proceed to phase three. Otherwise, continue with 2.1.

**Note:** 2.3 is played at most once. After Black's reply there is a valid
quarter cage, or 2.1 or 2.2 supplies the move.

### Phase three: reduce the quarter cage to one line

**Enter if:** there is no one-line quarter cage.

**Exit state:** a one-line quarter cage.

Before checking rules 3.2 and 3.3, determine the king shrink targets from the
rook's current square.

- **3.1 Shrink.** * If the rook can move to a square guarded by our king which
  creates a smaller valid quarter cage with the same quarter cage corner, play the move
  creating the smallest such valid quarter cage. Immediately after moving the
  rook, check whether there is a one-line quarter cage. If so, proceed to phase
  four after Black's reply. Otherwise, continue with 3.1 after Black's reply.
- **3.2 Shrink with king and rook.** If our king can move to a king shrink
  target, perform this two-move manoeuvre:

  1. **King to shrink target.** Move our king to that king shrink target. *
  2. **Shrink with rook.** After Black's reply, if our king is on the rook's rank, move the rook
     one square along its file towards Black's king's rank. Otherwise move
     the rook one square along its rank towards Black's king's file. *

  Immediately after moving the rook, check whether there is a one-line quarter
  cage. If so, proceed to phase four after Black's reply. Otherwise, continue
  with 3.1 after Black's reply.
- **3.3 Approach.** If our king is at king distance two from both king shrink
  targets, move our king along its rank onto the rook's file, or along
  its file onto the rook's rank. Either move may be chosen. Then after any
  Black move, continue with 3.1.
- **3.4 King waiting move.** * If the kings are in opposition, make the only king move
  that breaks opposition and keeps the rook guarded. Otherwise, move our king
  into opposition. Then after any Black move, continue with 3.1.

**Note:** When 3.1 applies, the rook moves at most two squares.

### Phase four: build the target cage

Before deciding whether to enter phase four, identify the rook cage lock
square and the king cage lock square for the current one-line quarter cage.
These two squares define the target cage. If you enter phase four, use the
same two lock squares and the target cage they define throughout the phase.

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

**Enter this phase whenever you reach it.**

**Exit state:** checkmate.

**For a one-rank quarter cage, follow 5.R1–5.R2.**
- **5.R1 Mate.** * If Black's king is in the quarter cage's corner, move the
  rook onto Black's king's rank. That is mate.
- **5.R2 Wait and mate.** Perform this two-move manoeuvre:

  1. **Rook waiting move.** Move the rook one square along its file to the square guarded
     by our king. *
  2. **Rank mate.** After Black's reply, move the rook onto Black's
     king's rank. That is mate. *

**Otherwise, for a one-file quarter cage, follow 5.F1–5.F2.**
- **5.F1 Mate.** * If Black's king is in the quarter cage's corner, move the
  rook onto Black's king's file. That is mate.
- **5.F2 Wait and mate.** Perform this two-move manoeuvre:

  1. **Rook waiting move.** Move the rook one square along its rank to the square guarded
     by our king. *
  2. **File mate.** After Black's reply, move the rook onto Black's
     king's file. That is mate. *

### Rare corner start mate

Follow A if the kings share a file; follow B if the kings share a rank.

#### A: kings sharing a file

If the rook is on the kings' file or an adjacent file, perform this
three-move manoeuvre:

1. **Prepare rook waiting move.** Move the rook to file c if
   the kings are on file a, or to file f if the kings are on file h. *
2. **Rook waiting move.** After Black's reply, move the rook one square along its
   file farther from Black's king's rank. If that would leave the board, move
   it one square the other way instead. *
3. **Rank mate.** After Black's reply, move the rook onto
   Black's king's rank. This is mate. *

Otherwise:

1. **Rank mate.** Move the rook onto Black's king's rank.
   This is mate. *

#### B: kings sharing a rank

If the rook is on the kings' rank or an adjacent rank, perform this
three-move manoeuvre:

1. **Prepare rook waiting move.** Move the rook to rank 3 if
   the kings are on rank 1, or to rank 6 if the kings are on rank 8. *
2. **Rook waiting move.** After Black's reply, move the rook one square along its
   rank farther from Black's king's file. If that would leave the board, move
   it one square the other way instead. *
3. **File mate.** After Black's reply, move the rook onto
   Black's king's file. This is mate. *

Otherwise:

1. **File mate.** Move the rook onto Black's king's file.
   This is mate. *

**Note:** In either three-move manoeuvre, Black has exactly one legal reply after
the first move and exactly one after the second. No mating search is required.

## Explanations

The [island book](illustrated/krk-quarter-board-method-book.html) and
[illustrated companion](illustrated/krk-quarter-board.md) show the method
in complete games. The positions below illustrate where the order of the
rules or the continuation determines the move.

### Phase one: connect king and rook

Ordinary connection takes at most two White moves. Rule 1.1 can instead
start the separate corner mate.

With our king on c1 and rook on e3 against Black's king on a2, 1.4 permits
**1.Re2+ Ka1**. The pieces are still unconnected, but the kings are now in
corner opposition. Returning to 1.1 finds the rare corner start mate.
Moving **2.Rb2** to connect instead would stalemate Black.

### Phase two: build a valid quarter cage

This phase takes at most four White moves. With our king on c1 and
rook on d1 against Black's king on a2, 2.3 permits **1.Rd2+**. After
**1...Ka1**, 2.1 finds the corner opposition before 2.2 tries to build a valid quarter cage.

### Phase three: reduce the quarter cage to one line

Either piece may move. This phase takes at most 30 White moves.

In 3.2 our king reaches a shrink target on a quarter cage wall. The valid quarter
cage temporarily disappears. After Black replies, the pending rook step
completes the manoeuvre and restores a smaller valid quarter cage.

In 3.4, compare two positions with the same rook on d4 and Black's king on
e3. With our king on **e5**, the kings are in opposition and Black attacks
e4 between them. White plays **Kd5**, keeping the rook guarded. With our king
on **d5** instead, the same rule plays **Ke5**, taking the opposition.

### Phase four: build the target cage

Either piece may move. This phase takes at most 12 White moves.

With our king on c3 and rook on d2 against Black's king on c1, the quarter cage
corner is a1. The rook's lock square is c2 and our king's is b3. **Rc2+**
is legal and our king guards c2, but Black would stand on the rook's file.
The move therefore fails to build the smaller valid quarter cage required
by 4.R1. Rule 4.R2 also requires the rook already to be on c2. With the rook
still on d2, 4.R3 plays **Kd3**.

### Phase five: mate

Only the rook moves. Once the rook is on c2 and our king on b3, Black's square determines the
finish. Against **Ka1**, 5.R1 plays **Rc1#**. Against **Kb1**, 5.R2 plays
**Rc3 Ka1 Rc1#**. After the waiting move Rc3 our king and rook share a rank.
The pending mating move still follows directly.

### Verification and scope

The [recorded quarter-board verification](../../decisions/approved-method-refinements-2026-11-16.md)
gives a maximum of **36 White moves** across **175,168** legal starting
positions and a mean longest line of **24.908864633 White moves**.
The [verification methodology](../verification-methodology.md) describes
how pending manoeuvre steps and all permitted choices are checked.
