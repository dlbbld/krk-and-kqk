# The KRK quarter-board method

We play White's king and rook against Black's king, with White to move
in any legal position without castling rights.

The KRK quarter-board method gives concrete instructions for choosing White's
moves, including the mating manoeuvres. We assume that the halfmove clock
is zero in the starting position. Following the instructions leads to
checkmate within 50 White moves, whichever permitted moves White chooses
and however Black replies.

The instructions are written in detail to minimize ambiguity. Their length
gives little indication of how difficult the individual steps are to play.

Text introduced by **Note** provides explanation outside the playing
instructions.

## Plan of play

This plan is an informal overview; the playing instructions follow under
Playing instructions.

1. Connect our king and rook.
2. Build a valid quarter cage.
3. Shrink it to one line.
4. Build the target cage and mate.

**Note:** Once our king and rook are connected, they stay connected, except
during the rare corner start mating manoeuvre and on the mating move of phase five.

## Definitions

### Distances and squares

**King distance (Chebyshev distance).** Compare the file and rank differences.
Use the greater number; if they are equal, use that value.

**Opposition.** The kings share a rank or file with one square between them.

**Square guarded by our king.** A square next to our king, including
diagonally.

**Square attacked by Black's king.** A square next to Black's king, including
diagonally.

**Connected.** Our rook is on a square guarded by our king.

### Quarter cages

**Quarter cage.** Consider the rectangular blocks of board squares whose
opposite corners are the rook's square and a board corner, including both.
We call such a block a quarter cage when Black's king occupies a square of
the block that is not on the rook's rank or file and our king is outside the
whole block. The block's board corner is the quarter cage's corner.

**Valid quarter cage.** A quarter cage that does not consist of two times two squares.

**Invalid quarter cage.** A quarter cage consisting of two times two squares.

**Note:** With our king guarding the rook, Black's king in the corner of an
invalid quarter cage and Black to move, Black has no legal move. The ordinary
building and shrinking rules
therefore require a valid quarter cage.

**Quarter cage size.** The number of squares in the quarter cage. A
smaller quarter cage has fewer squares.

**One-rank quarter cage.** A valid quarter cage whose squares are contained
on exactly two ranks.

**One-file quarter cage.** A valid quarter cage whose squares are contained
on exactly two files.

**One-line quarter cage.** A one-rank quarter cage or a one-file quarter cage.

**King shrink targets.** They exist only when there is a valid quarter cage.
They are the two squares next to the rook towards the quarter cage's
corner: one on the rook's file and one on the rook's rank.

### Finishing squares

**Rook cage lock square.** For a one-line quarter cage, the square of the quarter
cage a knight's move from the quarter cage's corner.

**King cage lock square.** For a one-line quarter cage, the square outside the
quarter cage a knight's move from the quarter cage's corner.

**Target cage.** A one-line quarter cage with our rook on the rook cage lock square
and our king on the king cage lock square.

**Note:** In the target cage, only two squares of the quarter cage are not on the
rook's rank or file: the quarter cage's corner and one square next to it.
Black's king is confined to these two squares.

## How to follow the instructions

A **manoeuvre** is a sequence of numbered White moves, with a Black reply
between successive moves. Perform its steps in order before resuming the
rule checks as instructed.

Each rule and each manoeuvre step begins with a bold heading that describes
its purpose. The headings add no instruction.

Rule numbers identify the phase and the rule within it: **1.1** is the first
rule of phase one. **R** and **F**, where present, identify rank and file play.
The numbered steps in 3.2, 5.R2, 5.F2 and the rare corner start mating manoeuvre are the
moves of a manoeuvre.

Start with the first phase. Enter it only if its entry condition holds;
otherwise proceed to the next phase. Whenever you proceed to a phase,
including when a rule tells you to do so, check its entry condition. If it
does not hold, proceed to the next phase and apply the same check.

**Note:** Phases go forward only. Once you leave or skip a phase, the
instructions never lead you back to it.

