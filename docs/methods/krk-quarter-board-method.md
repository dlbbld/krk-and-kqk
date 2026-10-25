# The quarter-board method

## Plan of play

1. Build a quarter-board cage.
2. Shrink it to one line.
3. Build the final cage and mate.

## The words

### Distances

**King distance (Chebyshev distance)** is the larger of the file difference
and the rank difference.

**Connected** means that our king and rook stand next to each other, including
diagonally. A **guarded square** is a square next to our king.

### Cages

**Cage.** Consider the rectangular blocks of board squares whose opposite
corners are the rook's square and a board corner, including both.

In a legal position, we call such a block a **cage** when Black's king
occupies a square of the block that is not on the rook's rank or file,
and our king is outside the whole block.

**Cage size.** The number of squares in the cage. **Smaller** means fewer squares.

**One-line cage.** A cage confining the black king to a single rank or file.

**Rank cage.** A one-line cage along rank 1 or rank 8, with the rook on the
neighbouring rank.

**File cage.** A one-line cage along the a-file or h-file, with the rook on
the neighbouring file.

**Shrink targets.** The two squares next to the rook towards Black:
one on the rook's file towards Black's rank, and one on the rook's rank
towards Black's file.

### Edges and finishing squares

Once king and rook are connected and the cage is one line, determine the
target corner and the two final target squares. These stay fixed while
building the final cage.

**Target corner.** The corner on Black's side of the rook along the confined
rank or file.

There are two squares a knight's move inward from the target corner.
They are the final targets:

**For a rank cage:**

- **Final rook target:** the knight-move square on the rook's rank.
- **Final king target:** the other knight-move square, outside the cage.

**For a file cage:**

- **Final rook target:** the knight-move square on the rook's file.
- **Final king target:** the other knight-move square, outside the cage.

**Final cage.** Our rook and king are on their final targets. Black's king
is confined to two neighbouring edge squares, one of them the target corner.

## How to play

### The method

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

**Enter if:** Either:

- Black's king is in a corner and our king is at king distance two from it; or
- Black's king is one square from a corner along an edge, and our king is
  either in opposition two squares inward from that edge or two diagonal
  steps inward from that corner.

**Exit state:** mate.

- **Z1 Early finish.** Perform the mating task.

#### Phase one: connect king and rook

**Enter if:** our king and rook are not connected.

**Exit state:** our king and rook connected, or checkmate.

- **C1 Corner opposition.** If Black's king is in a corner and our king is in
  opposition along either bordering edge, with one square between the kings,
  perform the mating task.
- **C2 Build the cage.** If the rook can move to a guarded square, building
  a cage, do so - Then after any Black move, proceed to phase three.
- **C3 Connect.** If the rook can move to a guarded square, do so - Then
  after any Black move, proceed to phase two.
- **C4 Prepare the connection.** Move the rook to our king's file or an
  adjacent file, or to our king's rank or an adjacent rank, to a square
  not attacked by the black king - Then after any Black move, continue with C1.

#### Phase two: build the cage

**Enter if:** there is no cage.

**Exit state:** a cage, or checkmate.

- **B1 Corner opposition.** If Black's king is in a corner and our king is in
  opposition along either bordering edge, with one square between the kings,
  perform the mating task.
- **B2 Build with the rook.** If the rook can move to a guarded square
  which builds a cage, do so - Then after any Black move, proceed to phase
  three.
- **B3 Build with the king.** If our king can move to a square where it
  guards the rook and creates a cage, play it - Then after any Black move,
  proceed to phase three.
- **B4 Step the rook off the shared line.** Move the rook one square
  perpendicular to the rank or file it shares with our king - Then after
  Black's move, if there is a cage, proceed to phase three. Otherwise,
  continue with B1.

#### Phase three: reduce the cage to one line

**Enter if:** there is no one-line cage.

**Exit state:** a one-line cage.

- **R1 Shrink.** * If the rook can move to a guarded square which creates a
  smaller cage with the same corner, play the move creating
  the smallest such cage - Then if after White's move there is a rank cage
  or a file cage, after any Black move, proceed to phase four. Otherwise,
  after any Black move, continue with R1.

