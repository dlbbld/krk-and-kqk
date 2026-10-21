# The KQK half-board method

## Plan of play

1. Build a half-board cage.
2. Shrink it until mate.

## The words

### Distances

**King distance.** The larger of the file difference and the rank difference.

**Queen knight distance.** The queen is two files and one rank, or one file
and two ranks, from Black's king.

**Opposition.** The kings share a rank or file with one square between them.
In rank play they share a file; in file play they share a rank.

### Cages

**Rank cage.** When the black king is on one side of the queen's rank and
our king is on the other, the ranks on the black king's side form a **rank
cage**. Its **depth** is the number of those ranks, **not counting the queen's
rank**. For example, with the queen on rank 7 and the black king on rank 8,
the rank cage has depth one.

**File cage.** When the black king is on one side of the queen's file and
our king is on the other, the files on the black king's side form a **file
cage**. Its **depth** is the number of those files, **not counting the queen's
file**. For example, with the queen on the g-file and the black king on the
h-file, the file cage has depth one.

A **cage** is a rank cage or a file cage. Its **depth** is the rank-cage
depth or file-cage depth, respectively. **Smaller** means a smaller depth.
**Tightening a cage** means reducing its depth.
Both cages can exist in the same position.

### Edges and finishing squares

**Empty edge line.** Rank 1, rank 8, the a-file or the h-file, occupied by
neither king.

**Corner finish.** In phase zero, remember the corner where Black started
that phase. The **cage lock square** is where our queen stays while our king
approaches.
The **support mating square** is where our king supports the final queen move.
The **mating square** is the square one step diagonally inward from the corner.
Their coordinates are:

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

Each corner has two cage lock squares. The **other cage lock square**
is the one in the other row for that corner. The **corner rectangle** extends
from the queen's rank and file to
the two board edges meeting at that corner. It includes the queen's rank
and file. Our king is **outside** it if it is beyond either queen line on
the side away from that corner.

**King approach square:**

- **For rank play:** defined only when Black is on the rank immediately next
  to the queen's rank. The target is on the rank immediately next to the queen's
  rank on our king's side, a knight's move from the black king, towards file h
  if Black is on files a--d, or towards file a if Black is on files e--h.
- **For file play:** defined only when Black is on the file immediately next
  to the queen's file. The target is on the file immediately next to the queen's
  file on our king's side, a knight's move from the black king, towards rank 8
  if Black is on ranks 1--4, or towards rank 1 if Black is on ranks 5--8.

**Moving our king towards a square.** Step towards it along the shared rank
or file. If neither is shared, step diagonally, reducing both coordinate
differences. Remain on our king's side of the chosen queen boundary.

## How to play

We play White's king and queen against Black's king, with White to move,
in any legal position.

### How to perform the instructions

Start with phase zero. Enter a phase if its entry condition holds;
otherwise skip it.

Check a phase's entry condition when starting the method or when told to
proceed to that phase. When an instruction names a rule, continue at that
rule, in the same or another phase, without rechecking the phase's entry
condition.

Use the first rule in the phase that supplies a candidate. If it supplies
several candidates, any may be chosen.

The notes about move choices describe positions reached by following the
method, when the named rule is used. They add no check for the player.

**Note:** The instructions are designed so that, in phases that play moves,
one pass through the rules always provides a move. We assume that the
half-move clock is zero in the starting position. Following the rules leads
to mate within 50 White moves, whichever permitted candidates and Black
replies are chosen.

### Phase zero: finish at a corner

**Enter if:** Black's king is in a corner and either the kings stand in
opposition or our queen is at knight distance from Black's king.

**Result:** mate.

Rotate or reflect the a8 examples for the other corners, using the cage lock
squares and support mating squares in the table.

- **Z1 Corner opposition mate.** If the kings stand in opposition, play
  any move that checkmates.