When an instruction refers you to a rule, resume checking at the rule you
are referred to, without rechecking the phase's entry condition. This applies
both within the current phase and when a rule in the current phase refers
you to a rule in a later phase. From there, check the rules in order and use
the first one that supplies a candidate.

On entering a phase, check its rules in order and use the first one that
supplies a candidate. If it supplies several candidates, any may be chosen.

The instructions guarantee that a rule whose condition holds supplies at
least one move. They also guarantee that, whenever you enter a phase or
resume checking at the rule you are referred to, one pass through the
applicable rules supplies a move.

An instruction marked (*) allows exactly one move when it applies. This
applies to positions reached by following the method and adds no check
for the player.

**Exit state** describes the position in which a phase is left: after Black's
reply to the phase's last White move, or immediately after that White move if
it delivers the phase's prescribed checkmate. A phase that can end the game
says so in its exit state. It adds no check for the player.

## Playing instructions

### Phase one: connect king and rook

**Enter if:** our king and rook are not connected.

**Exit state:** our king and rook connected, or checkmate.
- **1.1 Rare corner start.** If Black's king is in a corner and the kings
  are in opposition, perform the rare corner start mating manoeuvre.
- **1.2 Connect with a valid quarter cage.** If the rook can move to a square guarded by
  our king so that there is a valid quarter cage, do so - Then after any Black
  move, proceed to phase three.
- **1.3 Connect.** If the
  rook can move to a square guarded by our king, do so - Then after any Black
  move, proceed to phase two.
- **1.4 Prepare the connection.** Move the rook to
  our king's file or an adjacent file, or to our king's rank or an adjacent
  rank, to a square not attacked by Black's king - Then after any Black move,
  continue with 1.1.

### Phase two: build a valid quarter cage

**Enter if:** there is no valid quarter cage.

**Exit state:** a valid quarter cage, or checkmate.
- **2.1 Rare corner start.** If Black's king is in a corner and the kings
  are in opposition, perform the rare corner start mating manoeuvre.
- **2.2 Build a valid quarter cage.** If the rook can move to a square guarded by our king
  which builds a valid quarter cage, do so - Then after any Black move, proceed to phase
  three.
- **2.3 Step the rook off the shared line.** Move the rook to a square
  diagonally next to our king - Then after Black's move, if there is a valid
  quarter cage, proceed to phase three. Otherwise, continue with 2.1.

**Note:** 2.3 is played at most once. After Black's reply there is a valid
quarter cage, or 2.1 or 2.2 supplies the move.

### Phase three: reduce the quarter cage to one line

**Enter if:** there is no one-line quarter cage.

**Exit state:** a one-line quarter cage.

Before checking rules 3.2 and 3.3, determine the king shrink targets from the
rook's current square.

- **3.1 Shrink.** * If the rook can move to a square guarded by our king which
  creates a smaller valid quarter cage with the same quarter cage corner, play the move
  creating the smallest such valid quarter cage. Immediately after moving the
  rook, check whether there is a one-line quarter cage. If so, proceed to phase
  four after Black's reply. Otherwise, continue with 3.1 after Black's reply.
- **3.2 Shrink with king and rook.** If our king can move to a king shrink
  target, perform this two-move manoeuvre:

  1. **King to shrink target.** Move our king to the king shrink target. *
  2. **Shrink with rook.** After Black's reply, if our king is on the rook's rank, move the rook
     one square along its file towards Black's king's rank. Otherwise move
     the rook one square along its rank towards Black's king's file. *

  Immediately after moving the rook, check whether there is a one-line quarter
  cage. If so, proceed to phase four after Black's reply. Otherwise, continue
  with 3.1 after Black's reply.
- **3.3 Approach.** If our king is at king distance two from both king shrink
  targets, move our king along its rank onto the rook's file, or along
  its file onto the rook's rank. Either move may be chosen. Then after any
  Black move, continue with 3.1.
- **3.4 King waiting move.** * If the kings are in opposition, move our king
  out of opposition to the square next to the rook. Otherwise, move our king
  into opposition. Then after any Black move, continue with 3.1.

### Phase four: build the target cage

