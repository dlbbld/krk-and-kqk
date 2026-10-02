# The quarter-board method, written out

The playing instructions come first, followed by explanations and examples.
The code follows these instructions; verification of the aligned method is
pending. The remaining verification work is listed after the instructions.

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

**Last cage.** The cage confining the black king to two neighbouring squares
along an edge, one of them the target corner.

**King target.** For a rank cage, the square two ranks inward from the target
corner and one file away from it along the edge. For a file cage, the square
two files inward from the target corner and one rank away from it along the
edge. It is a knight's move from the corner, outside the cage.

**Connected** means that our king and rook stand next to each other, including
diagonally. A **protected square** is a square next to our king.

**King distance (Chebyshev distance)** is the larger of the file difference
and the rank difference.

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
4. **Build the finishing position.** Follow **PR1–PR2** for a rank cage or
   **PF1–PF2** for a file cage until the last cage exists **and our king is
   on its target**.
5. **Finish.** Follow **FR1–FR2** for a rank cage or **FF1–FF2** for a file cage.

For C, B, R, PR, PF, FR and FF, **start at the first rule and take the first rule
that applies and can be executed**. Follow any explicit instruction to
continue to another rule, and play one White move. After each Black move,
select the phase that now applies and start again from the beginning of
that set, rather than continuing where you left off. After a finishing waiting
move, complete its prescribed mate instead of selecting another phase.
Do not check Q1 again during play.

#### Quick — the one check at the start

- **Q1 The corner mating task.** Check whether the starting position has one
  of these shapes, at any corner. The rook may be anywhere, provided the
  position is legal.

  - Black king in the corner: our king is two king moves from it.
  - Black king on an edge rank, one file from the corner: our king is two
    ranks inward from it, on its file or one file farther from the corner.
  - Black king on an edge file, one rank from the corner: our king is two
    files inward from it, on its rank or one rank farther from the corner.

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
one-line cage. Continue until the last cage exists and our king is on its
target. Only then continue with F.**

**Playing a rank cage:** the black king is confined to rank 1 or rank 8,
with the rook on the neighbouring rank. Follow PR1–PR2 until F's finishing
position is reached.

- **PR1 Shrink along the rank.** If the rook can move along its rank towards
  the black king to a protected square, making the cage smaller, do so as
  far as possible, but leave at least two files on the black king's side
  of the rook's file.
- **PR2 Position the king.** Otherwise, determine the target square: the
  **king target for the rank cage**.
  Move our king to the legal square nearest that target by **king distance**,
  **keeping our king outside the cage and the rook protected**. If several
  steps are equally near, any may be played.

**Playing a file cage:** the black king is confined to the a-file or h-file,
with the rook on the neighbouring file. Follow PF1–PF2 until F's finishing
position is reached.

- **PF1 Shrink along the file.** If the rook can move along its file towards
  the black king to a protected square, making the cage smaller, do so as
  far as possible, but leave at least two ranks on the black king's side
  of the rook's rank.
- **PF2 Position the king.** Otherwise, determine the target square: the
  **king target for the file cage**.
  Move our king to the legal square nearest that target by **king distance**,
  **keeping our king outside the cage and the rook protected**. If several
  steps are equally near, any may be played.

#### F — finish from the last cage

**Enter F only when the last cage exists and our king is on the target
defined in P. Our king stays there throughout the finish.**

##### Rank-cage finish — FR1–FR2

- **FR1 Mate.** The black king is in the target corner: move the rook along
  its file onto the black king's edge rank. That is mate.
- **FR2 Wait for the corner.** The black king is on the other square of the
  last cage: move the rook one square along its file away from the edge.
  Black must enter the corner. Then play FR1.

##### File-cage finish — FF1–FF2

- **FF1 Mate.** The black king is in the target corner: move the rook along
  its rank onto the black king's edge file. That is mate.
- **FF2 Wait for the corner.** The black king is on the other square of the
  last cage: move the rook one square along its rank away from the edge.
  Black must enter the corner. Then play FF1.

## Understanding the method

### The phases

Connection brings the rook beside our king. Cage creation then makes the
rook's two lines confine the black king. Repeated shrinking and king moves
enabling the next shrink aim to confine the black king to one line. The
pushing phase establishes both the two-square last cage and our king on
its target. The finishing phase then needs only rook moves.

A starting position may already have our pieces connected, a cage, or a
one-line cage. The phases are still considered in order: each completed
goal lets the player continue to the next phase.

Q1 is a separate mating task at the start. Its entry shape has a forced mate
in at most three White moves, regardless of the rook's starting square.
The playing instruction currently asks the player to find that mate; it
does not yet give a single prescribed sequence for every qualifying position.

The Q1 code recognises the starting shape separately from the mate search.
The quarter-board measurement now assigns those starts to Q1, keeps every
equally shortest mating choice and every Black reply, and counts the longest
resulting line. Q1 completes its task before the ordinary rules are consulted.
The revised code compiles; its new exhaustive checks have been prepared but
not run. Positions matching Q1 later in ordinary play remain ordinary states.

