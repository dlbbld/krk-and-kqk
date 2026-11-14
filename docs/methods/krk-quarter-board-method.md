# The quarter-board method

The instructions are written in detail to minimize ambiguity. Their length
gives little indication of how difficult the individual steps are to play.
In my informal judgment, the steps are generally straightforward for an
average club player, though practical usability has not been tested.

## Plan of play

This plan is an informal overview; the playing instructions follow under
How to play.

1. Connect our king and rook.
2. Build a valid quarter cage.
3. Shrink it to one line.
4. Build the target cage and mate.

Note: Once our king and rook are connected, they stay connected, except
during the mating task and on the mating move.

## The words

### Distances and squares

**King distance (Chebyshev distance).** Compare the file and rank differences.
Use the greater number; if they are equal, use that value.

**Opposition.** The kings share a rank or file with one square between them.

**Square guarded by our king.** A square next to our king, including
diagonally.

**Bordering edge.** An edge rank or file meeting at Black's corner.

**Connected.** Our king and rook stand next to each other, including
diagonally.

### Quarter cages

**Quarter cage.** Consider the rectangular blocks of board squares whose
opposite corners are the rook's square and a board corner, including both.
We call such a block a quarter cage when Black's king occupies a square of
the block that is not on the rook's rank or file and our king is outside the
whole block. The block's board corner is the quarter cage's corner.

**Valid quarter cage.** A quarter cage that does not consist of two times two squares.

**Invalid quarter cage.** A quarter cage consisting of two times two squares.

Note: With our king guarding the rook, Black's king in the corner of this
block has no legal move. The ordinary building and shrinking rules
therefore require a valid quarter cage.

**Quarter cage size.** The number of squares in the quarter cage. A
smaller quarter cage has fewer squares.

**One-rank quarter cage.** A valid quarter cage whose squares lie on exactly two ranks.

**One-file quarter cage.** A valid quarter cage whose squares lie on exactly two files.

**One-line quarter cage.** A one-rank quarter cage or a one-file quarter cage.

**King shrink targets.** They exist only when there is a valid quarter cage.
They are the two squares next to the rook towards the quarter cage's
corner: one on the rook's file and one on the rook's rank.

### Finishing squares

**Final rook target.** For a one-line quarter cage, the square of the quarter
cage a knight's move from the quarter cage's corner.

**Final king target.** For a one-line quarter cage, the square outside the
quarter cage a knight's move from the quarter cage's corner.

**Target cage.** A one-line quarter cage with our rook on the final rook target
and our king on the final king target.

Note: In the target cage, only two squares of the quarter cage are not on the
rook's rank or file: the quarter cage's corner and one square next to it.
Black's king is confined to these two squares.

## How to play

Rule numbers identify the phase and the rule within it: **1.1** is the first
rule of phase one. **R** and **F**, where present, identify rank and file play.
**3.2(2)** identifies step 2 of rule **3.2**, not a separate rule.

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

**Exit state** describes the position in which a phase is left: the position
after Black's reply to the phase's last White move. A phase that can end the
game says so in its exit state. It adds no check for the player.

**Note:** The instructions are designed so that a rule whose condition holds
always has a move to play, and so that, whenever you enter a phase, one pass
through its rules provides a move. We assume that the
half-move clock is zero in the starting position. Following the rules leads
to mate within 50 White moves, whichever permitted candidates and Black
replies are chosen.

#### Phase one: connect king and rook

**Enter if:** our king and rook are not connected.

**Exit state:** our king and rook connected, or checkmate.
- **1.1 Stalemate trap.** If Black's king is in a corner and our king is in
  opposition along either bordering edge, perform the mating task.
- **1.2 Build the quarter cage.** If the rook can move to a square guarded by
  our king so that there is a valid quarter cage, do so - Then after any Black
  move, proceed to phase three.
- **1.3 Connect.** If the
  rook can move to a square guarded by our king, do so - Then after any Black
  move, proceed to phase two.
- **1.4 Prepare the connection.** Move the rook to
  our king's file or an adjacent file, or to our king's rank or an adjacent
  rank, to a square not attacked by the black king - Then after any Black move,
  continue with 1.1.

#### Phase two: build the quarter cage

**Enter if:** there is no quarter cage or there is an invalid quarter cage.

**Exit state:** a valid quarter cage, or checkmate.
- **2.1 Stalemate trap.** If Black's king is in a corner and our king is in
  opposition along either bordering edge, perform the mating task.