Before deciding whether to enter phase four, identify the rook cage lock
square and the king cage lock square for the current one-line quarter cage.
These two squares define the target cage. If you enter phase four, use the
same two lock squares and the target cage they define throughout the phase.

**Note:** They do not change while the one-line quarter cage keeps its corner.

**Enter if:** there is no target cage.

**Exit state:** the target cage.

**For a one-rank quarter cage, follow 4.R1–4.R4.**
- **4.R1 Approach or reach the rook cage lock square.** * If the rook is not on the rook cage lock square and can move to a square guarded by our king which creates a
  smaller valid quarter cage with the same quarter cage corner, play the move creating the
  smallest such valid quarter cage - Then after any Black move, continue with
  4.R1.
- **4.R2 Build the target cage.** * If the rook is on the rook cage lock square and our king can move onto the king cage lock square, do so - Then
  after any Black move, continue with 5.R1.
- **4.R3 King backward step to force shrinking.** * If the kings share a
  file with one square between them, move our king onto the rook's file,
  guarding the rook - Then after any Black move, continue with 4.R1.
- **4.R4 Approach the king cage lock square.** *

  - If our king is on the king cage lock square's rank, move our king one
    square along that rank towards the king cage lock square.
  - Otherwise, if our king is on the rook's rank, move our king diagonally to
    the square that guards the rook and is outside the valid quarter cage.
  - Otherwise, move our king one square along its file onto the rook's rank.

  Then after any Black move, continue with 4.R1.

**Otherwise, follow 4.F1–4.F4.**
- **4.F1 Approach or reach the rook cage lock square.** * If the rook is not on the rook cage lock square and can move to a square guarded by our king which creates a
  smaller valid quarter cage with the same quarter cage corner, play the move creating the
  smallest such valid quarter cage - Then after any Black move, continue with
  4.F1.
- **4.F2 Build the target cage.** * If the rook is on the rook cage lock square and our king can move onto the king cage lock square, do so - Then
  after any Black move, continue with 5.F1.
- **4.F3 King backward step to force shrinking.** * If the kings share a
  rank with one square between them, move our king onto the rook's rank,
  guarding the rook - Then after any Black move, continue with 4.F1.
- **4.F4 Approach the king cage lock square.** *

  - If our king is on the king cage lock square's file, move our king one
    square along that file towards the king cage lock square.
  - Otherwise, if our king is on the rook's file, move our king diagonally to
    the square that guards the rook and is outside the valid quarter cage.
  - Otherwise, move our king one square along its rank onto the rook's file.

  Then after any Black move, continue with 4.F1.

### Phase five: mate

**Enter this phase whenever you reach it.**

**Exit state:** checkmate.

**For a one-rank quarter cage, follow 5.R1–5.R2.**
- **5.R1 Mate.** * If Black's king is in the quarter cage's corner, move the
  rook along its file onto Black's king's rank. That is mate.
- **5.R2 Wait and mate.** Perform this two-move manoeuvre:

  1. **Rook waiting move.** Move the rook one square along its file to the square guarded
     by our king. *
  2. **Rank mate.** After Black's reply, move the rook along its file onto Black's
     king's rank. That is mate. *

**Otherwise, for a one-file quarter cage, follow 5.F1–5.F2.**
- **5.F1 Mate.** * If Black's king is in the quarter cage's corner, move the
  rook along its rank onto Black's king's file. That is mate.
- **5.F2 Wait and mate.** Perform this two-move manoeuvre:

  1. **Rook waiting move.** Move the rook one square along its rank to the square guarded
     by our king. *
  2. **File mate.** After Black's reply, move the rook along its rank onto Black's
     king's file. That is mate. *

### Rare corner start mating manoeuvre

Follow A if the kings share a file; follow B if the kings share a rank.

#### A: kings sharing a file

If the rook is on the kings' file or an adjacent file, perform this
three-move manoeuvre:

1. **Prepare rook waiting move.** Move the rook along its rank to file c if
   the kings are on file a, or to file f if the kings are on file h. *
