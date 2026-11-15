# The KQK half-board method

**Status: frozen since 2026-11-15.** This method is not part of the article
and carries no publication claim; see the [freeze record](../../FROZEN.md).

The instructions are written in detail to minimize ambiguity. Their length
gives little indication of how difficult the individual steps are to play.
In my informal judgment, the steps are generally straightforward for an
average club player, though practical usability has not been tested.

## Plan of play

This plan is an informal overview; the playing instructions follow under
How to play.

1. Build a valid half cage.
2. Shrink it until mate.

## The words

### Distances and squares

**King distance (Chebyshev distance).** Compare the file and rank differences.
Use the greater number; if they are equal, use that value.

**Opposition.** The kings share a rank or file with one square between them.

**Inward.** Away from the specified board edge or edges, towards the board's
interior.

**Knight distance.** Our queen is two squares along a rank and one along
a file from the black king, or two along a file and one along a rank. We also
say the queen is at knight distance from Black.

### Half cages

**Rank cage.** When the black king is on one side of the queen's rank and
our king is on the other, the ranks on the black king's side form a rank cage.

**File cage.** When the black king is on one side of the queen's file and
our king is on the other, the files on the black king's side form a file cage.

**Half cage.** A rank cage or a file cage.

**Valid half cage.** A half cage except when Black's king is in a corner and
the queen is at knight distance from Black.

**Invalid half cage.** A half cage in which Black's king is in a corner and
the queen is at knight distance from Black.

Note: Black has no legal move in this configuration. The same validity
condition applies to rank cages and file cages.

**Depth.** For a rank cage, the number of ranks on the black king's
side, not counting the queen's rank. For a file cage, the number of
files on the black king's side, not counting the queen's file. A smaller
half cage has a smaller depth.

**Tightening.** Reducing the depth of a half cage.

### Edges

**Empty edge line.** One of the four outer lines - rank 1, rank 8, the a-file
or the h-file - with neither king standing on it.

### King approach

**King approach square.** For rank play: defined only when Black is on a rank
immediately next to the queen's rank. It lies on the rank immediately next to
the queen's rank on the other side, a knight's move from the black king,
towards file h if Black is on files a-d, or towards file a if Black is on
files e-h.

For file play: defined only when Black is on a file immediately next to the
queen's file. It lies on the file immediately next to the queen's file on the
other side, a knight's move from the black king, towards rank 8 if Black is
on ranks 1-4, or towards rank 1 if Black is on ranks 5-8.

**Moving our king towards a square.** Step towards it along the shared rank or
file. If neither is shared, step diagonally, reducing both coordinate
differences.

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

**Exit state** describes the position in which a phase is left: the position
after Black's reply to the phase's last White move. A phase that can end the
game says so in its exit state. It adds no check for the player.

**Note:** The instructions are designed so that a rule whose condition holds
always has a move to play, and so that, whenever you enter a phase, one pass
through its rules provides a move. We assume that the
half-move clock is zero in the starting position. Following the rules leads
to mate within 50 White moves, whichever permitted candidates and Black
replies are chosen.

### Phase one: build a half cage

**Enter if:** there is no half cage, there is an invalid half cage, or the
queen is a knight's move from a corner and Black's king is at king distance one from it.

**Exit state:** a valid half cage, or checkmate.
- **1.1 Half cage now.** First exclude queen destinations a knight's move
  from a corner if Black's king is at king distance one from it.

  If the queen can make a valid half cage by moving to a remaining square that
  Black's king does not attack or that our king guards, then:

  - If only valid rank cages can be made, make the smallest valid rank cage.
  - If only valid file cages can be made, make the smallest valid file cage.
  - If both can be made, make either the smallest valid rank cage or the
    smallest valid file cage.

  Then if this move produces mate, we are finished. Otherwise, after any
  Black move, proceed to phase two.
- **1.2 Enter an empty edge line.** If the queen is not on an empty edge line and
  can move to an empty edge line where the black king does not attack it, move
  it to any such square, including a corner of that line, whether the other edge
  line through the corner is empty or occupied by either king - Then after
  Black's move, if there is a valid half cage, proceed to phase two. Otherwise,
  continue with 1.1.
- **1.3 Go to a corner.** If the queen is not in a corner, move it to a corner
  where the black king does not attack it - Then after any Black move,
  continue with 1.1.
- **1.4 Go to another corner.** Move the queen to another corner where the black
  king does not attack it - Then after any Black move, continue with 1.1.

### Phase two: shrink the half cage and mate

**Enter if:** there is a valid half cage.

**Exit state:** checkmate.

#### Select rank or file

Before your first move in this phase, select the playing direction:

- If only a valid rank cage exists, choose rank play.
- If only a valid file cage exists, choose file play.
- If both valid half cages exist, choose either direction.

Keep the chosen rank or file play. On the same turn, follow the rank or
file instructions below and make a move.

#### Rank instructions
- **2.R1 Tighten the half cage.** If the queen can tighten the valid rank
  cage by moving to an unattacked square, do so as far as possible. If several
  squares tighten it equally far, use one at knight distance from Black if
  there is one. Diagonal queen moves are allowed - Then after any Black move,
  continue with 2.R1.
- **2.R2 Tightening square attacked.** * If moving the queen one square along
  its file towards Black would tighten the valid rank cage, but that square is
  attacked, move the queen along its rank across the black king's file to the
  square at knight distance from Black - Then after any Black move, continue
  with 2.R1.
- **2.R3 Diagonal check.** * If the kings stand in opposition on an edge file,
  Black's king is one square from a corner, and the queen is two squares
  diagonally inward from that corner, move the queen one square diagonally
  onto Black's rank, away from Black's file - Then after any Black move,
  continue with 2.R1.
- **2.R4 Straight check.** * If the kings stand in opposition, move the queen
  one square along its file onto Black's rank to check. A check on rank 1
  or rank 8 is mate. If the check is on another rank, then after any Black
  move, continue with 2.R1.
- **2.R5 Check push.** * If Black's king is on the rank immediately next to
  the queen's rank, and the queen can move onto Black's rank to a square two
  files from Black's file, so that each square of the queen's present rank at
  king distance one from Black's king is then attacked by the queen or guarded
  by our king, make that move. Do not use a square a knight's move from a
  corner if Black's king is at king distance one from that corner - Then if
  this move produces mate, we are finished. Otherwise, after any Black move,
  continue with 2.R1.
- **2.R6 Queen to knight distance.** * If Black's king is on the rank
  immediately next to the queen's rank and the queen is not at knight distance
  from Black, move the queen along its rank to a square two files from Black's
  file, if Black's king is on the a-file or h-file, not on rank 1 or rank 8, or
  if our king is on the rank next to the queen's rank on the side away from
  Black, one or two files from Black's file on the other side of Black's file
  from that square. Do not use a square a knight's move from a corner if Black's
  king is in that corner or at king distance one from it - Then after any Black
  move, continue with 2.R1.
- **2.R7 King approach.** * If our king is not on the king approach square, move
  it towards that square - Then after any Black move, continue with 2.R1.
- **2.R8 Wait.** * Move the queen along its rank. If the black king's file
  lies between the queen's file and our king's file, or our king's file lies
  between the queen's file and the black king's file, move it to the file
  next to the black king's file on our king's side. If that square is a
  knight's move from a corner and Black's king is at king distance one from
  that corner, use the next file beyond it instead, unless the queen already
  stands there. In every other case, move it to the edge file farthest from
  the black king's file; if already there, move it one square inward
  instead - Then if this move produces mate, we are finished. Otherwise,
  after any Black move, continue with 2.R1.

#### File instructions
- **2.F1 Tighten the half cage.** If the queen can tighten the valid file
  cage by moving to an unattacked square, do so as far as possible. If several
  squares tighten it equally far, use one at knight distance from Black if
  there is one. Diagonal queen moves are allowed - Then after any Black move,
  continue with 2.F1.
- **2.F2 Tightening square attacked.** * If moving the queen one square along
  its rank towards Black would tighten the valid file cage, but that square is
  attacked, move the queen along its file across the black king's rank to the
  square at knight distance from Black - Then after any Black move, continue
  with 2.F1.
- **2.F3 Diagonal check.** * If the kings stand in opposition on an edge rank,
  Black's king is one square from a corner, and the queen is two squares
  diagonally inward from that corner, move the queen one square diagonally
  onto Black's file, away from Black's rank - Then after any Black move,
  continue with 2.F1.
- **2.F4 Straight check.** * If the kings stand in opposition, move the queen
  one square along its rank onto Black's file to check. A check on the a-file
  or h-file is mate. If the check is on another file, then after any Black
  move, continue with 2.F1.
- **2.F5 Check push.** * If Black's king is on the file immediately next to
  the queen's file, and the queen can move onto Black's file to a square two
  ranks from Black's rank, so that each square of the queen's present file at
  king distance one from Black's king is then attacked by the queen or guarded
  by our king, make that move. Do not use a square a knight's move from a
  corner if Black's king is at king distance one from that corner - Then if
  this move produces mate, we are finished. Otherwise, after any Black move,
  continue with 2.F1.