- **2.2 Build with the rook.** If the rook can move to a square guarded by our king
  which builds a valid quarter cage, do so - Then after any Black move, proceed to phase
  three.
- **2.3 Build with the king.** If our king can move to a square where it
  guards the rook and creates a valid quarter cage, play it - Then after any Black move,
  proceed to phase three.
- **2.4 Step the rook off the shared line.** If the rook is on our king's
  rank, move it one square along its file, in either direction. Otherwise the
  rook is on our king's file: move it one square along its rank, in either
  direction - Then after Black's move, if there is a valid quarter cage, proceed
  to phase three. Otherwise, continue with 2.1.

#### Phase three: reduce the quarter cage to one line

**Enter if:** there is no one-line quarter cage.

**Exit state:** a one-line quarter cage.

Note: The king shrink targets change with every rook move and stay the same
otherwise if defined.
- **3.1 Shrink.** * If the rook can move to a square guarded by our king which
  creates a smaller valid quarter cage with the same corner, play the move
  creating the smallest such valid quarter cage - Then if after White's move
  there is a one-rank quarter cage or a one-file quarter cage, after any Black move, proceed to
  phase four. Otherwise, after any Black move, continue with 3.1.
- **3.2 Shrink with king and rook.** Determine the king shrink targets from the
  rook's current square. If our king can move to one of them, perform this
  two-move manoeuvre:

  1. Move our king to the king shrink target. *
  2. After Black's reply, if our king is on the rook's rank, move the rook
     one square along its file towards Black's king's rank. Otherwise move
     the rook one square along its rank towards Black's king's file. *

  If after the rook move there is a one-rank quarter cage or a one-file quarter cage, then after
  Black's reply proceed to phase four. Otherwise, after Black's reply
  continue with 3.1.
- **3.3 Move aside.** * If our king is at king distance one from a king shrink
  target but cannot step onto it because Black attacks it, move our king
  one step to a square that guards the rook, staying at king distance one
  from that same king shrink target - Then after any Black move, continue with 3.1.
- **3.4 Approach.** Move our king to another square that guards the rook -
  Then after any Black move, continue with 3.1.

#### Phase four: build the target cage

Determine the final rook target and the final king target; together they
define the target cage. Use them wherever this phase names them.

Note: They do not change while the one-line quarter cage keeps its corner.

**Enter if:** there is no target cage.

**Exit state:** the target cage.

**For a one-rank quarter cage, follow 4.R1–4.R5.**
- **4.R1 Reach the final rook target.** * If the rook can move along its rank
  onto the **final rook target**, to a square guarded by our king, retaining
  the one-line quarter cage with the same corner, do so - Then after any Black
  move, continue with 4.R1.
- **4.R2 Approach the final rook target.** * If the rook is not on the **final
  rook target** and can move along its rank towards the black king to a square
  guarded by our king **before the final rook target**, retaining the one-line
  quarter cage with the same corner, move to such a square nearest the final
  rook target - Then after any Black move, continue with 4.R1.
- **4.R3 Build the target cage.** * If the rook is on the **final rook
  target** and our king can move onto the **final king target**, do so - Then
  after any Black move, continue with 5.R1.
- **4.R4 Temporary backward step for king opposition.** * If the kings share a
  file with one square between them, move our king onto the rook's file,
  guarding the rook - Then after any Black move, continue with 4.R1.
- **4.R5 Approach.** * Among the squares our king can move to that **guard the
  rook** and are **outside the valid quarter cage**, move to the square
  nearest the **final king target** by **king distance** - Then after any
  Black move, continue with 4.R1.

**Otherwise, for a one-file quarter cage, follow 4.F1–4.F5.**
- **4.F1 Reach the final rook target.** * If the rook can move along its file
  onto the **final rook target**, to a square guarded by our king, retaining
  the one-line quarter cage with the same corner, do so - Then after any Black
  move, continue with 4.F1.
- **4.F2 Approach the final rook target.** * If the rook is not on the **final
  rook target** and can move along its file towards the black king to a square
  guarded by our king **before the final rook target**, retaining the one-line
  quarter cage with the same corner, move to such a square nearest the final
  rook target - Then after any Black move, continue with 4.F1.
- **4.F3 Build the target cage.** * If the rook is on the **final rook
  target** and our king can move onto the **final king target**, do so - Then
  after any Black move, continue with 5.F1.
