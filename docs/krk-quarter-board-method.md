# The quarter-board method, written out

The quarter-board method stated as instructions. The method is still being
developed; its remaining questions are listed after the playing instructions.

## How to play

### The words

**Cage.** The rook's rank and file, together with two board edges, bound a
rectangle containing the black king. The cage includes its bordering rook
rank and file and the square the rook stands on. There is no cage if our
king stands in this rectangle, or if the black king stands on the rook's
rank or file.

**Size.** Count the squares of the cage **without the rook's rank or file**.
**Smaller** means fewer of these squares.

**One-line cage.** A cage confining the black king to a single rank or file.

**Target corner.** The corner towards which we are driving the black king
along the one-line cage.

**Last cage.** The cage confining the black king to two squares beside a
corner, from which the finishing instructions below apply.

**Connected** means that our king and rook stand next to each other, including
diagonally. A **protected square** is a square next to our king.

**Manhattan distance** is the file difference plus the rank difference.
**King distance (Chebyshev distance)** is the larger of those two differences.

### The method in short

#### How to perform the instructions

Check **Q1** once, before the first move. If the starting position matches Q1,
complete its mating task. Otherwise use the five phases below.

Follow the phases in this order. If a phase's goal is already reached,
continue to the next phase:

1. **Connect king and rook.** If they are not connected, use **C1–C2**.
2. **Build the cage.** If there is no cage, use **B1–B3**.
3. **Reduce the cage to one line.** If there is not yet a one-line cage,
   use **R1–R2**.
4. **Build the last cage.** Follow **PR1–PR2** for a rank cage or
   **PF1–PF2** for a file cage until the finishing position described in
   **F** is reached.
5. **Finish.** Follow **F1–F3** to mate.

For C, B, R, PR, PF and F, **start at the first rule and take the first rule
that applies and can be executed**. Follow any explicit instruction to
continue to another rule, and play one White move. After each Black move,
select the phase that now applies and start again from the beginning of
that set, rather than continuing where you left off. Do not check Q1 again
during play.

#### Quick — the one check at the start

- **Q1 The corner mating task.** Check whether the starting position has one
  of the following shapes. These are stated for the a1 corner; the
  corresponding shapes at the other corners also qualify. The rook may be
  anywhere, provided the position is legal.

  - Black king on a1: our king on a3, b3, c3, c2 or c1.
  - Black king on b1: our king on b3 or c3.
  - Black king on a2: our king on c2 or c3.

  If so, play the shortest forced mate. It takes at most three White moves.

#### C — connect king and rook

**Use these rules when our king and rook are not connected.**

- **C1 Connect directly.** If the rook can move to a protected square making
  a cage, it must do so, making the **smallest available cage**. Among squares
  making equally small cages, the choice is free. If no protected destination
  makes a cage, move to a protected square instead.
- **C2 Prepare the connection.** If no protected square is one rook move
  away, choose a protected target that the rook can reach in two moves:
  first along a file and then along a rank, or first along a rank and then
  along a file. The first destination must not be attacked by the black
  king. Play the first move only. **After Black replies, play C1.**

#### B — build the cage

**Use these rules when our king and rook are connected but there is no cage.**

- **B1 Build with the rook.** If the rook can move to a protected square
  making a cage, do so.
- **B2 Build with the king.** If B1 cannot be played and a king move can make
  a cage, make the smallest available cage. Our king must remain next to
  the rook.
- **B3 Step the rook off the shared line.** If neither piece can make a cage,
  move the rook one square perpendicular to the rank or file it shares with
  our king. If both directions are available, either may be played.

#### R — reduce the cage to one line

**Use these rules when our king and rook are connected and there is a cage,
but it is not yet a one-line cage.**

- **R1 Shrink.** If the rook can move to a protected square making the cage
  strictly smaller, do so. Any such move.
- **R2 Enable the next shrink.** Determine the two target squares:

  - on the rook's file, one rank towards the black king's rank;
  - on the rook's rank, one file towards the black king's file.

  Choose the target nearer our king by **king distance**. If they are equally
  near, either may be chosen. Determine the target again each time R2 is used.

  If the target is diagonally adjacent to our king but the black king
  attacks it, **instead step along a rank or file to the square orthogonally
  adjacent to the target, keeping the rook protected**.

  Otherwise, move our king to the legal square nearest that target by king
  distance, **keeping the rook protected**. If several such steps are
  equally near, either may be played.

#### P — build the last cage

**Use these rules when our king and rook are connected and there is a
one-line cage. The goal is the finishing position described in F. Once it
is reached, continue with F.**

**Playing a rank cage:** the black king is confined to rank 1 or rank 8,
with the rook on the neighbouring rank. Follow PR1–PR2 until F's finishing
position is reached.

- **PR1 Shrink along the rank.** If the rook can move along its rank towards
  the black king to a protected square, making the cage smaller, do so as
  far as possible, but leave at least two files on the black king's side
  of the rook's file.
- **PR2 Position the king.** Otherwise, determine the target square: the
  square a knight's move from the target corner, **outside the cage**.
  Move our king towards that square, **keeping our king outside the cage
  and the rook protected**.

**Playing a file cage:** the black king is confined to the a-file or h-file,
with the rook on the neighbouring file. Follow PF1–PF2 until F's finishing
position is reached.

- **PF1 Shrink along the file.** If the rook can move along its file towards
  the black king to a protected square, making the cage smaller, do so as
  far as possible, but leave at least two ranks on the black king's side
  of the rook's rank.
- **PF2 Position the king.** Otherwise, determine the target square: the
  square a knight's move from the target corner, **outside the cage**.
  Move our king towards that square, **keeping our king outside the cage
  and the rook protected**.