- **2.F6 Queen to knight distance.** * If Black's king is on the file
  immediately next to the queen's file and the queen is not at knight distance
  from Black, move the queen along its file to a square two ranks from Black's
  rank, if Black's king is on rank 1 or rank 8, not on the a-file or h-file, or
  if our king is on the file next to the queen's file on the side away from
  Black, one or two ranks from Black's rank on the other side of Black's rank
  from that square. Do not use a square a knight's move from a corner if Black's
  king is in that corner or at king distance one from it - Then after any Black
  move, continue with 2.F1.
- **2.F7 King approach.** * If our king is not on the king approach square, move
  it towards that square - Then after any Black move, continue with 2.F1.
- **2.F8 Wait.** * Move the queen along its file. If the black king's rank
  lies between the queen's rank and our king's rank, or our king's rank lies
  between the queen's rank and the black king's rank, move it to the rank
  next to the black king's rank on our king's side. If that square is a
  knight's move from a corner and Black's king is at king distance one from
  that corner, use the next rank beyond it instead, unless the queen already
  stands there. In every other case, move it to the edge rank farthest from
  the black king's rank; if already there, move it one square inward
  instead - Then if this move produces mate, we are finished. Otherwise,
  after any Black move, continue with 2.F1.

## Explanations

For example, with the queen on rank 7 and the black king on rank 8, the valid rank
cage has depth one. With the queen on file b and the black king on file a,
the valid file cage has depth one. The queen's own rank or file is not counted.

### Phase one: build a half cage

**Information:** Queen only; at most three White moves in the checked model.

With Black's king in a corner and the queen at knight distance, the half cage is
invalid, so phase one is entered. Phase one is also entered when the
queen is a knight's move from a corner with Black's king next to that corner,
even if a valid half cage exists: Black could step into the corner. In both
cases 1.1 moves the queen to a remaining square.

1.1 compares depth separately on each axis after excluding capture and moves
to knight distance from a corner when Black is in or next to that corner.
The extra exclusion covers Black one square
diagonally from a corner as well as on a neighbouring edge square. Keep tied
minima and freely choose either axis's minimum.
The three 1.1 cases describe what the remaining eligible moves can make;
they do not divide existing positions into exclusive valid half cage types.
Valid rank cages and valid file cages can both exist in the same position.
Queen diagonals are available for 1.1. 1.2, 1.3 and 1.4 prepare a route when 1.1 has
no candidate. There is no king-step preparation rule.

Black's reply to 1.2 can itself create a valid half cage. With White Kb1/Qd7 against Kc3,
1.2 permits Qh3+; after Kb4 rank 3 separates the kings. 1.2's continuation then
proceeds to phase two. 1.3 moves the queen to a corner when it is not already
in one; 1.4 moves it to another corner. After either move the queen stands in
a corner, whose lines cannot separate the kings, so both continue with 1.1.

### Phase two: shrink the half cage and mate

#### Select rank or file

Choose the direction before the first move in phase two. If phase one built
the valid half cage, make this choice after Black's reply. If a valid half
cage already exists at startup, choose immediately on entering phase two.
Building a valid half cage does not commit to an axis. Core play keeps the
chosen direction.

#### Shrinking and mating