- **Z2 Shift the queen.** If the cage lock square is unoccupied, move the
  queen one square along its rank or file away from the corner, to that
  cage lock square. For Black on a8, move Qc7 to d7 or Qb6 to b5 - Then after
  any Black move, continue with Z5.

  **Note:** This rule allows exactly one move per White turn.

- **Z3 Leave the blocked line.** Our king occupies Z2's destination. Move
  the queen one square perpendicularly away from the nearer board edge.
  For Black on a8, move Qc7 to c6 or Qb6 to c6 - Then after any Black move,
  continue with Z4.

  **Note:** This rule allows exactly one move per White turn.

- **Z4 Complete the corner cage.** Move the queen diagonally to the other
  cage lock square: with Black's original corner a8, move Qc6 to b5 if Z2
  was blocked on d7, or to d7 if Z2 was blocked on b5 - Then after any
  Black move, continue with Z5.

  **Note:** This rule allows exactly one move per White turn.

- **Z5 Reach the support mating square.** If our king is not on the support
  mating square, move it to an available square outside the corner rectangle
  with the smallest king distance to the support mating square. Keep the
  queen on the cage lock square - Then after any Black move, continue with Z6
  if our king reached the support mating square; otherwise continue with Z5.
  If our king is already on the support mating square when entering this rule,
  continue with Z6 without making a move.
- **Z6 Corner mate.** Move the queen to the mating square.

  **Note:** This rule allows exactly one move per White turn.

### Phase one: build a cage

**Enter if:** there is no cage.

**Result:** a cage.

- **B1 Cage now.** If the queen can make a cage by moving to a square that
  the black king does not attack or that our king guards, consider these
  moves.
  If Black's king is in a corner, exclude queen destinations at knight
  distance from it before choosing the smallest cage. If Black's king is
  one square from a corner, along a rank, file or diagonal, exclude queen
  destinations at knight distance from that corner before choosing the
  smallest cage. Among the remaining moves:

  - If only rank cages can be made, make the smallest rank cage.
  - If only file cages can be made, make the smallest file cage.
  - If both rank and file cages can be made, make either the smallest
    rank cage or the smallest file cage.

  Then after any Black move, proceed to phase two.
- **B2 Enter an edge line.** The queen is neither on an empty edge rank or file
  nor in a corner: move it to any square on an empty edge rank or file where
  the black king does not attack it - Then after Black's move, if there is
  a cage, proceed to phase two. Otherwise, continue with B1.
- **B3 Go to a corner.** The queen is not in a corner: move it to a corner
  where the black king does not attack it - Then after any Black move,
  continue with B1.
- **B4 Go to another corner.** Move the queen to another corner where the black
  king does not attack it - Then after any Black move, continue with B1.

### Phase two: select rank or file

**Enter if:** there is a cage.

**Result:** rank or file play chosen.

- **S1 Choose rank.** If only a rank cage exists, choose rank play - Then
  proceed to phase three without making a move.
- **S2 Choose file.** If only a file cage exists, choose file play - Then
  proceed to phase three without making a move.
- **S3 Choose either.** If both cages exist, choose either direction - Then
  proceed to phase three without making a move.

### Phase three: shrink the cage and mate

**Enter if:** rank or file play has been chosen.

**Result:** mate.

#### Rank instructions

- **FR1 Tighten cage.** Move the queen to an unattacked square to tighten
  the rank cage as far as possible. Diagonal queen moves are allowed.
  If Black's king is in a corner, exclude
  queen destinations at knight distance from it before choosing the smallest
  cage - Then after any Black move, continue with FR1.
- **FR2 Tighten cage square attacked.** Moving the queen one square along
  its file towards Black would tighten the cage, but that square is attacked:
  move the queen along its rank to the end farther from Black - Then after
  any Black move, continue with FR1.

  **Note:** This rule allows exactly one move per White turn.

