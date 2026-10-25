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

**Empty edge line.** One of the four outer lines — rank 1, rank 8, the a-file
or the h-file — with neither king standing on it.

**Cage lock square.** The square in the table where our queen stays while
our king approaches.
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

Each corner has two cage lock squares. The **corner rectangle** extends
from the queen's rank and file to
the two board edges meeting at that corner. It includes the queen's rank
and file. Our king is **outside** it if it is beyond either queen line on
the side away from that corner.

**Final cage.** For the corner finish, the corner rectangle with our queen
on a cage lock square, Black's king inside but not on the queen's rank or
file, and our king outside.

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

Remember Black's starting corner as the **target corner** throughout this
phase.

#### Prepare the final cage

Use the cage lock squares for the target corner.

- **ZB1 Create the final cage.** * If the queen can move to a cage lock square
  for the target corner, creating the final cage, do so - Then after any
  Black move, continue with ZB5.
- **ZB2 Prepare the queen.** * Move the queen to the square two diagonal steps
  inward from the target corner - Then after any Black move, continue with ZB3.
- **ZB3 Create the final cage.** * If the queen can move to a cage lock square
  for the target corner, creating the final cage, do so - Then after any
  Black move, continue with ZB5.
- **ZB4 Prepare with the king.** * Move our king one square along its file
  towards the queen's rank, or along its rank towards the queen's file - Then
  after any Black move, continue with ZB3.

#### Mate from the final cage

The cage here is the final cage.

Use the support mating square and mating square from the table row matching
the cage lock square our queen stands on.

- **ZB5 Reach the support mating square.** If our king is not on the support
  mating square, move it to an available square outside the cage with the
  smallest king distance to the support mating square - Then after any
  Black move, continue with ZB5.
- **ZB6 Mate.** * Move the queen to the mating square. This is mate.

### Phase one: build a cage

**Enter if:** there is no cage.

**Exit state:** a cage, or checkmate.

- **B1 Cage now.** First exclude queen destinations a knight's move from a
  corner if Black's king is in that corner or at king distance one from it.

  If the queen can make a cage by moving to a remaining square that Black's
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
  a cage, proceed to phase two. Otherwise, continue with B1.
- **B3 Go to a corner.** The queen is not in a corner: move it to a corner
  where the black king does not attack it - Then after any Black move,
  continue with B1.
- **B4 Go to another corner.** Move the queen to another corner where the black
  king does not attack it - Then after any Black move, continue with B1.

### Phase two: shrink the cage and mate

**Enter if:** there is a cage.

**Exit state:** mate.

#### Select rank or file

Before your first move in this phase, select the playing direction:

- If only a rank cage exists, choose rank play.
- If only a file cage exists, choose file play.
- If both cages exist, choose either direction.

Keep the chosen rank or file play. On the same turn, follow the rank or
file instructions below and make a move.

#### Rank instructions

- **FR1 Tighten cage.** If the queen can tighten the rank cage by moving
  to an unattacked square, without moving to knight distance from Black
  when Black is in a corner, do so as far as possible. Diagonal queen
  moves are allowed - Then after any Black move, continue with FR1.
- **FR2 Tighten cage square attacked.** * Moving the queen one square along
  its file towards Black would tighten the cage, but that square is attacked:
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

- **FF1 Tighten cage.** If the queen can tighten the file cage by moving
  to an unattacked square, without moving to knight distance from Black
  when Black is in a corner, do so as far as possible. Diagonal queen
  moves are allowed - Then after any Black move, continue with FF1.
- **FF2 Tighten cage square attacked.** * Moving the queen one square along
  its rank towards Black would tighten the cage, but that square is attacked:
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

## Explanations

### Phase zero A: corner opposition

ZA1 handles corner opposition immediately. For example, Qd7 would stalemate
with our king c8 and queen c7 against Ka8; ZA1 supplies a mate instead.

### Phase zero B: corner finish

If phase zero A does not apply, phase zero B handles the corner-knight
startup finish. Its preparation and mating rules belong to this phase,
whose result is mate. Rotate or reflect the following a8 examples for the
other corners.

ZB1 establishes the final cage immediately when possible. From Ka1/Qc7
against Ka8, Qd7 does so. After Black's reply, ZB5 approaches the support
mating square b6, and ZB6 moves the queen to the mating square b7.