- **R2 Shrink with king and rook.** If our king can move to a shrink target,
  perform this two-move manoeuvre:

  1. Move our king to the shrink target. *
  2. After Black's reply, move the rook to a guarded square that
     re-establishes the cage with the same corner. *

  If after the rook move there is a rank cage or a file cage, then after
  Black's reply proceed to phase four. Otherwise, after Black's reply
  continue with R1.

- **R3 Move aside.** * If our king is at king distance one from a shrink
  target but cannot step onto it because Black attacks it, move our king
  one step, keeping the rook guarded and staying at king distance one
  from that same shrink target - Then after any Black move, continue with R1.

- **R4 Approach.** Move our king orthogonally to a square that guards
  the rook - Then after any Black move, continue with R1.

#### Phase four: build the final cage

**Enter if:** there is no final cage.

**Exit state:** the final cage.

**For a rank cage, follow FR1–FR5.**

- **FR1 Reach the final rook target.** * If the rook can move along its rank
  onto the **final rook target**, to a guarded square, retaining the one-line
  cage with the same corner, do so - Then after any Black move, continue
  with FR1.

- **FR2 Approach the final rook target.** * If the rook is not on the
  **final rook target** and can move along its rank towards the black king to
  a guarded square **before the final rook target**, retaining the one-line
  cage with the same corner, move to such a square nearest the final rook
  target - Then after any Black move, continue with FR1.

- **FR3 Build the final cage.** * If the rook is on the **final rook target**
  and our king can move onto the **final king target**, do so - Then after
  any Black move, continue with MR1.

- **FR4 King opposition.** * If the kings share a file with one square
  between them, move our king onto the rook's file, guarding the rook -
  Then after any Black move, continue with FR1.

- **FR5 Approach.** * Among the squares our king can move to that **guard the
  rook** and are **outside the cage**, move to the square nearest the **final
  king target** by **king distance** - Then after any Black move, continue
  with FR1.

**For a file cage, follow FF1–FF5.**

- **FF1 Reach the final rook target.** * If the rook can move along its file
  onto the **final rook target**, to a guarded square, retaining the one-line
  cage with the same corner, do so - Then after any Black move, continue
  with FF1.

- **FF2 Approach the final rook target.** * If the rook is not on the
  **final rook target** and can move along its file towards the black king to
  a guarded square **before the final rook target**, retaining the one-line
  cage with the same corner, move to such a square nearest the final rook
  target - Then after any Black move, continue with FF1.

- **FF3 Build the final cage.** * If the rook is on the **final rook target**
  and our king can move onto the **final king target**, do so - Then after
  any Black move, continue with MF1.

- **FF4 King opposition.** * If the kings share a rank with one square
  between them, move our king onto the rook's rank, guarding the rook -
  Then after any Black move, continue with FF1.

- **FF5 Approach.** * Among the squares our king can move to that **guard the
  rook** and are **outside the cage**, move to the square nearest the **final
  king target** by **king distance** - Then after any Black move, continue
  with FF1.

#### Phase five: mate

**Enter if:** there is the final cage.

**Exit state:** checkmate.

**For a rank cage, follow MR1–MR2.**

- **MR1 Mate.** * The black king is in the target corner: move the rook along
  its file onto the black king's edge rank. That is mate.

- **MR2 Wait for the corner.** * The black king is on the other square of the
  final cage: move the rook one square along its file away from the edge -
  Then after any Black move, play MR1.

**For a file cage, follow MF1–MF2.**

- **MF1 Mate.** * The black king is in the target corner: move the rook along
  its rank onto the black king's edge file. That is mate.

- **MF2 Wait for the corner.** * The black king is on the other square of the
  final cage: move the rook one square along its rank away from the edge -
  Then after any Black move, play MF1.

#### Mating task

Find a forced mate in at most three White moves and play it through to
checkmate. The limit applies to the whole task. Once started, complete it
instead of continuing with another rule or phase.

## Explanations

### Remember the five goals

Bring the rook beside our king, build a cage, reduce it to one line, prepare
the finishing position, then finish with the rook. Think of our king as the
rook's bodyguard and the rook's rank and file as the cage walls.

A starting position may let you begin with a later phase. During play, each
rule's continuation says where to go next.

