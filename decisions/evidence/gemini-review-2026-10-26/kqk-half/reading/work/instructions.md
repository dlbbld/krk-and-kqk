# KQK half-board

## Plan of play

1. Build a half cage.
2. Shrink it until mate.

## The words

### Distances and squares

**King distance (Chebyshev distance).** Compare the file and rank differences.
Use the greater number; if they are equal, use that value.

**Opposition.** The kings share a rank or file with one square between them.

In rank play the kings share a file; in file play they share a rank.

**Square guarded by our king.** A square next to our king, including
diagonally.

**Available square.** A square to which the named piece can legally move.

**Inward.** Away from the specified board edge or edges, towards the board's
interior.

**Queen knight distance.** Our queen is two squares along a rank and one along
a file from the black king, or two along a file and one along a rank. We also
say the queen is at knight distance from Black.

### Half cages

**Rank cage.** When the black king is on one side of the queen's rank and our
king is on the other, the ranks on the black king's side form a rank cage.

**File cage.** When the black king is on one side of the queen's file and our
king is on the other, the files on the black king's side form a file cage.

**Half cage.** A rank cage or a file cage.

**Depth.** For a rank cage, the number of ranks on the black king's side, not
counting the queen's rank. For a file cage, the number of files on the black
king's side, not counting the queen's file. A smaller half cage has a smaller
depth.

**Tightening a half cage.** Reducing its depth.

### Queen quarter cages

**Queen quarter cage.** Consider the rectangular blocks of board squares whose
opposite corners are the queen's square and a board corner, including both. We
call such a block a queen quarter cage when Black's king occupies a square of
the block that is not on the queen's rank or file, our king is outside the whole
block, and the queen is not a knight's move from the block's corner. The block's
board corner is the queen quarter cage's corner.

**One-line cage.** A queen quarter cage with exactly one interior rank or
exactly one interior file. The queen's rank and file are not counted.

**One-rank cage.** A one-line cage with exactly one interior rank.

**One-file cage.** A one-line cage with exactly one interior file.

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

### King approach

**King approach square.** For rank play: defined only when Black is on the
rank immediately next to the queen's rank. It lies on the rank
immediately next to the queen's rank on our king's side, a knight's move from
the black king, towards file h if Black is on files a-d, or towards file a if
Black is on files e-h.

For file play: defined only when Black is on the file immediately next to the
queen's file. It lies on the file immediately next to the queen's file
on our king's side, a knight's move from the black king, towards rank 8 if
Black is on ranks 1-4, or towards rank 1 if Black is on ranks 5-8.

**Moving our king towards a square.** Step towards it along the shared rank or
file. If neither is shared, step diagonally, reducing both coordinate
differences.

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

Remember Black's starting corner throughout this phase.

#### Prepare the final cage

Use the cage lock squares for Black's starting corner.
- **ZB1 Create the final cage.** * If the queen can move to a cage lock square
  for Black's starting corner, creating the final cage, do so - Then after any
  Black move, continue with ZB5.
- **ZB2 Prepare the queen.** * Move the queen to the square two diagonal steps
  inward from Black's starting corner - Then after any Black move, continue with ZB3.
- **ZB3 Create the final cage.** * If the queen can move to a cage lock square
  for Black's starting corner, creating the final cage, do so - Then after any
  Black move, continue with ZB5.
- **ZB4 Prepare with the king.** * Move our king one square along its file
  towards the queen's rank, or along its rank towards the queen's file - Then
  after any Black move, continue with ZB3.

#### Mate from the final cage

The queen quarter cage here is the final cage.

Use the support mating square and mating square from the table row matching
the cage lock square our queen stands on.
- **ZB5 Reach the support mating square.** If our king is not on the support
  mating square, move it to an available square outside the queen quarter cage with the
  smallest king distance to the support mating square - Then after any
  Black move, continue with ZB5.
- **ZB6 Mate.** * Move the queen to the mating square. This is mate.

### Phase one: build a half cage

**Enter if:** there is no half cage.