- **4.F4 Temporary backward step for king opposition.** * If the kings share a
  rank with one square between them, move our king onto the rook's rank,
  guarding the rook - Then after any Black move, continue with 4.F1.
- **4.F5 Approach.** * Among the squares our king can move to that **guard the
  rook** and are **outside the valid quarter cage**, move to the square
  nearest the **final king target** by **king distance** - Then after any
  Black move, continue with 4.F1.

#### Phase five: mate

**Enter if:** there is the target cage.

**Exit state:** checkmate.

**For a one-rank quarter cage, follow 5.R1–5.R2.**
- **5.R1 Mate.** * If the black king is in the quarter cage's corner, move the
  rook along its file onto the black king's edge rank. That is mate.
- **5.R2 Wait and mate.** Perform this two-move manoeuvre:

  1. Move the rook one square along its file to the square guarded by our
     king. *
  2. After Black's reply, move the rook along its file onto the black king's
     edge rank. That is mate. *

**Otherwise, for a one-file quarter cage, follow 5.F1–5.F2.**
- **5.F1 Mate.** * If the black king is in the quarter cage's corner, move the
  rook along its rank onto the black king's edge file. That is mate.
- **5.F2 Wait and mate.** Perform this two-move manoeuvre:

  1. Move the rook one square along its rank to the square guarded by our
     king. *
  2. After Black's reply, move the rook along its rank onto the black king's
     edge file. That is mate. *

#### Mating task

Follow A if the kings share a file; follow B if the kings share a rank.

##### A: kings sharing a file

If the rook is on the kings' file or an adjacent file, perform this
three-move manoeuvre:

1. Move the rook along its rank to the file **two files away from the
   kings' edge file**. *
2. After Black's reply, move the rook one square along its file **farther
   from Black's king's rank**. If that would leave the board, move it one
   square the other way instead. *
3. After Black's reply, move the rook along its file onto **Black's king's
   rank**. This is mate. *

Otherwise:

1. Move the rook along its file onto **Black's king's rank**. This is mate. *

##### B: kings sharing a rank

If the rook is on the kings' rank or an adjacent rank, perform this
three-move manoeuvre:

1. Move the rook along its file to the rank **two ranks away from the
   kings' edge rank**. *
2. After Black's reply, move the rook one square along its rank **farther
   from Black's king's file**. If that would leave the board, move it one
   square the other way instead. *
3. After Black's reply, move the rook along its rank onto **Black's king's
   file**. This is mate. *

Otherwise:

1. Move the rook along its rank onto **Black's king's file**. This is mate. *

Note: In either three-move manoeuvre, Black has exactly one legal reply after
the first move and exactly one after the second. No mating search is required.

## Explanations

These explanations add no playing rule. The [illustrated companion](illustrated/krk-quarter-board.md)
introduces the visual plan, follows complete rank- and file-finish games, and
shows the special entry cases. The definitions and instructions above remain
authoritative.

### Remember the five goals

Bring the rook beside our king, build a valid quarter cage, reduce it to one
line, prepare the finishing position, then finish with the rook. Think of our
king as the rook's bodyguard and the rook's rank and file as the valid quarter
cage walls.

A starting position may let you begin with a later phase. During play, each
rule's continuation says where to go next.

The quarter cage definition describes geometry. Guarding is required by the
individual building, shrinking and restoration instructions. A
quarter cage can exist with an unguarded rook; phase one still
connects the pieces before ordinary valid quarter cage play. 3.2's rook step
is one square next to our king, so the rook stays guarded.

### Why two times two quarter cages are invalid

A quarter cage of two times two squares is invalid and does not qualify as
an ordinary one-line quarter cage. With our king a3, rook b2 and Black's king
a1, the pieces are connected but their quarter cage is invalid. Phase two's
2.1 starts the mating task. Moving our king to b3 instead would stalemate Black.

An invalid quarter cage does not itself trigger a mating task: 1.1 and 2.1 still use
their stated corner-opposition condition. With our king b3, rook b2 and Black's
king a1, that condition does not hold. 2.2 permits Rc2, building the target
cage; after ...Kb1, 5.R2 finishes with Rc3 Ka1 Rc1#.

### The mating task

Rules 1.1 and 2.1 recognize corner opposition and call the same explicit
rook-move procedure. This is not a phase, so phases still go forward only.
The task ends the game; it never returns to valid quarter cage building.

Our king remains fixed. If the rook is on or next to the kings' edge line,
the first move puts it two lines away from that edge line, the second is a
waiting move and
the third mates. Black has only one reply after each of the first two moves:
leave the corner, then return to it. If the rook already stands farther
away, it mates immediately by moving onto Black's edge rank or file.

