# The KQK quarter-board method

## Plan of play

1. Build a queen quarter cage.
2. Shrink it to one line, then confine Black to two neighbouring edge squares.
3. Bring our king to support the mate, then mate.

## The words

### Distances and squares

**King distance (Chebyshev distance).** Compare the file and rank differences.
Use the greater number; if they are equal, use that value.

**Opposition.** The kings share a rank or file with one square between them.

**Square guarded by our king.** A square next to our king, including
diagonally.

**Available square.** A square to which the named piece can legally move.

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

**Queen shrink targets.** They exist only when there is a queen quarter cage.
They are the square next to the queen on its rank, towards the cage's corner,
when the cage has more than one interior file, and the square next to the queen
on its file, towards the cage's corner, when the cage has more than one interior
rank. There may be one or two targets. Always determine them from the current
position.

**Final cage.** A queen quarter cage with our queen on a cage lock square of
its corner.

### Finishing squares

**Black's starting corner.** The corner occupied by Black's king when phase
zero B begins. Remember it throughout that phase.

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

**Enter if:** Black's king is in a corner and the kings are in opposition.

**Exit state:** mate.
- **ZA1 Corner opposition mate.** Play any mate in one.

### Phase zero B: corner finish

**Enter if:** Black's king is in a corner and our queen is at knight
distance from Black.

**Exit state:** mate.

#### Prepare the final cage
- **ZB1 Shift the queen.** * If the cage lock square of Black's corner on the
  queen's rank or file and its orthogonal neighbour on the board edge are both
  unoccupied, move the queen one square along its rank or file away from the
  corner, to that cage lock square - Then after any Black move, continue
  with ZB4.
- **ZB2 Leave the blocked line.** * If our king occupies either the cage lock
  square of Black's corner on the queen's rank or file, or its orthogonal
  neighbour on the board edge, move the queen one square perpendicularly away
  from the nearer board edge. Remember Black's starting corner for ZB3 - Then
  after any Black move, continue with ZB3.
- **ZB3 Create the final cage.** * Move diagonally to the other cage lock
  square of Black's starting corner - Then after any Black move, continue
  with ZB4.

#### Mate from the final cage

Use the support mating square and mating square of the final cage.
- **ZB4 Reach the support mating square.** If our king is not on the support
  mating square, move it to an available square outside the queen quarter cage with the
  smallest king distance to the support mating square - Then after any
  Black move, continue with ZB4.
- **ZB5 Mate.** * Move the queen to the mating square. This is mate.

### Phase one: build the queen quarter cage

**Enter if:** there is no queen quarter cage.

**Exit state:** a queen quarter cage.
- **B1 Build with the queen.** If the queen can move to a square guarded by our
  king or a square not attacked by Black, making a queen quarter cage, play it -
  Then after any Black move, proceed to phase two.
- **B2 Enter an empty edge line.** If the queen is not on an empty edge line and
  can move to an empty edge line where the black king does not attack it, move
  it to any such square, including a corner of that line, whether the other edge
  line through the corner is empty or occupied by either king - Then after
  Black's move, if there is a queen quarter cage, proceed to phase two.
  Otherwise, continue with B1.
- **B3 Go to a corner.** If the queen is not in a corner, move it to a corner
  where the black king does not attack it - Then after any Black move, continue
  with B1.
- **B4 Go to another corner.** Move
  the queen to another corner where the black king does not attack it - Then
  after any Black move, continue with B1.

### Phase two: shrink the queen quarter cage as much as possible

**Enter if:** there is a queen quarter cage and a queen move to a square guarded
by our king or a square not attacked by Black can make a smaller queen quarter
cage with the same corner.

**Exit state:** a smaller queen quarter cage.
- **A1 Shrink as much as possible.** Move the queen along its rank, file or
  diagonal to a square guarded by our king or a square not attacked by Black
  to make the smallest queen quarter cage available with the same corner -
  Then if this move produces mate, we are finished. Otherwise, after any
  Black move, proceed to phase three.

### Phase three: reduce the queen quarter cage to one line

**Enter if:** there is no one-line cage.

**Exit state:** a one-line cage, possibly already the final cage.
- **R1 Make the one-line cage.** * If the queen can create a one-line cage by
  moving one square along its rank, file or diagonal to a square guarded by our
  king or a square not attacked by Black, create the smallest such queen quarter
  cage - Then after any Black move, continue with M1 if there is a final cage;
  otherwise continue with L1.
- **R2 Shrink by one square.** If you can move the queen one square along its
  rank or file towards Black, to a square guarded by our king or a square not
  attacked by Black, retaining the queen quarter cage with the same corner, do
  so - Then after any Black move, continue with R1.
- **R3 Approach a queen shrink target.** If our king is at king distance
  greater than one from a nearest queen shrink target, move our king to a
  square outside the queen
  quarter cage that reduces its king distance to that target - Then after any
  Black move, continue with R1.