2. **Rook waiting move.** After Black's reply, move the rook one square along its
   file farther from Black's king's rank. If that would leave the board, move
   it one square the other way instead. *
3. **Rank mate.** After Black's reply, move the rook along its file onto
   Black's king's rank. This is mate. *

Otherwise:

1. **Rank mate.** Move the rook along its file onto Black's king's rank.
   This is mate. *

#### B: kings sharing a rank

If the rook is on the kings' rank or an adjacent rank, perform this
three-move manoeuvre:

1. **Prepare rook waiting move.** Move the rook along its file to rank 3 if
   the kings are on rank 1, or to rank 6 if the kings are on rank 8. *
2. **Rook waiting move.** After Black's reply, move the rook one square along its
   rank farther from Black's king's file. If that would leave the board, move
   it one square the other way instead. *
3. **File mate.** After Black's reply, move the rook along its rank onto
   Black's king's file. This is mate. *

Otherwise:

1. **File mate.** Move the rook along its rank onto Black's king's file.
   This is mate. *

**Note:** In either three-move manoeuvre, Black has exactly one legal reply after
the first move and exactly one after the second. No mating search is required.

## Explanations

These explanations add no playing rule. The [illustrated
companion](illustrated/krk-quarter-board.md) introduces the visual plan,
follows complete rank- and file-finish games, and shows the special entry
cases. The definitions and instructions above remain authoritative.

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
2.1 starts the rare corner start mating manoeuvre. Moving our king to b3 instead would stalemate Black.

An invalid quarter cage does not itself trigger the rare corner start mating manoeuvre: 1.1 and 2.1 still use
their stated corner-opposition condition. With our king b3, rook b2 and Black's
king a1, that condition does not hold. 2.2 permits Rc2, building the target
cage; after ...Kb1, 5.R2 finishes with Rc3 Ka1 Rc1#.

### The rare corner start mating manoeuvre

Rules 1.1 and 2.1 recognize corner opposition and call the same explicit
rook-move procedure. This is not a phase, so phases still go forward only.
The manoeuvre ends the game; it never returns to valid quarter cage building.

Our king remains fixed. If the rook is on or next to the kings' edge line,
the first move puts it on file c or f, or on rank 3 or 6, two lines away from
that edge line. The second is a waiting move and the third mates. Black has
only one reply after each of the first two moves:
leave the corner, then return to it. If the rook already stands farther
away, it mates immediately by moving onto Black's king's edge rank or file.

For example, with our king a3, rook b2 and Black's king a1, play
**1. Rc2 Kb1 2. Rc3 Ka1 3. Rc1#**. With the rook initially on b8, play
**1. Rc8 Kb1 2. Rc7 Ka1 3. Rc1#** instead. With our king a3, rook d5 and
Black's king a1, **Rd1#** mates immediately.

The checks in 1.1 and 2.1 remain necessary because Black can enter the trap
after a preparation move. A manoeuvre in progress remembers its next prescribed
rook step, rather than looking for another mating line or rechecking entry.
No general mate-in-two or mate-in-three solving skill is assumed.

### Phase one: connect king and rook

**Information:** Ordinary connection takes at most two White moves, using
the rook. 1.1 instead starts the separate rare corner start mating manoeuvre, which the rook
performs.

After 1.2 our king guards the rook and there is a valid quarter cage,
so play can proceed directly to phase three. 1.3 connects them without a valid quarter cage;
proceed to phase two to build it.

1.4 brings the rook onto a rank or file through or next to our king.
After Black replies, 1.1 is checked first; otherwise 1.2 or 1.3 connects the
pieces. No guarded destination is chosen or remembered during 1.4.

The companion starts one game with our king a3, rook c5 and Black's king b1.
The rook cannot reach a square next to our king in one move. 1.4's
**1. Rb5+** reaches the adjacent file; after the illustrated **1... Kc2**,
**2. Rb4** connects the pieces and shrinks the existing valid quarter cage
from 35 squares to 28. The first move
prepares a connection that was unavailable directly. Other Black replies
must still be handled by the stated continuation.