2.R1 and 2.F1 allow queen diagonals meeting the valid half cage condition.
Their knight-distance preference only chooses among squares that tighten
equally far; a square that would leave an invalid half cage never tightens.
2.R3 and 2.F3
give diagonal checks: Black is next to a corner on the board edge,
and the queen is two squares diagonally inward from that corner.
The valid half cage and opposition conditions already force this distance; making it
explicit does not change the move. 2.R3 requires opposition on
the a-file or h-file; 2.F3 requires opposition on rank 1 or rank 8.
With Ka5/Qc6 against Ka7 in rank play, 2.R3 plays Qd7+.
With Kd8/Qc6 against Kb8 in file play, 2.F3 plays Qb5+.
This avoids the later corner-knight stalemate
pattern. 2.R4 and 2.F4 give straight checks. With Ke4/Qg5 against
Ke6, 2.R4 plays Qg6+: the special corner condition does not apply.
2.R2 and 2.F2 apply only with the queen on an edge line and Black at knight
distance. With Kb3/Qa4 against Kb6, 2.R2 plays Qc4 across Black's file.
2.R5 and 2.F5 check Black on its own rank or file from two squares away,
so Black must step back. The squares Black could use to step forward
across the queen's old line are all covered. With Kc3/Qf4 against Kd5,
2.R5 plays Qf5+: c4 and d4 are guarded by our king, and the queen on f5
attacks e4. With Kb6/Qe7 against Kc8, 2.R5 plays Qe8, which is mate.
The corner exclusion is the one in 1.1.
2.R6 and 2.F6 move the queen along its own line to knight distance from
Black when Black stands on the next line and no check push applies. With
Kd3/Qa4 against Ke5, our king on d3 is on the rank behind the queen's rank,
one file from Black's file, so 2.R6 plays Qg4 on the other side of Black's
file. Against Kc5, 2.R5 applies first and plays Qa5+. With Kd1/Qf4 against
Ka5, Black is on the a-file, so 2.R6 plays Qc4. In file play with Kb2/Qd4
against Ke8, Black is on rank 8, so 2.F6 plays Qd6. The corner exclusion is
the one in 1.1.
The first case of 2.R8 and 2.F8 places the queen directly in front of our
king, which guards it; it usually checks. With Kd2/Qc3 against Ke4, the
queen is already at knight distance, so 2.R6 does not apply and 2.R8 plays
Qd3+. The corner exclusion is the one in 1.1: with
Kc6/Qe7 against Kb8, Qc7+ Ka8 would leave Black without moves, so 2.R8
plays Qd7, one file further. With Kc3/Qd2 against Kb1 the queen already
stands on that file, and 2.R8 plays the edge wait Qh2.
After a nonmating diagonal check, straight check or check push, restart with 2.R1 in rank
play or 2.F1 in file play, without rechecking phase entry or selecting
the direction again.
The local restrictions in 1.1, 2.R1 and 2.F1 are geometric; the player does
not calculate Black's legal replies to exclude stalemate throughout play.

The [queen-to-knight-distance
verification](../../decisions/kqk-half-knight-queen-move-2026-11-02.md) checks
the current rules: all 144,508 legal starts mate under every permitted choice
and Black reply, with maximum 26 White moves. The [knight-distance tightening
verification](../../decisions/kqk-half-knight-tightening-2026-11-02.md) checks
the knight-distance preference in 2.R1/2.F1 before 2.R6/2.F6, with maximum 31
White moves. The [check-push
verification](../../decisions/kqk-half-check-push-2026-11-01.md) checks
2.R5/2.F5 before the knight-distance preference in 2.R1/2.F1, also with
maximum 31 White moves. The earlier [crossing and close-wait
verification](../../decisions/kqk-half-crossing-close-wait-2026-10-31.md)
checks 2.R2/2.F2 and the wait, then numbered 2.R6/2.F6, before the check push:
all 144,508 legal starts mate, with maximum 37 White moves. The earlier
[diagonal/straight-check
verification](../../decisions/kqk-half-split-check.md) checks all 144,508
legal starts and every permitted choice and Black reply. All mate, with
maximum 47 White moves, assuming the half-move clock is zero in the starting
position. The earlier [local-corner
verification](../../decisions/kqk-half-local-corner-finish.md) measured the
former corner procedure. Its blocked-shift four-move bound does not describe
the revised king-preparation branch. This is implementation verification;
human practice and isolated publication review remain pending.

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
2.R3/2.F3). The
[removal check](../../decisions/kqk-half-remove-evade.md) confirms an unchanged
complete graph and finds that every remaining rule is used.
The [corner-condition adoption](../../decisions/kqk-half-corner-condition.md)
replaces the general stalemate test with the geometric condition, preserving
every choice, continuation and per-start longest line.

## Examples

### Phase one: build a half cage

With White Kd8/Qc7 against Ka8 at startup, the queen is at knight distance from
Black's king in the corner, so there is no valid half cage and phase one is
entered. 1.1 permits Qc8+ and Qc6 to Qc1, each making the smallest valid file
cage.

With White Kc4/Qg4 against Ka4, Qh4 is a 1.2 move. After Ka3 or Ka5,
1.1 still has no move. 1.3 permits Qh1 or Qh8, preparing 1.1 after Black replies.

### Phase two: shrink the half cage and mate

#### Select rank or file

With White Ka1/Qc3 against Ke4, both separating valid half cages exist. Choose
either rank or file play. Selection does not move a piece.

#### Shrinking and mating

During rank play, with White Ka1/Qc5 against Ka8, Qc7 is at knight distance
from Black's corner, so 2.R1 excludes it and supplies Qe7 instead.

During rank play, from White Ka1/Qa5 against Kb8, Qa6 and Qb6+ both
tighten the valid rank cage to depth two. Qa6 is at knight distance from
Black, so 2.R1 plays Qa6.

During rank play, with White Ka1/Qc7 against Ke8, Black is on an edge but
outside the corners.
The local restrictions do not apply: 2.R7 plays Kb2 and Black can reply Kf8.