With our king on d7 or d8 instead, Qd7 cannot create the final cage: d7 is
either occupied by our king, or d8 would leave our king inside the corner
rectangle. ZB2 therefore plays Qc6+. If Black replies Ka7, ZB3 plays Qb5,
creating the final cage immediately. If Black replies Kb8, ZB4 first moves
our king orthogonally towards the queen. That is Kd6 from d7, or Kd7 from
d8. After the forced Ka7, ZB3 plays Qb5 without check, establishing the final
cage on White's move. No cage-lock move relies on Black's reply to create it.

From Kd7/Qc7 against Ka8:

1. Qc6+ (ZB2) Ka7 2. Qb5 (ZB3) Ka8 3. Kc7 (ZB5) Ka7 4. Qb7# (ZB6).
2. After 1...Kb8: 2. Kd6 (ZB4) Ka7 3. Qb5 (ZB3) Ka8
   4. Kc7 (ZB5) Ka7 5. Qb7# (ZB6).

From Kd8/Qc7 against Ka8, the same lines apply, with 2. Kd7 under ZB4
instead of Kd6. Both games, with their variations, are in the
[corner-finish example games](examples/kqk-half-final-cage.pgn).

ZB1 and ZB3 use the same queen instruction, but at different continuation
points. ZB2 is used only for the initial preparation; returning to ZB3 after
ZB4 does not repeat ZB2. Once the final cage exists, the mating instructions
use its rectangular boundary, not the ordinary half-board boundary.
ZB5 keeps our king outside it and retains every closest legal destination.

Both phase-zero parts are used only at startup. B1's destination exclusions prevent
Black's reply from creating a corner-knight position that needs this finish.

### Phase one: build a cage

**Information:** Queen only; at most three White moves in the checked model.

B1 compares depth separately on each axis after excluding capture and moves
to knight distance from a corner when Black is in or next to that corner.
The extra exclusion covers Black one square
diagonally from a corner as well as on a neighbouring edge square. Keep tied
minima and freely choose either axis's minimum.
The three B1 cases describe what the remaining eligible moves can make;
they do not divide existing positions into exclusive cage types. Rank and
file cages can both exist in the same position.
Queen diagonals are available for B1. B2, B3 and B4 prepare a route when B1 has
no candidate. There is no king-step preparation rule.

Black's reply to B2 can itself create a cage. With White Kb1/Qd7 against Kc3,
B2 permits Qh3+; after Kb4 rank 3 separates the kings. B2's continuation then
proceeds to phase two. B3 moves the queen to a corner when it is not already
in one; B4 moves it to another corner. After either move the queen stands in
a corner, whose lines cannot separate the kings, so both continue with B1.

### Phase two: shrink the cage and mate

#### Select rank or file

Choose the direction before the first move in phase two. If phase one
built the cage, make this choice after Black's reply. If a cage already
exists at startup, choose immediately on entering phase two. Building a
cage does not commit to an axis. Core play keeps the chosen direction.

#### Shrinking and mating

FR1 and FF1 allow queen diagonals meeting the cage condition. FR3 and FF3
give diagonal checks: Black is next to a corner on the board edge,
and the queen is two squares diagonally inward from that corner.
The cage and opposition conditions already force this distance; making it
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

At the start of a legal White turn, Black cannot attack our queen: an adjacent queen would
already be checking Black, and Black cannot end its move in check. This scope
does not say Black can never geometrically attack a queen immediately after
White gives a protected adjacent check.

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

### Phase zero A: corner opposition

With White Ka3/Qc2 against Ka1 at startup, ZA1 supplies any immediate mate,
including Qc1 mate.

### Phase zero B: corner finish

With White Ka1/Qc7 against Ka8 at startup, enter phase zero B. ZB1
supplies Qd7. ZB5 approaches b6, keeping our king outside the final cage,
and ZB6 mates on b7.

### Phase one: build a cage

With White Kc4/Qg4 against Ka4, Qh4 is a B2 move. After Ka3 or Ka5,
B1 still has no move. B3 permits Qh1 or Qh8, preparing B1 after Black replies.

### Phase two: shrink the cage and mate

#### Select rank or file

With White Ka1/Qc3 against Ke4, both separating cages exist. Choose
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