The cage definition describes geometry. Guarding is required by the
individual cage-building, shrinking and restoration instructions. A geometric
cage can exist with an unguarded rook; phase one still connects the pieces
before ordinary cage play. In particular, R2's guarded rook destination singles
out the restoring move even when other rook moves could restore the geometry.

### Phase zero

**Information:** The mating task takes at most three White moves. Either
piece may move.

Check whether the position matches phase zero's entry. In each such position,
White can mate in at most three moves. The entry gives the three pictures
to recognise before entering the ordinary phases.

Remember three pictures: corner opposition, a corner with our king on a
diagonal or knight post, and Black beside a corner. These short mating tasks
avoid stalemate while keeping the ordinary instructions lean; their purpose
is not to shorten mates overall.

During connection and cage building, remember the corner-opposition check of
C1 and B1 before making an ordinary move. Once a mating task applies, concentrate on completing
that mate even when the king positions change.

Any forced mating sequence within the limit may be chosen. The allowance
belongs to the complete task: after its first White move, at most two White
moves remain. C1 and B1 start the mating task and finish the game. They check
only corner opposition, not the other phase-zero pictures, and do not return
to connection and cage building.

### Phase one: connect king and rook

**Information:** Ordinary connection takes at most two White moves, using
the rook. C1 instead starts the separate mating task, in which either piece
may move.

C2 connects the pieces and creates a cage, so play
can proceed directly to phase three. C3 connects them without a cage;
proceed to phase two to build it.

C4 brings the rook onto a rank or file through or next to our king.
After Black replies, C1 is checked first; otherwise C2 or C3 connects the
pieces. No guarded destination is chosen or remembered during C4.

After a C4 preparation, Black may enter the corner and create corner opposition.
The C1 check is still needed before attempting the connection. After C3,
the pieces are connected and phase two's B1 supplies its own corner check.

### Phase two: build the cage

**Information:** Ordinary cage building takes at most two White moves.
Either piece may move. B1 instead starts the separate mating task.

When B4 is reached, our king and rook share a rank or file. Black's reply
can complete a cage: with our king b1 and rook a1 against Black d2, B4's Ra2
and Black's Kc3 do so. B4's continuation then proceeds to phase three.

### Phase three: reduce the cage to one line

**Information:** This phase takes at most 30 White moves. Either piece
may move.

In R1, a shrink keeping the same cage corner is possible along only one
axis. Move as far as possible along it while keeping the cage; this creates
the smallest available cage. A guarded destination may be one or two squares away.

When the rook cannot shrink, R2 performs a two-move manoeuvre. Our king first
reaches a shrink target and stands on a cage wall, so the cage is lost.
After Black's reply, complete the manoeuvre with the unique guarded rook move
that restores it with the same corner. This restoration always makes a smaller
cage. A restored rank or file cage completes phase three; after Black's reply
proceed to phase four. Otherwise, after Black's reply continue with R1.

If Black attacks the nearby target, R3 moves our king aside while guarding
the rook. Otherwise R4 moves our king orthogonally. In R4, both shrink
targets are two king moves away; either of the two guarded orthogonal
steps brings our king closer to one of them.

In phases three to five, each White turn offers exactly one move except R4,
which offers two. Either R4 move may be chosen.

### Phase four: build the final cage

**Information:** This phase takes at most 12 White moves. Either piece
may move.

Remember both final targets. Our king steps onto its target only with the
rook already on its own: FR3 or FF3 then completes the final cage, and its
continuation goes directly to MR1 or MF1 in phase five. The final cage
persists after Black's reply, so its entry condition needs no further check.
FR4, FR5, FF4 and FF5 never complete it.

FR4 and FF4 handle the positions where our king must step away from its
target. With our king c3 and rook d2 against Black c1, the target corner is a1:
the final rook target is c2 and the final king target b3. The rook cannot reach
c2, because Black stands on the c-file. Kb3 is legal, but from b3 our king
would no longer guard the rook, so FR3 does not apply. The kings share the
c-file with c2 between them, and FR4 plays Kd3 onto the rook's file.

