# The KQK half-board method

Development instructions, updated 2026-10-15. This draft omits FR3 and FF3
and avoids the corner stalemate with a geometric condition. Further
simplification, publication review and human practice remain pending.

## The words

**King distance.** The larger of the file difference and the rank difference.

**Queen knight distance.** The queen is two files and one rank, or one file
and two ranks, from Black's king.

**Rank cage.** The queen's rank strictly separates the kings. The ranks on
Black's side form the cage. Its **depth** counts those ranks, excluding the
queen's rank.

**File cage.** The queen's file strictly separates the kings. The files on
Black's side form the cage. Its **depth** counts those files, excluding the
queen's file.

A **cage** is a rank cage or a file cage. Both may exist. Neither king may
stand on the separating queen line. **Smaller** means smaller depth on the
axis being considered. These cages differ from the rectangles used by the
KQK cage-knight method.

**Final cage.** A cage of depth one: one rank or one file.

**Empty edge line.** Rank 1, rank 8, the a-file or the h-file, occupied by
neither king. A free corner is a corner occupied by neither king.

**Opposition.** The kings share a rank or file with one square between them.
In rank play they share a file; in file play they share a rank.

**King target square:**

- In rank play, on the rank next to the queen on our king's side, a knight's
  move from Black, towards file h if Black is on files a--d, or towards file a
  if Black is on files e--h.
- In file play, on the file next to the queen on our king's side, a knight's
  move from Black, towards rank 8 if Black is on ranks 1--4, or towards rank 1
  if Black is on ranks 5--8.

**Moving our king towards a square.** Step towards it along the shared rank
or file. If neither is shared, step diagonally, reducing both coordinate
differences. Remain on our king's side of the chosen queen boundary.

## Instructions

### How to perform the instructions

We play White's king and queen, with White to move. Start with phase one;
there is no phase zero. Enter a phase if its entry condition holds; otherwise
skip it. Checkmate ends play.

There are two situations to avoid:

- **If Black's king is in a corner, never move our queen to a square at
  knight distance from it.**
- **If Black's king is in a corner and our queen is already at knight
  distance from it, do not play a king move prescribed by the rules.**

Apply these restrictions before choosing the smallest cage. Use the first rule
that supplies a candidate. If a rule's candidates are all excluded, try the next rule.
If several candidates remain, any may be chosen.

Phase two chooses an axis without moving a piece. After each playing move,
wait for Black's reply before continuing. In phase three, keep the chosen axis
and restart at FR1 or FF1 after each Black reply.

### Phase one: build a cage

**Enter if:** there is no cage.

**Result:** a cage.

- **B1 Cage now.** Move the queen to a square where it cannot be captured,
  forming the smallest available rank cage or the smallest available file cage.
  Either axis is free - Then after any Black move, proceed to phase two.
- **B2 Enter an edge line.** The queen is neither on an empty edge line nor
  in a corner: move it to any square on an empty edge line where Black does not
  attack it - Then after any Black move, proceed to phase two if there is
  a cage; otherwise continue with B1.
- **B3 Go to a corner.** The queen is on an empty edge line or in a corner:
  move it to a free corner where Black does not attack it - Then after any
  Black move, continue with B1.

### Phase two: select rank or file

**Enter if:** there is a cage and no playing direction has been chosen.

**Result:** rank or file play chosen.

- **S1 Choose rank.** If only a rank cage exists, choose rank play - Then
  proceed to phase three without making a move.
- **S2 Choose file.** If only a file cage exists, choose file play - Then
  proceed to phase three without making a move.
- **S3 Choose either.** If both cages exist, choose either direction - Then
  proceed to phase three without making a move.

### Phase three: build the final cage and mate

**Enter if:** rank or file play has been chosen.

**Result:** mate.

#### Rank instructions

- **FR1 Tighten cage.** Move the queen to an unattacked square to tighten
  the rank cage as far as possible - Then after any Black move, continue with
  FR1.