**Exit state:** a half cage, or checkmate.
- **B1 Half cage now.** First exclude queen destinations a knight's move from a
  corner if Black's king is in that corner or at king distance one from it.

  If the queen can make a half cage by moving to a remaining square that Black's
  king does not attack or that our king guards, then:

  - If only rank cages can be made, make the smallest rank cage.
  - If only file cages can be made, make the smallest file cage.
  - If both rank and file cages can be made, make either the smallest
    rank cage or the smallest file cage.

  Then if this move produces mate, we are finished. Otherwise, after any
  Black move, proceed to phase two.
- **B2 Enter an empty edge line.** If the queen is not on an empty edge line
  and can move to an empty edge line where the black king does not attack
  it, move it to any such square - Then after Black's move, if there is
  a half cage, proceed to phase two. Otherwise, continue with B1.
- **B3 Go to a corner.** The queen is not in a corner: move it to a corner
  where the black king does not attack it - Then after any Black move,
  continue with B1.
- **B4 Go to another corner.** Move the queen to another corner where the black
  king does not attack it - Then after any Black move, continue with B1.

### Phase two: shrink the half cage and mate

**Enter if:** there is a half cage.

**Exit state:** mate.

#### Select rank or file

Before your first move in this phase, select the playing direction:

- If only a rank cage exists, choose rank play.
- If only a file cage exists, choose file play.
- If both half cages exist, choose either direction.

Keep the chosen rank or file play. On the same turn, follow the rank or
file instructions below and make a move.

#### Rank instructions
- **FR1 Tighten the half cage.** If the queen can tighten the rank cage by moving
  to an unattacked square, without moving to knight distance from Black
  when Black is in a corner, do so as far as possible. Diagonal queen
  moves are allowed - Then after any Black move, continue with FR1.
- **FR2 Half-cage tightening square attacked.** * Moving the queen one square along
  its file towards Black would tighten the half cage, but that square is attacked:
  move the queen along its rank to the edge file farthest from the black
  king's file - Then after any Black move, continue with FR1.
- **FR3 Diagonal check.** * If the kings stand in opposition on an edge file,
  Black's king is one square from a corner, and the queen is two squares
  diagonally inward from that corner, move the queen one square diagonally
  onto Black's rank, away from Black's file - Then after any Black move,
  continue with FR1.
- **FR4 Straight check.** * If the kings stand in opposition, move the queen
  one square along its file onto Black's rank to check. A check on rank 1
  or rank 8 is mate. If the check is on another rank, then after any Black
  move, continue with FR1.
- **FR5 King approach.** * If our king is not on the king approach square, move
  it towards that square - Then after any Black move, continue with FR1.
- **FR6 Wait.** * Move the queen along its rank to the edge file farthest
  from the black king's file. If already there, move it one square inward
  instead - Then after any Black move, continue with FR1.

#### File instructions
- **FF1 Tighten the half cage.** If the queen can tighten the file cage by moving
  to an unattacked square, without moving to knight distance from Black
  when Black is in a corner, do so as far as possible. Diagonal queen
  moves are allowed - Then after any Black move, continue with FF1.
- **FF2 Half-cage tightening square attacked.** * Moving the queen one square along
  its rank towards Black would tighten the half cage, but that square is attacked:
  move the queen along its file to the edge rank farthest from the black
  king's rank - Then after any Black move, continue with FF1.
- **FF3 Diagonal check.** * If the kings stand in opposition on an edge rank,
  Black's king is one square from a corner, and the queen is two squares
  diagonally inward from that corner, move the queen one square diagonally
  onto Black's file, away from Black's rank - Then after any Black move,
  continue with FF1.
- **FF4 Straight check.** * If the kings stand in opposition, move the queen
  one square along its rank onto Black's file to check. A check on the a-file
  or h-file is mate. If the check is on another file, then after any Black
  move, continue with FF1.
- **FF5 King approach.** * If our king is not on the king approach square, move
  it towards that square - Then after any Black move, continue with FF1.
- **FF6 Wait.** * Move the queen along its file to the edge rank farthest
  from the black king's rank. If already there, move it one square inward
  instead - Then after any Black move, continue with FF1.