- **FR4 Special check.** If the kings stand in opposition, Black's king is
  on the board edge next to a corner, and the queen is on that corner's
  diagonal, move the queen one square diagonally onto Black's rank, away
  from Black's file - Then after any Black move, continue with FR6.

  **Note:** This rule allows exactly one move per White turn.

- **FR5 Standard check.** If the kings stand in opposition, move the queen
  one square along its file onto Black's rank to check. A check on rank 1
  or rank 8 is mate. If the check is on another rank, then after any Black
  move, continue with FR6.

  **Note:** This rule allows exactly one move per White turn.

- **FR6 King approach.** If our king is not on the king approach square, move
  it towards that square - Then after any Black move, continue with FR1.

  **Note:** This rule allows exactly one move per White turn.

- **FR7 Wait.** Move the queen along its rank to the edge file furthest
  from Black. If already there, move it one square inward instead - Then after
  any Black move, continue with FR1.

  **Note:** This rule allows exactly one move per White turn.

#### File instructions

- **FF1 Tighten cage.** Move the queen to an unattacked square to tighten
  the file cage as far as possible. Diagonal queen moves are allowed.
  If Black's king is in a corner, exclude
  queen destinations at knight distance from it before choosing the smallest
  cage - Then after any Black move, continue with FF1.
- **FF2 Tighten cage square attacked.** Moving the queen one square along
  its rank towards Black would tighten the cage, but that square is attacked:
  move the queen along its file to the end farther from Black - Then after
  any Black move, continue with FF1.

  **Note:** This rule allows exactly one move per White turn.

- **FF4 Special check.** If the kings stand in opposition, Black's king is
  on the board edge next to a corner, and the queen is on that corner's
  diagonal, move the queen one square diagonally onto Black's file, away
  from Black's rank - Then after any Black move, continue with FF6.

  **Note:** This rule allows exactly one move per White turn.

- **FF5 Standard check.** If the kings stand in opposition, move the queen
  one square along its rank onto Black's file to check. A check on the a-file
  or h-file is mate. If the check is on another file, then after any Black
  move, continue with FF6.

  **Note:** This rule allows exactly one move per White turn.

- **FF6 King approach.** If our king is not on the king approach square, move
  it towards that square - Then after any Black move, continue with FF1.

  **Note:** This rule allows exactly one move per White turn.

- **FF7 Wait.** Move the queen along its file to the edge rank furthest
  from Black. If already there, move it one square inward instead - Then after
  any Black move, continue with FF1.

  **Note:** This rule allows exactly one move per White turn.

## Explanations

### Phase zero: finish at a corner

Z1 precedes the shift because, for example, Qd7 would stalemate with our
king c8 and queen c7 against Ka8. Corner opposition instead permits mate
immediately. The blocked case Kd7/Qc7 against Ka8 follows Qc6+, Qb5, Kc7
and Qb7 mate, against every Black reply. It keeps the same finish instead
of returning to ordinary half-board play.

From Ka1/Qc7 against Ka8, Z2 plays Qd7; our king then walks to the
support mating square b6 and the queen moves to the mating square b7.
Z5 keeps our king outside the corner rectangle so it cannot block the
queen's wall and let Black escape. Choose a closest available destination;
ties can add one move compared with a shortest legal route. A king initially
on a wall may have to move farther from the support mating square to leave
that wall.

Phase zero is used only at startup. B1's destination exclusions prevent
Black's reply from creating a corner-knight position that needs this finish.

### Phase one: build a cage

**Information:** Queen only; at most three White moves in the checked model.

B1 compares depth separately on each axis after excluding capture and the
forbidden corner patterns. The extra exclusion covers Black one square
diagonally from a corner as well as on a neighbouring edge square. Keep tied
minima and freely choose either axis's minimum.
The three B1 cases describe what the remaining eligible moves can make;
they do not divide existing positions into exclusive cage types. Rank and
file cages can both exist in the same position.
Queen diagonals are available for B1. B2, B3 and B4 prepare a route when B1 has
no candidate. There is no king-step preparation rule.