After a 1.4 preparation, Black may enter the corner and create corner opposition.
The 1.1 check is still needed before attempting the connection. After 1.3,
the pieces are connected and phase two's 2.1 supplies its own corner check.

### Phase two: build a valid quarter cage

**Information:** This phase takes at most four White moves. Only the rook
moves. 2.1 starts the separate rare corner start mating manoeuvre.

When 2.3 is reached, our king and rook share a rank or file. Black's reply can
complete a valid quarter cage: with our king b1 and rook a1 against Black d2,
2.3's Ra2 and Black's Kc3 do so. 2.3's continuation then proceeds to phase three.

### Phase three: reduce the quarter cage to one line

**Information:** This phase takes at most 30 White moves. Either piece
may move.

In 3.1, a shrink keeping the same valid quarter cage corner is possible along only
one axis. Move as far as possible along it while keeping the valid quarter cage;
this creates the smallest available valid quarter cage. A guarded destination may
be one or two squares away.

When the rook cannot shrink, 3.2 performs a two-move manoeuvre. Our king first
reaches a king shrink target and stands on a valid quarter cage wall, so the
valid quarter cage is lost. After Black's reply, complete the manoeuvre with
the rook step: one square across the line our king shares with the rook,
towards Black's king. It restores the valid quarter cage with the same quarter cage corner
and always makes it smaller. A restored one-rank quarter cage or one-file
quarter cage completes phase three; after Black's reply proceed to phase four.
Otherwise, after Black's reply continue with 3.1.

The temporary loss of the valid quarter cage during 3.2 is part of that
manoeuvre. After its king step, continue with the prescribed rook step;
do not restart phase two. Across Black's reply, the only thing to remember is
that this rook step is still to be played; its direction is read from the
current position.

In 3.3, both king shrink targets are two king moves away. Our king is then
diagonally next to the rook, and either of the two guarded orthogonal steps
brings it next to one of them.

3.4 is reached when our king is next to a king shrink target that Black's
king attacks. Black's king is then diagonally next to the rook. If the kings
are in opposition, that target lies between them, and our king steps aside
while guarding the rook. Only one such square exists: the other square next
to the rook within reach is the attacked target. If the kings are not in
opposition, exactly one king move takes the opposition.

In phases three to five, each White turn offers exactly one move except 3.3,
which offers two. Either 3.3 move may be chosen.

### Phase four: build the target cage

**Information:** This phase takes at most 12 White moves. Either piece
may move.

Our king steps onto its target only with the
rook already on its own: 4.R2 or 4.F2 then completes the target cage, and its
continuation goes directly to 5.R1 or 5.F1 in phase five. The target cage
persists after Black's reply, so its entry condition needs no further check.
4.R3, 4.R4, 4.F3 and 4.F4 never complete it.

4.R3 and 4.F3 handle the positions where our king must step away from its
target. With our king c3 and rook d2 against Black c1, the quarter cage's corner is a1:
the rook cage lock square is c2 and the king cage lock square b3. The rook cannot reach
c2, because Black stands on the c-file. Kb3 is legal, but from b3 our king
would no longer guard the rook, so 4.R2 does not apply. The kings share the
c-file with c2 between them, and 4.R3 plays Kd3 onto the rook's file.

With the rook on b2 instead, Black stands on the other side of the rook, so
the quarter cage's corner is h1, with rook and king cage lock squares f2 and g3. Rd2 would make
the valid quarter cage smaller, but it crosses Black's c-file and changes the
valid quarter cage's corner to a1. 4.R1 keeps the same quarter cage corner, so this move is
excluded. 4.R3 plays Kb3. 4.R3 covers exactly these positions: every other
approach move keeps or reduces the distance to the king cage lock square.

When the kings share the edge rank instead, as with our king a1 and rook b2
against Black c1, 4.R3 does not apply. 4.R4 plays Ka2.

Rules 4.R4 and 4.F4 distinguish the line through the king cage lock square,
the line through the rook and the remaining edge line. Their prescribed
steps keep our king outside the valid quarter cage and guard the rook.

### Phase five: mate

