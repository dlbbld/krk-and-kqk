# The KQK knight push method

Development instructions. The controller implements them; the document
model still describes the earlier Knight Approach baseline. The complete
check finds positions that do not reach mate, so this method is not yet
complete.

## Plan of play

1. Build a queen quarter cage.
2. Shrink the queen quarter cage as much as possible.
3. Select rank or file play and push to the final cage.
4. Bring our king to support the mate, then mate.

## The words

### Distances and squares

**King distance (Chebyshev distance).** Compare the file and rank differences.
Use the greater number; if they are equal, use that value.

**Square guarded by our king.** A square next to our king, including
diagonally.

**Available square.** A square to which the named piece can legally move.

**Free corner.** An unoccupied board corner.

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

Note: This exclusion avoids stalemate, an immediate draw. With the queen a
knight's move from the block's corner, Black's king in that corner has no legal
move.

**Queen quarter cage size.** The number of squares in the queen quarter cage. A
smaller queen quarter cage has fewer squares.

**Queen one-rank quarter cage.** A queen quarter cage whose squares lie on exactly two ranks.

**Queen one-file quarter cage.** A queen quarter cage whose squares lie on exactly two files.

**Queen one-line quarter cage.** A queen one-rank quarter cage or a queen one-file quarter cage.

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

**Note:** This instruction skeleton's move availability and mating bound have
not yet been verified. We assume that the half-move clock is zero in the
starting position.

### Phase one: build a queen quarter cage

**Enter if:** there is no queen quarter cage.

**Exit state:** a queen quarter cage.
- **C1 Build a queen quarter cage.** If a queen move to a square guarded by our
  king or a square not attacked by the black king can build a queen quarter
  cage, play it - Then if this move produces mate, we are finished. Otherwise,
  after any Black move, proceed to phase two.
- **C2 Reach an empty edge line.** If the queen is neither in a corner nor on an
  empty edge line, move it to any empty edge line, to a square not attacked by
  the black king, including a corner of that line, whether the other edge line
  through the corner is empty or occupied by either king - Then after Black's
  move, if there is a queen quarter cage, proceed to phase two. Otherwise,
  continue with C1.
- **C3 Reach a corner.** Move the
  queen to any free corner not attacked by the black king - Then after any Black
  move, continue with C1.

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

### Phase three: select rank or file

**Enter if:** there is a queen quarter cage and no final cage, and no playing
direction has been chosen.

**Exit state:** the final cage.

#### Select rank or file

Select the playing direction:

- If the queen quarter cage spans fewer ranks than files, choose rank play.
- If the queen quarter cage spans fewer files than ranks, choose file play.
- Otherwise, choose either rank play or file play.

Keep the chosen rank or file play. This selection plays no move. On the same
turn, follow the instructions for the chosen direction.

#### Rank instructions

- **FR1 Make the queen one-line quarter cage.** * If there is no queen
  one-line quarter cage and the queen can create one by moving one square
  along its rank, file or diagonal to a square guarded by our king or a square
  not attacked by Black, create the smallest such queen quarter cage - Then
  after any Black move, continue with M1 if there is a final cage; otherwise
  continue with FR1.
- **FR2 Reach knight distance.** If the queen can move to knight distance from
  Black's king, keeping a queen quarter cage with the same corner and reducing
  the number of ranks it spans or keeping that number unchanged, play it -
  Then if after White's move there is a final cage, after any Black move,
  continue with M1. Otherwise, after any Black move, continue with FR1.
- **FR3 Invert from an edge file.** If the queen stands on an edge file and
  Black's king is at knight distance, move the queen along its rank to another
  square at knight distance from Black's king - Then after any Black move,
  continue with FR1.

Note: FR3 creates a queen quarter cage at the corner horizontally opposite
the previous queen quarter cage's corner.

- **FR4 Approach the queen.** If our king is not at king distance one from the
  queen, move our king to a square outside the queen quarter cage and not on a
  cage lock square of its corner that reduces its king distance to the queen -
  Then after any Black move, continue with FR1.
- **FR5 Stay next to the queen.** Our king is at king distance one from the
  queen. Move our king to another square outside the queen quarter cage and
  not on a cage lock square of its corner that is also at king distance one
  from the queen - Then after any Black move, continue with FR1.

#### File instructions

- **FF1 Make the queen one-line quarter cage.** * If there is no queen
  one-line quarter cage and the queen can create one by moving one square
  along its file, rank or diagonal to a square guarded by our king or a square
  not attacked by Black, create the smallest such queen quarter cage - Then
  after any Black move, continue with M1 if there is a final cage; otherwise
  continue with FF1.
- **FF2 Reach knight distance.** If the queen can move to knight distance from
  Black's king, keeping a queen quarter cage with the same corner and reducing
  the number of files it spans or keeping that number unchanged, play it -
  Then if after White's move there is a final cage, after any Black move,
  continue with M1. Otherwise, after any Black move, continue with FF1.
- **FF3 Invert from an edge rank.** If the queen stands on an edge rank and
  Black's king is at knight distance, move the queen along its file to another
  square at knight distance from Black's king - Then after any Black move,
  continue with FF1.

Note: FF3 creates a queen quarter cage at the corner vertically opposite
the previous queen quarter cage's corner.

- **FF4 Approach the queen.** If our king is not at king distance one from the
  queen, move our king to a square outside the queen quarter cage and not on a
  cage lock square of its corner that reduces its king distance to the queen -
  Then after any Black move, continue with FF1.
- **FF5 Stay next to the queen.** Our king is at king distance one from the
  queen. Move our king to another square outside the queen quarter cage and
  not on a cage lock square of its corner that is also at king distance one
  from the queen - Then after any Black move, continue with FF1.

### Phase four: mate

**Enter if:** the final cage is present.

**Exit state:** checkmate.

Use the support mating square and mating square of the final cage.
- **M1 Reach the support mating square.** If our king is not on the support
  mating square, move it to an available square outside the queen quarter cage
  with the smallest king distance to the support mating square, even if it is
  not closer than now - Then after any Black move, continue with M1.
- **M2 Mate.** * Move the queen to the mating square. This is mate.

## Explanations

### Phase three: the edge-file inversion in rank play

With our queen on a5 and Black's king on b7, FR3 moves the queen along its rank
to c5. The queen remains at knight distance, and the queen quarter cage's corner
changes horizontally from h8 to a8. FF3 is the reflected file-play instruction:
its queen move is along the file and changes the corner vertically.