With the rook on b2 instead, Black stands on the other side of the rook, so
the target corner is h1, with final targets f2 and g3. Rd2 would make the cage
smaller, but it crosses Black's c-file and changes the cage's corner to a1.
FR2 keeps the same corner, so this move is excluded. FR4 plays
Kb3. FR4 covers exactly these positions: every other approach move keeps or
reduces the distance to the final king target.

When the kings share the edge rank instead, as with our king a1 and rook b2
against Black c1, FR4 does not apply. FR5 plays Ka2.

In FR5 and FF5, keeping our king outside the cage and guarding the rook take
priority over a direct approach.

### Phase five: mate

**Information:** This phase takes at most two White moves. Only the rook moves.

Think of the waiting rook move as opening the corner for Black while our king
covers the inward exits. Keep our king on the final king target and complete
the rook's waiting-and-mating sequence.

## Details and examples

### Corner opposition during cage building

White king c1, rook d1, Black king a2 does not match any phase-zero position.
B4 permits the rook to step to d2. After Black enters a1, B1 applies:
our king is c1 and Black's king is a1. Perform the mating task.

[FEN "8/8/8/8/8/8/k7/2KR4 w - - 0 1"].

### Corner opposition after preparing the connection

White king c1, rook e3, Black king a2 permits **1. Re2+ Ka1**. The pieces are
still unconnected after this C4 move, but our king is now in corner opposition.
C1 applies: perform the mating task. Skipping C1 would permit **2. Rb2**, which stalemates
Black; this is why C4 continues with C1.

### Phase-zero positions at a1

The fastest mate depends on the rook's square. These examples cover every
king placement; every Black reply shown is forced. Rotate or reflect the
positions for the other corners.

| Picture | Black king | Our king | Our rook | Fastest mate |
| --- | --- | --- | --- | --- |
| Corner opposition | a1 | a3 | h8 | 1.Rh1# |
| Corner opposition | a1 | c1 | h8 | 1.Ra8# |
| Diagonal or knight post | a1 | c3 | h8 | 1.Kb3 Kb1 2.Rh1# |
| Diagonal or knight post | a1 | c3 | b2 | 1.Rc2 Kb1 2.Kb3 Ka1 3.Rc1# |
| Diagonal or knight post | a1 | b3 | h8 | 1.Rh1# |
| Diagonal or knight post | a1 | c2 | h8 | 1.Ra8# |
| Beside the corner | b1 | b3 | h8 | 1.Rh1# |
| Beside the corner | b1 | c3 | h8 | 1.Ra8 Kc1 2.Ra1# |
| Beside the corner | a2 | c2 | h8 | 1.Ra8# |
| Beside the corner | a2 | c3 | h8 | 1.Rh1 Ka3 2.Ra1# |

### R3 when Black guards the shrink target

White king e5, rook d4, Black king e3. The nearer shrink target, e4, lies between the
kings. Black guards it, so our king cannot move there. Play **1.Kd5**, keeping
the rook guarded and remaining at king distance one from e4.

- **1...Ke2 2.Ke4 Kf2 3.Rd3:** R2's king step reaches the shrink target;
  its rook step restores the smaller cage.
- **1...Kf3 2.Re4:** R1 can shrink the cage with the rook instead.

[FEN "8/8/8/4K3/3R4/4k3/8/8 w - - 0 1"].

### Finishing a rank cage at a1

These examples illustrate positions within ordinary play, after the initial
phase-zero check. If used as starting positions, phase zero would own their mating task.

With our rook on c2 and king on b3, Black is confined to a1 and b1.
This is the final cage:

- Black king on a1: **Rc1#** (MR1).
- Black king on b1: **Rc3 Ka1 Rc1#** (MR2, then MR1).

If the rook has reached c2 but our king has not reached b3, the final cage
is not yet ready. FR3 steps onto b3 when our king can; otherwise FR4 or FR5
moves our king.

### Finishing a file cage at a1

With our rook on b3 and king on c2, Black is confined to a1 and a2.
This is the final cage:

- Black king on a1: **Ra3#** (MF1).
- Black king on a2: **Rc3 Ka1 Ra3#** (MF2, then MF1).

If our king has not reached c2, the final cage is not yet ready. FF3 steps onto
c2 when our king can; otherwise FF4 or FF5 moves our king.