**Information:** This phase takes at most two White moves. Only the rook moves.

Think of the waiting rook move as opening the corner for Black while our king
covers the exits away from the edge. Keep our king on the king cage lock square and complete
the rook's waiting-and-mating sequence.

The waiting rook move may temporarily remove the valid quarter cage geometry.
For example, after Rc3 in the a1 rank-finish example below, our king b3 and
rook c3 share a rank. 5.R2's second step still follows directly after Black's
reply. It does not restart phase two or require a new valid quarter cage
before mating.

## Details and examples

### Corner opposition during quarter cage building

White king c1, rook d1, Black king a2. 2.3 permits the rook to step to d2.
After Black enters a1, 2.1 applies: our king is c1 and Black's king is a1.
Perform the rare corner start mating manoeuvre.

[FEN "8/8/8/8/8/8/k7/2KR4 w - - 0 1"].

### Corner opposition after preparing the connection

White king c1, rook e3, Black king a2 permits **1. Re2+ Ka1**. The pieces are
still unconnected after this 1.4 move, but our king is now in corner opposition.
1.1 applies: perform the rare corner start mating manoeuvre. Skipping 1.1 would permit **2. Rb2**, which
stalemates Black; this is why 1.4 continues with 1.1.

### 3.4 when Black guards the king shrink target

White king e5, rook d4, Black king e3. The nearer king shrink target, e4, lies
between the kings. Black guards it, so our king cannot move there. The kings
are in opposition. Play **1.Kd5**, out of opposition to the square next to the
rook. Our king keeps the rook guarded and remains at king distance one from e4.

- **1...Ke2 2.Ke4 Kf2 3.Rd3:** 3.2's king step reaches the king shrink target;
  its rook step restores the smaller valid quarter cage.
- **1...Kf3 2.Re4:** 3.1 can shrink the valid quarter cage with the rook instead.

[FEN "8/8/8/4K3/3R4/4k3/8/8 w - - 0 1"].

With our king on d5 instead, the kings are not in opposition. 3.4 plays
**1.Ke5**, the only move into opposition.

[FEN "8/8/8/3K4/3R4/4k3/8/8 w - - 0 1"].

### Finishing a one-rank quarter cage at a1

These examples illustrate positions within ordinary play.

With our rook on c2 and king on b3, Black is confined to a1 and b1.
This is the target cage:

- Black king on a1: **Rc1#** (5.R1).
- Black king on b1: **Rc3 Ka1 Rc1#** (5.R2).

If the rook has reached c2 but our king has not reached b3, the target cage
is not yet ready. 4.R2 steps onto b3 when our king can; otherwise 4.R3 or 4.R4
moves our king.

### Finishing a one-file quarter cage at a1

With our rook on b3 and king on c2, Black is confined to a1 and a2.
This is the target cage:

- Black king on a1: **Ra3#** (5.F1).
- Black king on a2: **Rc3 Ka1 Ra3#** (5.F2).

If our king has not reached c2, the target cage is not yet ready. 4.F2 steps onto
c2 when our king can; otherwise 4.F3 or 4.F4 moves our king.

### Verification and scope

The [phase-zero removal
record](../../decisions/krk-quarter-no-phase-zero-2026-10-27.md) records the
adopted exclusion. The [explicit corner-mate
verification](../../decisions/krk-quarter-explicit-corner-mate-2026-10-30.md)
checked the corner mating sequence. Fresh
[2026-11-16 verification](../../decisions/approved-method-refinements-2026-11-16.md)
after removal of the king-building rule confirms a maximum of 36 White moves
from all 175,168 legal starting positions, with mean longest line 24.908864633. The recorded bounds cover every
permitted White choice and legal Black reply. They are not optimal-mate
lengths or measurements of human play.

The [verification methodology](../verification-methodology.md) describes the
quarter-board checks of complete candidate sets, the rare corner start mating manoeuvre's remembered
sequence step, 3.2's pending rook step, phase exits and the direct mate after a waiting
move. This explanation gives the plan and crucial cases, not a separate
formal proof. The companion's examples illustrate the procedure.
