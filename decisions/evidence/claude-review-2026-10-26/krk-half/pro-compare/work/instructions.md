# KRK half-board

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

**Bordering edge.** An edge rank or file meeting at Black's corner.

**Inward.** Away from the specified board edge or edges, towards the board's
interior.

### Half cages

**Rank cage.** When the black king is on one side of the rook's rank and our
king is on the other, the ranks on the black king's side form a rank cage.

**File cage.** When the black king is on one side of the rook's file and our
king is on the other, the files on the black king's side form a file cage.

**Half cage.** A rank cage or a file cage.

**Depth.** For a rank cage, the number of ranks on the black king's side, not
counting the rook's rank. For a file cage, the number of files on the black
king's side, not counting the rook's file. A smaller half cage has a smaller
depth.

**Tightening a half cage.** Reducing its depth.

### Edges

**Empty edge line.** One of the four outer lines - rank 1, rank 8, the a-file
or the h-file - with neither king standing on it.

### King approach

**King approach square.** For rank play: defined only when Black is on the
rank immediately next to the rook's rank. It lies on the rank
immediately next to the rook's rank on our king's side, a knight's move from
the black king, towards file h if Black is on files a-d, or towards file a if
Black is on files e-h.

For file play: defined only when Black is on the file immediately next to the
rook's file. It lies on the file immediately next to the rook's file on
our king's side, a knight's move from the black king, towards rank 8 if Black
is on ranks 1-4, or towards rank 1 if Black is on ranks 5-8.

**Moving our king towards a square.** Step towards it along the shared rank or
file. If neither is shared, step diagonally, reducing both coordinate
differences.

## How to play

### Instructions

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

**Enter if:** Black's king is in a corner, the kings are in opposition
along a bordering edge, and our rook stands on the neighbouring rank or
file parallel to that edge.

**Exit state:** mate.
- **Z1 Corner mate — kings sharing a rank.** If the kings share a rank, play the
  following sequence.
  Keep our king where it is, and wait for Black's reply after each of the
  first two moves.

  1. Move the rook along its file **one rank farther from the rank on which the
     two kings stand**. *
  2. Move the rook along its rank **one file farther from the black king's
     file**.  If that would leave the board, move it one file the other way
     instead. *
  3. Move the rook along its rank onto the **black king's file**.  That is mate. *
- **Z2 Corner mate — kings sharing a file.** If the kings share a file, play the
  following sequence.
  Keep our king where it is, and wait for Black's reply after each of the
  first two moves.

  1. Move the rook along its rank **one file farther from the file on which the
     two kings stand**. *
  2. Move the rook along its file **one rank farther from the black king's
     rank**.  If that would leave the board, move it one rank the other way
     instead. *
  3. Move the rook along its file onto the **black king's rank**.  That is mate. *

#### Phase one: build a half cage

**Enter if:** there is no half cage.

**Exit state:** a half cage.
- **B1 Half cage now.** If the rook can make a half cage by moving to a square that
  the black king does not attack or that our king guards, consider these
  moves:

  - If only rank cages can be made, make the smallest rank cage.
  - If only file cages can be made, make the smallest file cage.
  - If both rank and file cages can be made, make either the smallest
    rank cage or the smallest file cage.

  Then after any Black move, proceed to phase two.
- **B2 Enter an empty edge line.** If the rook is not on an empty edge line
  and can move to an empty edge line where the black king does not attack
  it, move it to any such square - Then
  after any Black move, continue with B1.
- **B3 Go to a corner.** The rook is not in a corner: move it to a corner
  where the black king does not attack it - Then after any Black move,
  continue with B1.
- **B4 Go to another corner.** Move the rook to another corner where the black
  king does not attack it - Then after any Black move, continue with B1.

#### Phase two: shrink the half cage and mate

**Enter if:** there is a half cage.

**Exit state:** mate.

##### Select rank or file

Before your first move in this phase, select the playing direction:

- If only a rank cage exists, choose rank play.
- If only a file cage exists, choose file play.
- If both half cages exist, choose either direction.

Keep the chosen rank or file play. On the same turn, follow the rank or
file instructions below and make a move.

##### Rank Instructions
- **FR1 Tighten the half cage.** * If you can tighten the rank cage by moving
  the rook to a square the black king does not attack, do so as far as possible
  - Then after any Black move, continue with FR1.
- **FR2 Half-cage tightening square attacked.** * If moving the rook one square along
  its file towards Black would tighten the half cage, but that square is attacked,
  move the rook along its rank to the edge file farthest from the black
  king's file - Then after any Black move, continue with FR1.
- **FR3 Evade rook.** *  The black king attacks the rook (it does not matter
  whether our own king guards it or not): the rook goes along its rank to the
  edge file **farthest from the black king's file** - Then after any Black
  move, continue with FR1.
- **FR4 Check.** * If the kings stand in opposition, move the rook along its
  file onto the black king's rank to check. A check on rank 1 or rank 8 is
  mate. If the check is on another rank, then after any Black move,
  continue with FR1.
- **FR5 King approach.** * If our king is not on the king approach square, move
  it towards that square - Then after any Black move, continue with FR1.
- **FR6 Wait.** * Move the rook along its rank to the edge file farthest from
  the black king's file. If it is already on that file, move it one square
  inward instead - Then after any Black move, continue with FR1.

##### File Instructions
- **FF1 Tighten the half cage.** * If you can tighten the file cage by moving
  the rook to a square the black king does not attack, do so as far as possible
  - Then after any Black move, continue with FF1.
- **FF2 Half-cage tightening square attacked.** * If moving the rook one square along
  its rank towards Black would tighten the half cage, but that square is attacked,
  move the rook along its file to the edge rank farthest from the black
  king's rank - Then after any Black move, continue with FF1.
- **FF3 Evade rook.** *  The black king attacks the rook (it does not matter
  whether our own king guards it or not): the rook goes along its file to the
  edge rank **farthest from the black king's rank** - Then after any Black
  move, continue with FF1.
- **FF4 Check.** * If the kings stand in opposition, move the rook along its
  rank onto the black king's file to check. A check on the a-file or h-file
  is mate. If the check is on another file, then after any Black move,
  continue with FF1.
- **FF5 King approach.** * If our king is not on the king approach square, move
  it towards that square - Then after any Black move, continue with FF1.
- **FF6 Wait.** * Move the rook along its file to the edge rank farthest from
  the black king's rank. If it is already on that rank, move it one square
  inward instead - Then after any Black move, continue with FF1.
