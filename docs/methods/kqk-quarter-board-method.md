# The KQK quarter-board method

## Plan of play

1. Build a queen quarter cage.
2. Shrink it to one line, then confine Black to two neighbouring edge squares.
3. Bring our king to support the mate, then mate.

## The words

### Distances and squares

**King distance (Chebyshev distance).** Compare the file and rank differences.
Use the greater number; if they are equal, use that value.

**Square guarded by our king.** A square next to our king, including
diagonally.

**Available square.** A square to which the named piece can legally move.

### Queen quarter cages

**Queen quarter cage.** Consider the rectangular blocks of board squares whose
opposite corners are the queen's square and a board corner, including both. We
call such a block a queen quarter cage when Black's king occupies a square of
the block that is not on the queen's rank or file, our king is outside the whole
block, and the queen is not a knight's move from the block's corner. The block's
board corner is the queen quarter cage's corner.

Note: This exclusion avoids stalemate, an immediate draw. With the queen a
knight's move from the block's corner, Black's king in that corner has no legal
move.

**Queen quarter cage size.** The number of squares in the queen quarter cage. A
smaller queen quarter cage has fewer squares.

**Queen one-rank quarter cage.** A queen quarter cage whose squares lie on exactly two ranks.

**Queen one-file quarter cage.** A queen quarter cage whose squares lie on exactly two files.

**Queen one-line quarter cage.** A queen one-rank quarter cage or a queen one-file quarter cage.

**Queen shrink targets.** They exist only when there is a queen quarter cage.
They are the square next to the queen on its rank, towards the queen quarter
cage's corner, when the queen quarter cage has more than two files, and
the square next to the queen on its file, towards the queen quarter cage's
corner, when the queen quarter cage has more than two ranks. There may
be one or two targets. Always determine them from the current position.

**Final cage.** A queen quarter cage with our queen on a cage lock square of
its corner.

### Finishing squares

**Cage lock squares.** Each corner has two, listed in the table.

**Cage lock square of a queen one-line quarter cage.** For a queen one-rank quarter cage, the cage lock
square of its corner on the queen's rank. For a queen one-file quarter cage, the one on the
queen's file.

**Support mating square.** The square in the table row of the queen one-line quarter cage's
cage lock square. It is a knight's move from the corner.

**Mating square.** The square diagonally next to the corner.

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

Rule numbers identify the phase and the rule within it: **1.1** is the first
rule of phase one. **R** and **F**, where present, identify rank and file play.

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

### Phase one: build the queen quarter cage

**Enter if:** there is no queen quarter cage.

**Exit state:** a queen quarter cage.
- **1.1 Build with the queen.** If the queen can move to a square guarded by our
  king or a square not attacked by Black, making a queen quarter cage, play it -
  Then if this move produces mate, we are finished. Otherwise, after any Black
  move, proceed to phase four if there is a queen one-line quarter cage;
  otherwise proceed to phase two.
- **1.2 Enter an empty edge line.** If the queen is not on an empty edge line and
  can move to an empty edge line where the black king does not attack it, move
  it to any such square, including a corner of that line, whether the other edge
  line through the corner is empty or occupied by either king - Then after
  Black's move, if there is a queen quarter cage, proceed to phase two.
  Otherwise, continue with 1.1.
- **1.3 Go to a corner.** If the queen is not in a corner, move it to a corner
  where the black king does not attack it - Then after any Black move, continue
  with 1.1.
- **1.4 Go to another corner.** Move
  the queen to another corner where the black king does not attack it - Then
  after any Black move, continue with 1.1.

### Phase two: shrink the queen quarter cage as much as possible

**Enter if:** there is a queen quarter cage and a queen move to a square guarded
by our king or a square not attacked by Black can make a smaller queen quarter
cage with the same corner.

**Exit state:** a smaller queen quarter cage.
- **2.1 Shrink as much as possible.** Move the queen along its rank, file or
  diagonal to a square guarded by our king or a square not attacked by Black
  to make the smallest queen quarter cage available with the same corner -
  Then if this move produces mate, we are finished. Otherwise, after any
  Black move, proceed to phase three.

### Phase three: reduce the queen quarter cage to one line

**Enter if:** there is no queen one-line quarter cage.