- **FR2 Tighten cage square attacked.** Moving the queen one square along
  its file towards Black would tighten the cage, but that square is attacked:
  move the queen along its rank to the end farther from Black - Then after
  any Black move, continue with FR1.
- **FR4 Check.** If the kings stand in opposition, move the queen along its
  file onto Black's rank to check - Then after any Black move, continue with FR1.
- **FR5 King approach.** If our king is not on the king target square, move
  it towards that square - Then after any Black move, continue with FR1.
- **FR6 Wait.** Move the queen along its rank to the edge file furthest
  from Black. If already there, move it one square inward instead - Then after
  any Black move, continue with FR1.

#### File instructions

- **FF1 Tighten cage.** Move the queen to an unattacked square to tighten
  the file cage as far as possible - Then after any Black move, continue with FF1.
- **FF2 Tighten cage square attacked.** Moving the queen one square along
  its rank towards Black would tighten the cage, but that square is attacked:
  move the queen along its file to the end farther from Black - Then after
  any Black move, continue with FF1.
- **FF4 Check.** If the kings stand in opposition, move the queen along its
  rank onto Black's file to check - Then after any Black move, continue with FF1.
- **FF5 King approach.** If our king is not on the king target square, move
  it towards that square - Then after any Black move, continue with FF1.
- **FF6 Wait.** Move the queen along its file to the edge rank furthest
  from Black. If already there, move it one square inward instead - Then after
  any Black move, continue with FF1.

## Explanations

### Phase one: build a cage

**Information:** Queen only; at most three White moves in the checked model.

B1 compares depth separately on each axis after excluding capture and the
forbidden corner pattern. Keep tied minima and freely choose either axis's minimum.
Queen diagonals are available for B1. B2 and B3 prepare a route when B1 has
no candidate. There is no king-step preparation rule.

Black's reply to B2 can itself create a cage. With White Kb1/Qd7 against Kc3,
B2 permits Qh3; after Kb4 rank 3 separates the kings. B2's continuation then
proceeds to phase two. After B3 the queen stands in a corner, whose lines
cannot separate the kings, so B3 always continues with B1.

### Phase two: select rank or file

Selection happens on White's turn after Black's reply to B1. B1 does not
commit to an axis. Core play keeps the chosen direction.

### Phase three: build the final cage and mate

FR1 and FF1 allow queen diagonals meeting the cage condition; the remaining
queen rules retain their stated straight-line movements. The corner condition
applies to the position left by either piece's move. When the queen already
stands at knight distance from a cornered king, a king approach leaves that
pattern unchanged and is excluded. The existing waiting rule then moves the
queen, even while our king is still off its target.

The condition uses only the corner and knight-move geometry; the player does
not calculate Black's legal replies to test for stalemate. It preserves the
move choices of the earlier general stalemate exclusion for this method.

FR3 and FF3 have been removed; the remaining rule numbers are preserved. At the start
of a legal White turn, Black cannot attack our queen: an adjacent queen would
already be checking Black, and Black cannot end its move in check. This scope
does not say Black can never geometrically attack a queen immediately after
White gives a protected adjacent check.

The independent experimental model mates from all 144,508 legal starts under
all permitted choices and replies, with maximum 47 White moves and a fresh
move counter. See the [global-exclusion investigation](../../decisions/kqk-half-no-stalemate.md).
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

### Phase three: build the final cage and mate

With White Ka1/Qc5 against Ka8, Qc7 leaves the forbidden corner pattern.
FR1 supplies Qe7 instead.

With White Ka1/Qb6 against Ka8, the only unattacked tightening Qc7 leaves
the forbidden corner pattern. FR2 supplies Qh6.

With White Ka1/Qc7 against Ka8, FR5's Kb2 leaves the same forbidden corner
pattern and is excluded.
FR6 supplies Qh7, even though our king has not reached its target.

With White Ka1/Qc7 against Ke8, Black is on an edge but outside the corners.
The condition does not apply: FR5 plays Kb2 and Black can reply Kf8.

With White Ka3/Qc2 against Ka1, FR4 precedes king approach and supplies
Qc1 mate. No startup instruction is needed.