### Why the finish needs no king-approach rule

The last cage alone does not complete P. A final rook shrink can create
it before our king reaches the target; PR2 or PF2 still supplies the king
approach. Requiring both parts of the finishing position before entering F
makes a second approach rule there redundant.

From the target, our king controls the two squares immediately inward from
the last cage. If Black is in the corner, the rook gives mate along the
edge. Otherwise the waiting move removes the rook's attack on the corner
while our king still closes the inward exits. Black's only move is into
the corner, and the rook mates next move. Complete this sequence even
though the waiting move changes the cage's shape.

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

**PR2 and PF2 use the nearest legal step by king distance.** Retain every
equally near step that leaves our king outside the complete cage and protects
the rook. A blocked approach can require a step that increases the distance;
the rule chooses among legal steps and does not require each move to reduce it.

The two local R2 guarantees have also been checked exhaustively, with R1
taking priority. Among 3,040 R2 positions with no protected shrink, there
are 240 blocked-diagonal detours. All 720 Black replies after those detours
permit either a shrink or entry onto the target. For 1,200 target entries,
all 4,272 Black replies permit a protected rook move re-establishing a
smaller cage. These are local checks, not a verification of the entire method.

The last recorded implementation measurement, before this alignment work,
was:

    174,183 of 175,168 positions mate — 99.4377%
    Mean: 21.442 White moves. Maximum: 33 White moves.

The 985 failures in that measurement all admitted a line ending in stalemate.
That earlier measurement reported no rook losses, loops or positions without
a move. It does not describe the newly aligned code.

Q1 covers 1,824 starting positions: 952 mate in one White move, 684 in two,
and 188 in three. The restriction on our king's squares when the black king
is beside the corner is necessary for this three-move bound.

There is no need for a rule opening a cage of size one in P. All 20 such
starting positions with our king and rook connected are covered by Q1.
The ordinary instructions cannot lead into a connected cage of size one
after Black's reply. The other 220 board-legal starting placements with
a cage of size one have unconnected pieces, so C applies first.

The earlier cage-creation measurement reported at most four White moves.

The connection check, excluding Q1's starting positions, examined 72,704
positions with no direct connection, 345,248 allowed preparation moves and
1,806,848 Black replies. Every preparation move left its protected targets
reachable after every reply; none ended the game before C1.

### Alignment and verification status

The code now follows C, B, R, P, F, uses one complete-rectangle cage definition,
and returns every move allowed by the deciding instruction. B1 and R1 retain
all permitted cages and shrinks. R2 uses the stated orthogonal targets,
including tied targets, tied steps and the blocked-diagonal detour. PR2 and
PF2 use the fixed corner target and the nearest-legal-step rule chosen by
Daniel on 3 October 2026. F begins only after both P goals are complete and
contains the prescribed mating move or waiting move.

The quarter-board measurement takes the maximum over every allowed White
move and every legal Black reply. Q1 is checked once at startup and excludes
its shapes from ordinary starting positions; those boards remain available
as ordinary internal positions during subsequent play.

Compilation has passed. Regression checks have been prepared for Q1 and for
C, B, R, P and F, including rotations and reflections. **No harnesses or tests
have been run for this alignment.** The earlier figures above do not verify
the revised code. Once execution is authorised, check all choices for mate,
stalemate, capture, loops and missing moves, then measure the longest lines.
Any remaining failures will need a concrete instruction decision before
changing the method further.

## Examples

### Q1 at the a1 corner

The general starting shapes give these concrete squares:

| Black king | Our king |
| --- | --- |
| a1 | a3, b3, c3, c2 or c1 |
| b1 | b3 or c3 |
| a2 | c2 or c3 |

The rook can be anywhere that makes the starting position legal. Rotate or
reflect these shapes for the other corners.

### Finishing a rank cage at a1

These examples illustrate positions within ordinary play, after the initial
Q1 check. If used as starting positions, Q1 would own their mating task.

The last cage is a1 and b1, the rook is on c2, and PR2's king target is b3.
With our king already on b3:

- Black king on a1: **Rc1#** (FR1).
- Black king on b1: **Rc3 Ka1 Rc1#** (FR2, then FR1).

If the rook has reached c2 but our king has not reached b3, P is still in
progress. PR2 supplies the remaining king approach before F begins.

### Finishing a file cage at a1

The last cage is a1 and a2, the rook is on b3, and PF2's king target is c2.
With our king already on c2:

- Black king on a1: **Ra3#** (FF1).
- Black king on a2: **Rc3 Ka1 Ra3#** (FF2, then FF1).

If our king has not reached c2, continue PF2 before entering F.

### R2 example checks already recorded

The eight paths in `review/r2_instruction_check.py` were checked previously:
all were legal, and their 21 king moves followed R2. Every legal Black reply
after a target entry permitted a protected rook move re-establishing a smaller
cage. The exhaustive local checks are recorded in Understanding the method.
No harnesses have been rerun for this document revision.