Black's reply to B2 can itself create a cage. With White Kb1/Qd7 against Kc3,
B2 permits Qh3; after Kb4 rank 3 separates the kings. B2's continuation then
proceeds to phase two. B3 moves the queen to a corner when it is not already
in one; B4 moves it to another corner. After either move the queen stands in
a corner, whose lines cannot separate the kings, so both continue with B1.

### Phase two: select rank or file

Selection happens on White's turn after Black's reply to B1. B1 does not
commit to an axis. Core play keeps the chosen direction.

### Phase three: shrink the cage and mate

FR1 and FF1 allow queen diagonals meeting the cage condition. FR4 and FF4
are separate special checks: Black is next to a corner on the board edge,
and the queen lies on that corner's diagonal. With Kd8/Qc6 against Kb8 in
file play, FF4 plays Qb5+. This avoids the later corner-knight stalemate
pattern. FR5 and FF5 give the standard straight check. With Ke4/Qg5 against
Ke6, FR5 plays Qg6+: the special corner condition does not apply.
The local restrictions in B1, FR1 and FF1 are geometric; the player does
not calculate Black's legal replies to exclude stalemate throughout play.

The [special/standard-check verification](../../decisions/kqk-half-split-check.md)
checks all 144,508 legal starts and every permitted choice and Black reply.
All mate, with maximum 47 White moves, assuming the half-move clock is zero
in the starting position. The earlier
[local-corner verification](../../decisions/kqk-half-local-corner-finish.md)
established phase zero's unchanged bounds: opposition starts take one move,
ordinary shifts at most nine, and blocked shifts four. This is implementation
verification; human practice and isolated publication review remain pending.

At the start of a legal White turn, Black cannot attack our queen: an adjacent queen would
already be checking Black, and Black cannot end its move in check. This scope
does not say Black can never geometrically attack a queen immediately after
White gives a protected adjacent check.

The earlier globally filtered experimental model mates from all 144,508 legal
starts under all permitted choices and replies, with maximum 47 White moves
and a starting half-move clock of zero. This is a historical baseline; see the
[global-exclusion investigation](../../decisions/kqk-half-no-stalemate.md).
The [Rust implementation verification](../../decisions/kqk-half-implementation.md)
establishes the baseline with FR3/FF3 retained. The
[removal check](../../decisions/kqk-half-remove-evade.md) confirms an unchanged
complete graph and finds that every remaining rule is used.
The [corner-condition adoption](../../decisions/kqk-half-corner-condition.md)
replaces the general stalemate test with the geometric condition, preserving
every choice, continuation and per-start longest line.

## Examples

### Phase one: build a cage

With White Kc4/Qg4 against Ka4, Qh4 is a B2 move. After Ka3 or Ka5,
B1 still has no move. B3 permits Qh1 or Qh8, preparing B1 after Black replies.

### Phase two: select rank or file

With White Ka1/Qc3 against Ke4, both separating cages exist. S3 permits
either rank or file play. Selection does not move a piece.

### Phase three: shrink the cage and mate

With White Ka1/Qc5 against Ka8, Qc7 leaves the forbidden corner pattern.
FR1 supplies Qe7 instead.

During rank play, from White Ka1/Qa5 against Kb8, FR1 permits Qb6+.
After Ka8, the only unattacked tightening Qc7 leaves the forbidden corner
pattern. FR2 supplies Qh6.

With White Ka1/Qc7 against Ka8 at startup, Z2 supplies Qd7. Z5 approaches
b6 with the king, keeping it outside the corner rectangle, and Z6 mates on b7.

With White Ka1/Qc7 against Ke8, Black is on an edge but outside the corners.
The local restrictions do not apply: FR6 plays Kb2 and Black can reply Kf8.

With White Ka3/Qc2 against Ka1 at startup, Z1 supplies any immediate mate,
including Qc1 mate.