For example, with our king a3, rook b2 and Black's king a1, play
**1. Rc2 Kb1 2. Rc3 Ka1 3. Rc1#**. With the rook initially on b8, play
**1. Rc8 Kb1 2. Rc7 Ka1 3. Rc1#** instead. With our king a3, rook d5 and
Black's king a1, **Rd1#** mates immediately.

The checks in 1.1 and 2.1 remain necessary because Black can enter the trap
after a preparation move. A task in progress remembers its next prescribed
rook step, rather than looking for another mating line or rechecking entry.
No general mate-in-two or mate-in-three solving skill is assumed.

### Phase one: connect king and rook

**Information:** Ordinary connection takes at most two White moves, using
the rook. 1.1 instead starts the separate mating task, in which either piece
may move.

1.2 connects the pieces and creates a valid quarter cage, so play
can proceed directly to phase three. 1.3 connects them without a valid quarter cage;
proceed to phase two to build it.

1.4 brings the rook onto a rank or file through or next to our king.
After Black replies, 1.1 is checked first; otherwise 1.2 or 1.3 connects the
pieces. No guarded destination is chosen or remembered during 1.4.

The companion starts one game with our king a3, rook c5 and Black's king b1.
The rook cannot reach a square next to our king in one move. 1.4's
**1. Rb5+** reaches the adjacent file; after the illustrated **1... Kc2**,
**2. Rb4** connects the pieces and builds a valid quarter cage. The first move
prepares a connection that was unavailable directly. Other Black replies
must still be handled by the stated continuation.

After a 1.4 preparation, Black may enter the corner and create corner opposition.
The 1.1 check is still needed before attempting the connection. After 1.3,
the pieces are connected and phase two's 2.1 supplies its own corner check.

### Phase two: build the quarter cage

**Information:** Ordinary valid quarter cage building takes at most two White moves.
Either piece may move. 2.1 instead starts the separate mating task.

When 2.4 is reached, our king and rook share a rank or file. Black's reply can
complete a valid quarter cage: with our king b1 and rook a1 against Black d2,
2.4's Ra2 and Black's Kc3 do so. 2.4's continuation then proceeds to phase three.

### Phase three: reduce the quarter cage to one line

**Information:** This phase takes at most 30 White moves. Either piece
may move.

In 3.1, a shrink keeping the same valid quarter cage corner is possible along only
one axis. Move as far as possible along it while keeping the valid quarter cage;
this creates the smallest available valid quarter cage. A guarded destination may
be one or two squares away.

When the rook cannot shrink, 3.2 performs a two-move manoeuvre. Our king first
reaches a king shrink target and stands on a valid quarter cage wall, so the valid quarter cage is lost. After Black's reply, complete the manoeuvre with the
rook step: one square across the line our king shares with the rook, towards
Black's king. It restores the valid quarter cage with the same corner and
always makes it smaller. A restored one-rank quarter cage or one-file quarter cage
completes phase three; after Black's reply proceed to phase four. Otherwise,
after Black's reply continue with 3.1.

The temporary loss of the valid quarter cage during 3.2 is part of that
manoeuvre. After its king step, continue with the prescribed rook step;
do not restart phase two. The rook step is read from the current position;
nothing has to be remembered across Black's reply.

If Black attacks the nearby target, 3.3 moves our king aside while guarding
the rook. Otherwise 3.4 moves our king orthogonally. In 3.4, both king shrink
targets are two king moves away; either of the two guarded orthogonal
steps brings our king closer to one of them.

In phases three to five, each White turn offers exactly one move except 3.4,
which offers two. Either 3.4 move may be chosen.

### Phase four: build the target cage

**Information:** This phase takes at most 12 White moves. Either piece
may move.

Our king steps onto its target only with the
rook already on its own: 4.R3 or 4.F3 then completes the target cage, and its
continuation goes directly to 5.R1 or 5.F1 in phase five. The target cage
persists after Black's reply, so its entry condition needs no further check.
4.R4, 4.R5, 4.F4 and 4.F5 never complete it.

4.R4 and 4.F4 handle the positions where our king must step away from its
target. With our king c3 and rook d2 against Black c1, the quarter cage's corner is a1:
the final rook target is c2 and the final king target b3. The rook cannot reach
c2, because Black stands on the c-file. Kb3 is legal, but from b3 our king
would no longer guard the rook, so 4.R3 does not apply. The kings share the
c-file with c2 between them, and 4.R4 plays Kd3 onto the rook's file.

