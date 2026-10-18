# KRK half-board

### The words

**King distance (Chebyshev distance)** is the larger of the file difference
and the rank difference.

**Moving our king towards a square.** Take one step towards it along the
shared rank or file. If neither is shared, take a diagonal step that reduces
both differences. This reduces the king distance. Keep our king on its side
of the rook's rank or file, outside the cage.

**Rank cage.** When the black king is on one side of the rook's rank and
our king is on the other, the ranks on the black king's side form a **rank
cage**. Its **depth** is the number of those ranks, **not counting the rook's
rank**. For example, with the rook on rank 7 and the black king on rank 8,
the rank cage has depth one.

**File cage.** When the black king is on one side of the rook's file and
our king is on the other, the files on the black king's side form a **file
cage**. Its **depth** is the number of those files, **not counting the rook's
file**. For example, with the rook on the g-file and the black king on the
h-file, the file cage has depth one.

A **cage** is a rank cage or a file cage. Its **depth** is the rank-cage
depth or file-cage depth, respectively. **Smaller** means a smaller depth.
Both cages can exist in the same position.

With White to move, nothing more is needed. With Black to move, that is after
our move, it is a cage only if the black king cannot capture the rook.

**Opposition.** The kings share a rank or file with one square between them.
In rank play they share a file; in file play they share a rank.

**An empty edge rank or edge file** is one of the four outer lines — **rank 1,
rank 8, the a-file, the h-file** — with **neither king standing on it**.  No
other line counts: not the b-file, not rank 2, however empty they are.

**King target square**, used in the king-approach and waiting rules:

- **For rank play:** on the rank immediately next to the rook's rank on our
  king's side, a knight's move from the black king, towards file h if Black
  is on files a–d, or towards file a if Black is on files e–h.
- **For file play:** on the file immediately next to the rook's file on our
  king's side, a knight's move from the black king, towards rank 8 if Black
  is on ranks 1–4, or towards rank 1 if Black is on ranks 5–8.

### Instructions

We play White's king and rook against Black's king, with White to move,
in any legal position.

#### How to perform the instructions

Start with phase zero. Enter a phase if its entry condition holds;
otherwise skip it.

Use the first rule in the phase that supplies a candidate. If it supplies
several candidates, any may be chosen.

**Note:** The instructions are designed so that, in phases that play moves,
one pass through the rules always provides a move. We assume that the
half-move clock is zero in the starting position. Following the rules leads
to mate within 50 White moves, whichever permitted candidates and Black
replies are chosen.

#### Phase zero

- **Q1 Corner mate — kings sharing a rank.** If the black king is in a
  corner, our king is on the same rank with one square between them, and
  our rook is on the neighbouring rank, play the following sequence.
  Keep our king where it is, and wait for Black's reply after each of the
  first two moves.

  1. Move the rook along its file **one rank farther from the rank on which the
     two kings stand**.
  2. Move the rook along its rank **one file farther from the black king's
     file**.  If that would leave the board, move it one file the other way
     instead.
  3. Move the rook along its rank onto the **black king's file**.  That is mate.

  Otherwise check Q2.

- **Q2 Corner mate — kings sharing a file.** If the black king is in a
  corner, our king is on the same file with one square between them, and
  our rook is on the neighbouring file, play the following sequence.
  Keep our king where it is, and wait for Black's reply after each of the
  first two moves.

  1. Move the rook along its rank **one file farther from the file on which the
     two kings stand**.
  2. Move the rook along its file **one rank farther from the black king's
     rank**.  If that would leave the board, move it one rank the other way
     instead.
  3. Move the rook along its file onto the **black king's rank**.  That is mate.

  Otherwise proceed to phase one.

#### Phase one: build a cage

**Enter if:** there is no cage.

**Result:** a cage.

- **B1 Cage now.** If the rook can make a cage, move it to make the smallest
  rank cage or the smallest file cage; which of the two is free - Then after
  any Black move, proceed to phase two.

- **B2 Enter an edge line.** The rook is neither on an empty edge rank or file
  nor in a corner: move it to any square on an empty edge rank or file where
  the black king does not attack it - Then
  after any Black move, continue with B1.
- **B3 Go to a corner.** The rook is not in a corner: move it to a corner
  where the black king does not attack it - Then after any Black move,
  continue with B1.
- **B4 Go to another corner.** Move the rook to another corner where the black
  king does not attack it - Then after any Black move, continue with B1.

#### Phase two: select rank or file

**Enter if:** there is a cage.

**Result:** rank or file play chosen.

- **S1 Choose rank.** If only a rank cage exists, choose rank play - Then
  proceed to phase three without making a move.
- **S2 Choose file.** If only a file cage exists, choose file play - Then
  proceed to phase three without making a move.
- **S3 Choose either.** If both cages exist, choose rank or file play - Then
  proceed to phase three without making a move.

#### Phase three: shrink the cage and mate

**Enter if:** rank or file play chosen.

**Result:** mate.

Keep the chosen rank or file play.

If you have chosen rank play, follow the rank instructions below.
For file play, follow the file instructions below.

##### Rank Instructions

- **FR1 Tighten cage.** If you can tighten the rank cage by moving the rook to
  a square the black king does not attack, do so as far as possible - Then
  after any Black move, continue with FR1.
- **FR2 Tighten cage square attacked.**  The rook could move one square to
  tighten the cage, but it would then be attacked.  In this case, again move
  the rook to the end of the rank farther from the black king - Then after
  any Black move, continue with FR1.
- **FR3 Evade rook.**  The black king attacks the rook (it does not matter
  whether our own king guards it or not): the rook goes to the end of the rank
  **farther from the black king** - Then after any Black move, continue with FR1.
- **FR4 Check.** If the kings stand in opposition, move the rook along its
  file onto the black king's rank to check. A check on rank 1 or rank 8 is
  mate. If the check is on another rank, then after any Black move,
  continue with FR3.
- **FR5 King approach.** If our king is not on the king target square, move
  it towards that square - Then after any Black move, continue with FR1.
- **FR6 Wait.** Move the rook along its rank to the edge file furthest from
  the black king. If it is already on that file, move it one square inward
  instead - Then after any Black move, continue with FR1.

##### File Instructions

- **FF1 Tighten cage.** If you can tighten the file cage by moving the rook to
  a square the black king does not attack, do so as far as possible - Then
  after any Black move, continue with FF1.
- **FF2 Tighten cage square attacked** (never increases distance to mate).
  The rook could move one square to tighten the cage, but it would then be
  attacked. In this case, again move
  the rook to the end of the file farther from the black king - Then after
  any Black move, continue with FF1.
- **FF3 Evade rook.**  The black king attacks the rook (it does not matter
  whether our own king guards it or not): the rook goes to the end of the file
  **farther from the black king** - Then after any Black move, continue with FF1.
- **FF4 Check.** If the kings stand in opposition, move the rook along its
  rank onto the black king's file to check. A check on the a-file or h-file
  is mate. If the check is on another file, then after any Black move,
  continue with FF3.
- **FF5 King approach.** If our king is not on the king target square, move
  it towards that square - Then after any Black move, continue with FF1.
- **FF6 Wait.** Move the rook along its file to the edge rank furthest from
  the black king. If it is already on that rank, move it one square inward
  instead - Then after any Black move, continue with FF1.
