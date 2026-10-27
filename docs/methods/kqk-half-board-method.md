# The KQK half-board method

## Plan of play

1. Build a queen half cage.
2. Shrink it until mate.

## The words

### Distances and squares

**King distance (Chebyshev distance).** Compare the file and rank differences.
Use the greater number; if they are equal, use that value.

**Opposition.** The kings share a rank or file with one square between them.

In rank play the kings share a file; in file play they share a rank.

**Inward.** Away from the specified board edge or edges, towards the board's
interior.

**Queen knight distance.** Our queen is two squares along a rank and one along
a file from the black king, or two along a file and one along a rank. We also
say the queen is at knight distance from Black.

### Queen half cages

**Queen rank cage.** When the black king is on one side of the queen's rank and
our king is on the other, the ranks on the black king's side form a queen rank
cage, unless Black's king is in a corner and the queen is at knight distance
from Black.

Note: This exclusion avoids stalemate, an immediate draw. With the queen at
knight distance from Black's king in a corner, Black has no legal move.

**Queen file cage.** When the black king is on one side of the queen's file and
our king is on the other, the files on the black king's side form a queen file
cage, unless Black's king is in a corner and the queen is at knight distance
from Black.

Note: This exclusion avoids stalemate, an immediate draw. With the queen at
knight distance from Black's king in a corner, Black has no legal move.

**Queen half cage.** A queen rank cage or a queen file cage.

**Depth.** For a queen rank cage, the number of ranks on the black king's
side, not counting the queen's rank. For a queen file cage, the number of
files on the black king's side, not counting the queen's file. A smaller
queen half cage has a smaller depth.

**Tightening.** Reducing the depth of a queen half cage.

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

### Phase one: build a queen half cage

**Enter if:** there is no queen half cage, or the queen is a knight's move from
a corner and Black's king is at king distance one from it.

**Exit state:** a queen half cage, or checkmate.
- **B1 Queen half cage now.** First exclude queen destinations a knight's move
  from a corner if Black's king is at king distance one from it.

  If the queen can make a queen half cage by moving to a remaining square that
  Black's king does not attack or that our king guards, then:

  - If only queen rank cages can be made, make the smallest queen rank cage.
  - If only queen file cages can be made, make the smallest queen file cage.
  - If both can be made, make either the smallest queen rank cage or the
    smallest queen file cage.

  Then if this move produces mate, we are finished. Otherwise, after any
  Black move, proceed to phase two.
- **B2 Enter an empty edge line.** If the queen is not on an empty edge line and
  can move to an empty edge line where the black king does not attack it, move
  it to any such square, including a corner of that line, whether the other edge
  line through the corner is empty or occupied by either king - Then after
  Black's move, if there is a queen half cage, proceed to phase two. Otherwise,
  continue with B1.
- **B3 Go to a corner.** If the queen is not in a corner, move it to a corner
  where the black king does not attack it - Then after any Black move,
  continue with B1.
- **B4 Go to another corner.** Move the queen to another corner where the black
  king does not attack it - Then after any Black move, continue with B1.

### Phase two: shrink the queen half cage and mate

**Enter if:** there is a queen half cage.

**Exit state:** mate.

#### Select rank or file

Before your first move in this phase, select the playing direction:

- If only a queen rank cage exists, choose rank play.
- If only a queen file cage exists, choose file play.
- If both queen half cages exist, choose either direction.

Keep the chosen rank or file play. On the same turn, follow the rank or
file instructions below and make a move.

#### Rank instructions
- **FR1 Tighten the queen half cage.** If the queen can tighten the queen rank
  cage by moving to an unattacked square, do so as far as possible. Diagonal
  queen moves are allowed - Then after any Black move, continue with FR1.
- **FR2 Tightening square attacked.** * If moving the queen one square along
  its file towards Black would tighten the queen rank cage, but that square is
  attacked, move the queen along its rank to the edge file farthest from the
  black king's file - Then after any Black move, continue with FR1.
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
  along its rank instead - Then after any Black move, continue with FR1.

#### File instructions
- **FF1 Tighten the queen half cage.** If the queen can tighten the queen file
  cage by moving to an unattacked square, do so as far as possible. Diagonal
  queen moves are allowed - Then after any Black move, continue with FF1.
- **FF2 Tightening square attacked.** * If moving the queen one square along
  its rank towards Black would tighten the queen file cage, but that square is
  attacked, move the queen along its file to the edge rank farthest from the
  black king's rank - Then after any Black move, continue with FF1.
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
  along its file instead - Then after any Black move, continue with FF1.

## Explanations

For example, with the queen on rank 7 and the black king on rank 8, the queen rank
cage has depth one. With the queen on file b and the black king on file a,
the queen file cage has depth one. The queen's own rank or file is not counted.

### Phase one: build a queen half cage

**Information:** Queen only; at most three White moves in the checked model.

With Black's king in a corner and the queen at knight distance, there is no
queen half cage, so phase one is entered. Phase one is also entered when the
queen is a knight's move from a corner with Black's king next to that corner,
even if a queen half cage exists: Black could step into the corner. In both
cases B1 moves the queen to a remaining square.

