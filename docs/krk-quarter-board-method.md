# The quarter-board method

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

**Final cage.** The cage confining the black king to two neighbouring squares
along an edge, one of them the target corner.

**King target.** For a rank cage, the square two ranks inward from the target
corner and one file away from it along the edge. For a file cage, the square
two files inward from the target corner and one rank away from it along the
edge. It is a knight's move from the corner, outside the cage.

**Connected** means that our king and rook stand next to each other, including
diagonally. A **protected square** is a square next to our king.

**King distance (Chebyshev distance)** is the larger of the file difference
and the rank difference.

### The method

#### How to perform the instructions

Choose the phase that applies to the current position, skipping goals
already achieved. Within that phase, **start at the first rule and work down
to the first rule that supplies a legal move**. If it allows several moves,
choose any of them. Play one move and wait for Black's reply.

Then assess the position again, choose the phase that now applies, and
restart at its first rule. Each applicable phase supplies a move and may
require several turns. Keep using this procedure while play continues.

When a rule gives a complete mating task or finishing sequence, complete
it as directed, even if the king positions change.

#### Quick — Q1, Q2 and Q3 at the start

Check if any of the positions **Q1, Q2 or Q3** is on the board. For all these
positions, White has a simple mate in at most three moves. If such a position
is on the board, find and play the mate in at most three moves.

- **Q1 Corner opposition.** Black's king is in a corner. Our king is in
  opposition along either bordering edge, with one square between the kings.
- **Q2 Corner diagonal and knight distance.** Black's king is in a corner.
  Our king is two squares inward on the diagonal, with one diagonal square
  between the kings, or at one of the two inward knight-distance posts.
- **Q3 Beside the corner.** Black's king is one square from a corner along
  an edge. Our king is in opposition two squares inward from that edge,
  or at knight distance: two squares inward and one square farther along
  the edge away from the corner.

#### Phase one: connect king and rook

**Use these rules when our king and rook are not connected.**

- **C1 Check.** If the kings are in Q1 corner opposition, play Q1.
- **C2 Connect directly.** If the rook can move to a protected square making
  a cage, it must do so, making the **smallest available cage**. Among squares
  making equally small cages, the choice is free. If no protected destination
  makes a cage, move to a protected square instead.
- **C3 Prepare the connection.** If no protected square is one rook move
  away, choose a protected target that the rook can reach in two moves:
  first along a file and then along a rank, or first along a rank and then
  along a file. The first destination must not be attacked by the black
  king. Play the first move only.

#### Phase two: build the cage

**Use these rules when our king and rook are connected but there is no cage.**

- **B1 Check.** If the kings are in Q1 corner opposition, play Q1.
- **B2 Build with the rook.** If the rook can move to a protected square
  making a cage, do so.
- **B3 Build with the king.** If B2 cannot be played and a king move can make
  a cage, make the smallest available cage. Our king must remain next to
  the rook.
- **B4 Step the rook off the shared line.** If neither piece can make a cage,
  move the rook one square perpendicular to the rank or file it shares with
  our king. If both directions are available, either may be played.

#### Phase three: reduce the cage to one line

**Use these rules when our king and rook are connected and there is a cage,
but it is not yet a one-line cage.**

- **R1 Shrink.** If the rook can move to a protected square making the cage
  strictly smaller, do so. Any such move.
- **R2 Enable the next shrink.** Keep the rook protected in every king move.

  1. **Determine the two possible target squares** each time R2 is used:

     - on the rook's file, one rank towards the black king's rank;
     - on the rook's rank, one file towards the black king's file.

  2. **Choose the target nearer our king** by king distance. If they are
     equally near, either may be chosen.
  3. **If the target is diagonally adjacent to our king:**

     1. If the black king attacks it, step along a rank or file to a legal
        square orthogonally adjacent to the target.
     2. Otherwise, move our king onto the target.

  4. **Otherwise**, move our king to the legal square nearest the target by
     king distance. **The distance need not decrease.** If several steps are
     equally near, any may be played.

#### Phase four: build the final cage

**Use these rules when our king and rook are connected and there is a
one-line cage. Continue until the final cage exists and our king is on its
target. Only then continue with phase five.**

**Playing a rank cage:** the black king is confined to rank 1 or rank 8,
with the rook on the neighbouring rank. Follow FR1–FR2 until phase five's
finishing position is reached.

- **FR1 Shrink along the rank.** If the rook can move along its rank towards
  the black king to a protected square, making the cage smaller, do so as
  far as possible, but leave at least two files on the black king's side
  of the rook's file.
- **FR2 Position the king.** Otherwise, determine the target square: the
  **king target for the rank cage**.
  Move our king to the legal square nearest that target by **king distance**,
  **keeping our king outside the cage and the rook protected**.

**Playing a file cage:** the black king is confined to the a-file or h-file,
with the rook on the neighbouring file. Follow FF1–FF2 until phase five's
finishing position is reached.

- **FF1 Shrink along the file.** If the rook can move along its file towards
  the black king to a protected square, making the cage smaller, do so as
  far as possible, but leave at least two ranks on the black king's side
  of the rook's rank.
- **FF2 Position the king.** Otherwise, determine the target square: the
  **king target for the file cage**.
  Move our king to the legal square nearest that target by **king distance**,
  **keeping our king outside the cage and the rook protected**.

#### Phase five: mate