- **R4 Keep supporting a queen shrink target.**
  If our king is at king distance one from the nearest queen shrink target, move
  it to another square outside the queen quarter cage that continues to guard
  the same queen shrink target - Then after any Black move, continue with R1.

### Phase four: reach the final cage

**Enter if:** there is a one-line cage that is not the final cage.

**Exit state:** the final cage.
- **L1 Reach the cage lock square.** * If you can move the queen to a square
  guarded by our king or a square not attacked by Black, reaching the cage lock
  square of the one-line cage and retaining the one-line cage with the same
  corner, do so - Then after any Black move, continue with M1.
- **L2 Follow along the line.** * If you can move the queen along its rank or
  file to a square guarded by our king or a square not attacked by Black,
  reducing its king distance to the cage lock square of the one-line cage and retaining
  the one-line cage with the same corner, do so, reducing that distance as
  much as possible - Then after any Black move, continue with L1.
- **L3 Approach the support mating square.** Move our king to an available
  square outside the queen quarter cage with the smallest king
  distance to the support mating square. If our king is already on the
  support mating square, move it to an available square outside the queen quarter cage
  at king distance one from the support mating square - Then after any Black
  move, continue with L1.

### Phase five: mate

**Enter if:** the final cage is present.

**Exit state:** checkmate.

Use the support mating square and mating square of the final cage.
- **M1 Reach the support mating square.** If our king is not on the support
  mating square, move it to an available square outside the queen quarter cage with the
  smallest king distance to the support mating square - Then after any
  Black move, continue with M1.
- **M2 Mate.** * Move the queen to the mating square. This is mate.

## Explanation

### Phase zero A: corner opposition

ZA1 supplies any mate in one. This phase is checked before phase zero B,
including when the queen is also at knight distance from Black.

### Phase zero B: corner finish

ZB1 shifts the queen to the cage lock square on its rank or file when the
line is clear. Black's corner has two cage lock squares; with the queen a
knight's move from the corner, exactly one of them lies on the queen's rank
or file.
Otherwise ZB2 and ZB3 complete the existing two-move preparation, remembering
Black's starting corner. After Black replies to ZB1 or ZB3, continue directly
with ZB4. The final cage is then present; no phase-five entry check is needed.
ZB4 and ZB5 use the same moves as M1 and M2, but keep this startup finish
inside phase zero B until mate. Both phase-zero parts are used only at startup.

For example, with Black's starting corner a8:

- In **ZB1**, Qc7 goes to d7 if d7 and d8 are unoccupied; Qb6 goes to b5
  if b5 and a5 are unoccupied.
- In **ZB2**, if our king blocks the corresponding line, Qc7 or Qb6 goes
  to c6.
- In **ZB3**, from c6, the queen goes to b5 if our king occupies d7 or d8,
  or to d7 if our king occupies b5 or a5. This is the other cage lock
  square, whose line our king does not block.

### Reach the final cage before mating

With Kc6/Qf7 against Kd8, L1 does not allow Qd7 because it would not retain
the queen quarter cage. Follow the method instead:

1. Kb6 (L3) Kc8 2. Qe7 (L2) Kb8 3. Qd7 (L1) Ka8 4. Qb7# (M2).

The [example game](examples/kqk-quarter-final-cage-before-mate.pgn) is available as PGN.

### The queen is never a knight's move from the queen quarter cage's corner

Queen quarter cage size includes the queen's bordering rank and file and the queen's own
square. With the queen a knight's move from the block's corner, the block
has two by three or three by two squares. Its interior contains only two
squares. Such a block can only stand in a corner.

There are two situations. If Black's king is in the corner, the queen leaves it
no legal move. With Black to move, this is stalemate. If Black's king is on the
other interior square, the queen gives check. Its only legal reply is to enter
the corner, where it has no move on its following turn while the queen stays
fixed and our king remains outside the queen quarter cage. Another queen move is
needed; a king move outside the queen quarter cage would stalemate. These blocks
are therefore not queen quarter cages, so no rule that makes, keeps or shrinks a
queen quarter cage produces them. They occur only in starting positions, where
phase zero handles them.

The complete list of queen and Black-king placements is:

- **a8 corner:** Qc7 with Ka8 or Kb8; Qb6 with Ka8 or Ka7.
- **h8 corner:** Qf7 with Kh8 or Kg8; Qg6 with Kh8 or Kh7.
- **a1 corner:** Qc2 with Ka1 or Kb1; Qb3 with Ka1 or Ka2.
- **h1 corner:** Qf2 with Kh1 or Kg1; Qg3 with Kh1 or Kh2.

Our king satisfies the geometric queen quarter cage definition by standing outside the
whole block. The individual queen-moving rules state their safety conditions.

R2's one-square orthogonal move towards Black shrinks the rectangle while
keeping the queen quarter cage's corner. Our king remains outside the smaller
rectangle. Reaching Black's rank or file would lose the queen quarter cage;
crossing it would change its corner. With Ka1/Qb1 against Kd2, Qb2+ reaches
Black's rank and loses the queen quarter cage, so R2 excludes it.