With the rook on b2 instead, Black stands on the other side of the rook, so the
quarter cage's corner is h1, with final targets f2 and g3. Rd2 would make the valid quarter cage smaller, but it crosses Black's c-file and changes the valid quarter
cage's corner to a1. 4.R2 keeps the same corner, so this move is excluded. 4.R4
plays Kb3. 4.R4 covers exactly these positions: every other approach move keeps
or reduces the distance to the final king target.

When the kings share the edge rank instead, as with our king a1 and rook b2
against Black c1, 4.R4 does not apply. 4.R5 plays Ka2.

In 4.R5 and 4.F5, keeping our king outside the valid quarter cage and guarding the
rook take priority over a direct approach.

### Phase five: mate

**Information:** This phase takes at most two White moves. Only the rook moves.

Think of the waiting rook move as opening the corner for Black while our king
covers the exits away from the edge. Keep our king on the final king target and complete
the rook's waiting-and-mating sequence.

The waiting rook move may temporarily remove the valid quarter cage geometry.
For example, after Rc3 in the a1 rank-finish example below, our king b3 and
rook c3 share a rank. 5.R2's second step still follows directly
after Black's reply. It does not restart phase two or require a new valid quarter cage before mating.

## Details and examples

### Corner opposition during quarter cage building

White king c1, rook d1, Black king a2. 2.4 permits the rook to step to d2. After Black enters a1, 2.1 applies:
our king is c1 and Black's king is a1. Perform the mating task.

[FEN "8/8/8/8/8/8/k7/2KR4 w - - 0 1"].

### Corner opposition after preparing the connection

White king c1, rook e3, Black king a2 permits **1. Re2+ Ka1**. The pieces are
still unconnected after this 1.4 move, but our king is now in corner opposition.
1.1 applies: perform the mating task. Skipping 1.1 would permit **2. Rb2**, which
stalemates Black; this is why 1.4 continues with 1.1.

### 3.3 when Black guards the king shrink target

White king e5, rook d4, Black king e3. The nearer king shrink target, e4, lies
between the kings. Black guards it, so our king cannot move there. Play
**1.Kd5**, keeping the rook guarded and remaining at king distance one from e4.

- **1...Ke2 2.Ke4 Kf2 3.Rd3:** 3.2's king step reaches the king shrink target;
  its rook step restores the smaller valid quarter cage.
- **1...Kf3 2.Re4:** 3.1 can shrink the valid quarter cage with the rook instead.

[FEN "8/8/8/4K3/3R4/4k3/8/8 w - - 0 1"].

### Finishing a one-rank quarter cage at a1

These examples illustrate positions within ordinary play.

With our rook on c2 and king on b3, Black is confined to a1 and b1.
This is the target cage:

- Black king on a1: **Rc1#** (5.R1).
- Black king on b1: **Rc3 Ka1 Rc1#** (5.R2).

If the rook has reached c2 but our king has not reached b3, the target cage
is not yet ready. 4.R3 steps onto b3 when our king can; otherwise 4.R4 or 4.R5
moves our king.

### Finishing a one-file quarter cage at a1

With our rook on b3 and king on c2, Black is confined to a1 and a2.
This is the target cage:

- Black king on a1: **Ra3#** (5.F1).
- Black king on a2: **Rc3 Ka1 Ra3#** (5.F2).

If our king has not reached c2, the target cage is not yet ready. 4.F3 steps onto
c2 when our king can; otherwise 4.F4 or 4.F5 moves our king.

### Verification and scope

The [phase-zero removal record](../../decisions/krk-quarter-no-phase-zero-2026-10-27.md)
records the adopted exclusion. The [explicit mating-task verification](../../decisions/krk-quarter-explicit-corner-mate-2026-10-30.md)
checks the current rook sequence and confirms a maximum of 36 White moves
from all 175,168 legal starting positions. The recorded bounds cover every permitted
White choice and legal Black reply. They are not optimal-mate lengths or
measurements of human play.

The [verification methodology](../verification-methodology.md) describes the
quarter-board checks of complete candidate sets, the mating task's remembered
sequence step, 3.2's pending rook step, phase exits and the direct mate after a waiting
move. This explanation gives the plan and crucial cases, not a separate
formal proof. The companion's examples are not a practical usability study;
practical usability has not been tested.