**Enter phase five only when the final cage exists and our king is on the
target defined in phase four. Our king stays there throughout the finish.**

##### Rank-cage finish — MR1–MR2

- **MR1 Mate.** The black king is in the target corner: move the rook along
  its file onto the black king's edge rank. That is mate.
- **MR2 Wait for the corner.** The black king is on the other square of the
  final cage: move the rook one square along its file away from the edge.
  Black must enter the corner. Then play MR1.

##### File-cage finish — MF1–MF2

- **MF1 Mate.** The black king is in the target corner: move the rook along
  its rank onto the black king's edge file. That is mate.
- **MF2 Wait for the corner.** The black king is on the other square of the
  final cage: move the rook one square along its rank away from the edge.
  Black must enter the corner. Then play MF1.

## Understanding the method

### Remember the five goals

Bring the rook beside our king, build a cage, reduce it to one line, prepare
the finishing position, then finish with the rook. Think of our king as the
rook's bodyguard and the rook's rank and file as the cage walls.

At each turn, look at what is already achieved. A starting position may let
you begin with a later phase.

### Recognise the Quick shapes

Remember three pictures: corner opposition, a corner with our king on a
diagonal or knight post, and Black beside a corner. These short mating tasks
avoid stalemate while keeping the ordinary instructions lean; their purpose
is not to shorten mates overall.

During connection and cage building, remember the Q1 corner-opposition check
before making an ordinary move. Once Quick applies, concentrate on completing
that mate even when the king positions change.

### Helping the rook shrink

In R1, look beyond a one-square rook step. A two-square move can also reach a
protected destination and make the cage smaller.

When the rook cannot shrink, R2 brings our king towards a square from which
it can help the rook. Keep the rook protected during the approach. Use the
orthogonal detour when Black attacks the diagonally adjacent target, and look
at the resulting position after Black replies. Stepping onto a cage wall
can temporarily remove the cage; B then restores it before shrinking
continues.

In FR2 and FF2, keeping our king outside the cage and protecting the rook
take priority over a direct approach. The nearest legal step can temporarily
increase the distance to the target.

### Prepare both parts of the finish

Remember two requirements: the final cage and our king on its target. If the
rook has made the final cage first, continue positioning the king before
phase five.

Think of the waiting rook move as opening the corner for Black while our king
covers the inward exits. Keep our king on its target and complete the rook's
waiting-and-mating sequence.

## Details and examples

### Q1 during cage building

White king c1, rook d1, Black king a2 does not match any Quick starting check.
B4 permits the rook to step to d2. After Black enters a1, B1 applies:
our king is c1 and Black's king is a1. Play Q1.

[FEN "8/8/8/8/8/8/k7/2KR4 w - - 0 1"].

### Q1 during connection

White king c1, rook e3, Black king a2 permits **1. Re2+ Ka1**. The pieces are
still unconnected, but our king is now in corner opposition. C1 applies:
play Q1.

### Q1, Q2 and Q3 at a1

The fastest mate depends on the rook's square. These examples cover every
king placement; every Black reply shown is forced. Rotate or reflect the
positions for the other corners.

| Check | Black king | Our king | Our rook | Fastest mate |
| --- | --- | --- | --- | --- |
| Q1 | a1 | a3 | h8 | 1.Rh1# |
| Q1 | a1 | c1 | h8 | 1.Ra8# |
| Q2 | a1 | c3 | h8 | 1.Kb3 Kb1 2.Rh1# |
| Q2 | a1 | c3 | b2 | 1.Rc2 Kb1 2.Kb3 Ka1 3.Rc1# |
| Q2 | a1 | b3 | h8 | 1.Rh1# |
| Q2 | a1 | c2 | h8 | 1.Ra8# |
| Q3 | b1 | b3 | h8 | 1.Rh1# |
| Q3 | b1 | c3 | h8 | 1.Ra8 Kc1 2.Ra1# |
| Q3 | a2 | c2 | h8 | 1.Ra8# |
| Q3 | a2 | c3 | h8 | 1.Rh1 Ka3 2.Ra1# |

### R2 when Black guards the target

White king e5, rook d4, Black king e3. R2's target is e4, between the kings.
Black guards it, so our king cannot move there. Play **1.Kd5**, keeping the
rook protected and remaining at king distance one from e4.

- **1...Ke2 2.Ke4 Kf2 3.Rd3:** R2 reaches the target, then B2 builds the cage.
- **1...Kf3 2.Re4:** R1 can shrink the cage with the rook instead.

[FEN "8/8/8/4K3/3R4/4k3/8/8 w - - 0 1"].

### Finishing a rank cage at a1

These examples illustrate positions within ordinary play, after the initial
Quick check. If used as starting positions, Q2 or Q3 would own their mating task.

The final cage is a1 and b1, the rook is on c2, and FR2's king target is b3.
With our king already on b3:

- Black king on a1: **Rc1#** (MR1).
- Black king on b1: **Rc3 Ka1 Rc1#** (MR2, then MR1).

If the rook has reached c2 but our king has not reached b3, phase four is
still in progress. FR2 supplies the remaining king approach before phase
five begins.

### Finishing a file cage at a1

The final cage is a1 and a2, the rook is on b3, and FF2's king target is c2.
With our king already on c2:

- Black king on a1: **Ra3#** (MF1).
- Black king on a2: **Rc3 Ka1 Ra3#** (MF2, then MF1).

If our king has not reached c2, continue FF2 before entering phase five.