#### F — finish from the last cage

**Use these rules when our king and rook are connected and the following
finishing position is there.** Stated for the a1 corner: the rook is on c2,
the black king on a1 or b1, and our king outside those two squares. The
corresponding positions at the other corners, along either edge, also
qualify. Continue using F after F3, with our king on b3, the rook on c3 and
the black king on a1.

- **F1 Position the king.** If our king is not on b3, move it towards b3,
  keeping the rook defended and never stepping onto rank 1.
- **F2 Mate.** Our king on b3 and the black king on a1: play Rc1#.
  This also applies with the rook on c3 after F3.
- **F3 Wait for the corner.** Our king on b3, rook on c2 and the black king
  on b1: play Rc3. After Black's reply, follow F2.

## Understanding the method

### The phases

Connection brings the rook beside our king. Cage creation then makes the
rook's two lines confine the black king. Repeated shrinking and king moves
enabling the next shrink aim to confine the black king to one line. The
pushing phase reduces that space to the two squares of the last cage,
and the finishing phase mates.

A starting position may already have our pieces connected, a cage, or a
one-line cage. The phases are still considered in order: each completed
goal lets the player continue to the next phase.

Q1 is a separate mating task at the start. Its entry shape has a forced mate
in at most three White moves, regardless of the rook's starting square.
The playing instruction currently asks the player to find that mate; it
does not yet give a single prescribed sequence for every qualifying position.

### Method information and measurements

**Connection takes at most two White moves:** C1 alone, or C2 followed by C1.
After C2, the rook controls the line to the chosen protected target. The
black king cannot move onto that line and block the second move, and our
king protects the target itself. Thus C1 remains executable after every
legal Black reply. C1 may choose a different protected destination.

**In R1, a protected rook move can be one or two squares long, never longer.**
The rook's starting and destination squares are both next to our king.
They can be on opposite sides of our king's file or rank, two squares apart.
When our king stands off the rook's line, it does not block that two-square
move. Connection therefore does not limit a shrink to one square.

**R2 enables the rook to make progress.** When the rook cannot shrink, our
king aims for one of the two orthogonal neighbours of the rook facing the
cage. If the black king prevents our king from entering that square, our
king approaches along the neighbouring rank or file while protecting the
rook. After each Black reply, R1 takes priority whenever a shrink is possible.

After the blocked-diagonal detour and Black's reply, either the rook can
shrink the cage or our king can step onto the target. Once our king reaches
the target, every legal Black reply permits a protected rook move
**re-establishing a smaller cage**. These are consequences of the rules,
not additional playing instructions.

Reaching the target can temporarily interrupt one of the rook's boundaries.
The next protected rook move then **re-establishes a smaller cage**. This is
an observation about R2's manoeuvre, not an additional playing instruction.

The supplied examples have been checked: all eight paths are legal and their
21 king moves follow the stated R2. In those examples, every legal Black
reply after our king reaches the cage-facing orthogonal neighbour permits
a protected rook move re-establishing a smaller cage. This checks the
examples; the rule's guarantee over all positions remains to be verified.

The two local R2 guarantees have also been checked exhaustively, with R1
taking priority. Among 3,040 R2 positions with no protected shrink, there
are 240 blocked-diagonal detours. All 720 Black replies after those detours
permit either a shrink or entry onto the target. For 1,200 target entries,
all 4,272 Black replies permit a protected rook move re-establishing a
smaller cage. These are local checks, not a verification of the entire method.

The current implementation, which still needs alignment with the phase order,
the revised R2 and the corner targets in PR2 and PF2, reports:

    174,183 of 175,168 positions mate — 99.4377%
    Mean: 21.442 White moves. Maximum: 33 White moves.

The 985 failures all admit a line ending in stalemate. The current measurement
reports no rook losses, loops or positions without a move.

Q1 covers 1,824 starting positions: 952 mate in one White move, 684 in two,
and 188 in three. The restriction on our king's squares when the black king
is beside the corner is necessary for this three-move bound.

There is no need for a rule opening a cage of size one in P. All 20 such
starting positions with our king and rook connected are covered by Q1.
The ordinary instructions cannot lead into a connected cage of size one
after Black's reply. The other 220 board-legal starting placements with
a cage of size one have unconnected pieces, so C applies first.

The current cage-creation measurement reports at most four White moves.

The connection check, excluding Q1's starting positions, examined 72,704
positions with no direct connection, 345,248 allowed preparation moves and
1,806,848 Black replies. Every preparation move left its protected targets
reachable after every reply; none ended the game before C1.

### What still needs to be settled

1. **Stalemate.** The 985 failing positions still need instructions that
   prevent the stalemating lines.
2. **R2 implementation and verification.** The code still approaches the
   black king rather than the orthogonal target specified in R2. Implement
   the target manoeuvre and verify every choice left open by its wording,
   including equally near targets and steps and blocked targets.
3. **Remaining choices and correspondence with the code.** The direction
   “towards the target” in PR2, PF2 and F1 does not yet state the code's distance
   ordering and remaining tie-breaks. PR2 and PF2 now aim for the fixed corner
   target; the code still uses a moving target beside the rook. The code's
   cage tests must also agree
   on when our king interrupts a rook boundary. These points must be settled
   before claiming that every move permitted by these instructions has been
   verified. The old confinement and waiting branches currently decide
   no positions and are not separate playing phases here.
4. **Phase order in the code.** These instructions follow C, B, R, P, F.
   The current implementation tests F and P before connection. The code
   must be aligned with this phase order and the resulting method checked.

The measurements above describe the current implementation. They do not
yet establish that every choice left open by this draft gives the same result.