B1 compares depth separately on each axis after excluding capture and moves
to knight distance from a corner when Black is in or next to that corner.
The extra exclusion covers Black one square
diagonally from a corner as well as on a neighbouring edge square. Keep tied
minima and freely choose either axis's minimum.
The three B1 cases describe what the remaining eligible moves can make;
they do not divide existing positions into exclusive queen half cage types.
Queen rank cages and queen file cages can both exist in the same position.
Queen diagonals are available for B1. B2, B3 and B4 prepare a route when B1 has
no candidate. There is no king-step preparation rule.

Black's reply to B2 can itself create a queen half cage. With White Kb1/Qd7 against Kc3,
B2 permits Qh3+; after Kb4 rank 3 separates the kings. B2's continuation then
proceeds to phase two. B3 moves the queen to a corner when it is not already
in one; B4 moves it to another corner. After either move the queen stands in
a corner, whose lines cannot separate the kings, so both continue with B1.

### Phase two: shrink the queen half cage and mate

#### Select rank or file

Choose the direction before the first move in phase two. If phase one
built the queen half cage, make this choice after Black's reply. If a queen half cage already
exists at startup, choose immediately on entering phase two. Building a
queen half cage does not commit to an axis. Core play keeps the chosen direction.

#### Shrinking and mating

FR1 and FF1 allow queen diagonals meeting the queen half cage condition. FR3 and FF3
give diagonal checks: Black is next to a corner on the board edge,
and the queen is two squares diagonally inward from that corner.
The queen half cage and opposition conditions already force this distance; making it
explicit does not change the move. FR3 requires opposition on
the a-file or h-file; FF3 requires opposition on rank 1 or rank 8.
With Ka5/Qc6 against Ka7 in rank play, FR3 plays Qd7+.
With Kd8/Qc6 against Kb8 in file play, FF3 plays Qb5+.
This avoids the later corner-knight stalemate
pattern. FR4 and FF4 give straight checks. With Ke4/Qg5 against
Ke6, FR4 plays Qg6+: the special corner condition does not apply.
After a nonmating diagonal or straight check, restart with FR1 in rank
play or FF1 in file play, without rechecking phase entry or selecting
the direction again.
The local restrictions in B1, FR1 and FF1 are geometric; the player does
not calculate Black's legal replies to exclude stalemate throughout play.

The [diagonal/straight-check verification](../../decisions/kqk-half-split-check.md)
checks all 144,508 legal starts and every permitted choice and Black reply.
All mate, with maximum 47 White moves, assuming the half-move clock is zero
in the starting position. The earlier
[local-corner verification](../../decisions/kqk-half-local-corner-finish.md)
measured the former corner procedure. Its blocked-shift four-move bound
does not describe the revised king-preparation branch. This is implementation
verification; human practice and isolated publication review remain pending.

At the start of a legal White turn, Black cannot attack our queen: an adjacent
queen would already be checking Black, and Black cannot end its move in check.
This scope does not say Black can never geometrically attack a queen immediately
after White gives a protected adjacent check.

The earlier globally filtered experimental model mates from all 144,508 legal
starts under all permitted choices and replies, with maximum 47 White moves
and a starting half-move clock of zero. This is a historical baseline; see the
[global-exclusion investigation](../../decisions/kqk-half-no-stalemate.md).
The [Rust implementation verification](../../decisions/kqk-half-implementation.md)
establishes the baseline with the former evade rules retained (then labelled
FR3/FF3). The
[removal check](../../decisions/kqk-half-remove-evade.md) confirms an unchanged
complete graph and finds that every remaining rule is used.
The [corner-condition adoption](../../decisions/kqk-half-corner-condition.md)
replaces the general stalemate test with the geometric condition, preserving
every choice, continuation and per-start longest line.

## Examples

### Phase one: build a queen half cage

With White Kd8/Qc7 against Ka8 at startup, the queen is at knight distance from
Black's king in the corner, so there is no queen half cage and phase one is
entered. B1 permits Qc8+ and Qc6 to Qc1, each making the smallest queen file
cage.

With White Kc4/Qg4 against Ka4, Qh4 is a B2 move. After Ka3 or Ka5,
B1 still has no move. B3 permits Qh1 or Qh8, preparing B1 after Black replies.

### Phase two: shrink the queen half cage and mate

#### Select rank or file

With White Ka1/Qc3 against Ke4, both separating queen half cages exist. Choose
either rank or file play. Selection does not move a piece.

#### Shrinking and mating

During rank play, with White Ka1/Qc5 against Ka8, Qc7 is at knight distance
from Black's corner, so FR1 excludes it and supplies Qe7 instead.

During rank play, from White Ka1/Qa5 against Kb8, FR1 permits Qb6+.
After Ka8, the only unattacked tightening Qc7 is at knight distance from
Black's corner and is excluded. FR2 supplies Qh6.

During rank play, with White Ka1/Qc7 against Ke8, Black is on an edge but
outside the corners.
The local restrictions do not apply: FR5 plays Kb2 and Black can reply Kf8.