**Exit state:** a queen one-line quarter cage, possibly already the final cage.
- **3.1 Make the queen one-line quarter cage.** * If the queen can create a queen one-line quarter cage by
  moving one square along its rank, file or diagonal to a square guarded by our
  king or a square not attacked by Black, create the smallest such queen quarter
  cage - Then after any Black move, continue with 5.1 if there is a final cage;
  otherwise continue with 4.1.
- **3.2 Shrink by one square.** If you can move the queen one square along its
  rank or file towards Black, to a square guarded by our king or a square not
  attacked by Black, retaining the queen quarter cage with the same corner, do
  so - Then after any Black move, continue with 3.1.
- **3.3 Approach a queen shrink target.** If our king is at king distance
  greater than one from both queen shrink targets, then if one is nearer by
  king distance, choose the nearer one as the target. Otherwise, choose either
  of the two as the target. Move our king to a square outside the queen quarter
  cage that reduces its king distance to that target - Then after any Black
  move, continue with 3.1.
- **3.4 Keep supporting a queen shrink target.**
  Our king is at king distance one from a queen shrink target. Move our king
  to another square outside the queen quarter cage that continues to guard
  the same queen shrink target - Then after any Black move, continue with 3.1.

### Phase four: reach the final cage

**Enter if:** there is a queen one-line quarter cage that is not the final cage.

**Exit state:** the final cage.
- **4.1 Reach the cage lock square.** * If you can move the queen to the cage
  lock square of the queen one-line quarter cage, the square is guarded by our
  king or not attacked by Black, and the move makes the final cage, do so -
  Then after any Black move, continue with 5.1.
- **4.2 Follow along the line.** * With a queen one-rank quarter cage, the line
  is the queen's rank; otherwise the cage is a queen one-file quarter cage, and
  the line is the queen's file. If you can move the queen along that line to a
  square that reduces its king distance to the cage lock square, keeps a queen
  quarter cage with the same corner, and is guarded by our king or not attacked
  by Black, do so, choosing the square that reduces that distance most - Then
  after any Black move, continue with 4.1.
- **4.3 Approach the support mating square.** If our king is not on the support
  mating square, move it to an available square outside the queen quarter cage
  with the smallest king distance to the support mating square, even if it is
  not closer than now - Then after any Black move, continue with 4.1.
- **4.4 Temporarily leave the support mating square.** Move our king from the
  support mating square to an available square outside the queen quarter cage
  at king distance one from it - Then after any Black move, continue with 4.1.

### Phase five: mate

**Enter if:** the final cage is present.

**Exit state:** checkmate.

Use the support mating square and mating square of the final cage.
- **5.1 Reach the support mating square.** If our king is not on the support
  mating square, move it to an available square outside the queen quarter cage
  with the smallest king distance to the support mating square, even if it is
  not closer than now - Then after any Black move, continue with 5.1.
- **5.2 Mate.** * Move the queen to the mating square. This is mate.

## Explanation

### Reach the final cage before mating

With Kc6/Qf7 against Kd8, 4.1 does not allow Qd7 because it would not make
the final cage: Black's king stands on the queen's file. Follow the method
instead:

1. Kb6 (4.3) Kc8 2. Qe7 (4.2) Kb8 3. Qd7 (4.1) Ka8 4. Qb7# (5.2).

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
phase one handles them.

The complete list of queen and Black-king placements is:

- **a8 corner:** Qc7 with Ka8 or Kb8; Qb6 with Ka8 or Ka7.
- **h8 corner:** Qf7 with Kh8 or Kg8; Qg6 with Kh8 or Kh7.
- **a1 corner:** Qc2 with Ka1 or Kb1; Qb3 with Ka1 or Ka2.
- **h1 corner:** Qf2 with Kh1 or Kg1; Qg3 with Kh1 or Kh2.

Our king satisfies the geometric queen quarter cage definition by standing outside the
whole block. The individual queen-moving rules state their safety conditions.

3.2's one-square orthogonal move towards Black shrinks the rectangle while
keeping the queen quarter cage's corner. Our king remains outside the smaller
rectangle. Reaching Black's rank or file would lose the queen quarter cage;
crossing it would change its corner. With Ka1/Qb1 against Kd2, Qb2+ reaches
Black's rank and loses the queen quarter cage, so 3.2 excludes it.
