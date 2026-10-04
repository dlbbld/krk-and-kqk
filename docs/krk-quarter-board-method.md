# The quarter-board method, written out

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

Check **Q1, Q2 and Q3** before the first move. If any applies, complete its
mating task. Otherwise use the five phases below.

Follow the phases in this order. If a phase's goal is already reached,
continue to the next phase:

1. **Connect king and rook.** If they are not connected, check **Q1** first,
   then use **C1–C2** if it does not apply.
2. **Build the cage.** If there is no cage, check **Q1** first, then use
   **B1–B3** if it does not apply.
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
During play, repeat **only Q1**, first whenever C or B applies. If it applies,
complete the whole mating task before consulting any ordinary instruction
again, even after the king positions change.

#### Quick — Q1, Q2 and Q3 at the start

The rook may be anywhere that makes the position legal. Apply the shapes
analogously at every corner and along both bordering edges.

- **Q1 Corner opposition.** Black's king is in a corner. Our king is in
  opposition along either bordering edge, with one square between the kings.
- **Q2 Corner diagonal and knight distance.** Black's king is in a corner.
  Our king is two squares inward on the diagonal, with one diagonal square
  between the kings, or at one of the two inward knight-distance posts.
- **Q3 Beside the corner.** Black's king is one square from a corner along
  an edge. Our king is in opposition two squares inward from that edge,
  or at knight distance: two squares inward and one square farther along
  the edge away from the corner.

**For each check, play the shortest available forced mate, in at most three
White moves.** Retain every equally shortest White choice and every legal
Black reply. Complete the mating task once a check applies.

#### C — connect king and rook

**Use these rules when our king and rook are not connected.**

- **Q1 check.** First check for corner opposition as defined in Quick. If it
  applies, complete that mating task. Otherwise continue with C1–C2.
- **C1 Connect directly.** If the rook can move to a protected square making
  a cage, it must do so, making the **smallest available cage**. Among squares
  making equally small cages, the choice is free. If no protected destination
  makes a cage, move to a protected square instead.
- **C2 Prepare the connection.** If no protected square is one rook move
  away, choose a protected target that the rook can reach in two moves:
  first along a file and then along a rank, or first along a rank and then
  along a file. The first destination must not be attacked by the black
  king. Play the first move only. **After Black replies, check Q1 first,
  then play C1 if Q1 does not apply.**

#### B — build the cage

**Use these rules when our king and rook are connected but there is no cage.**

- **Q1 check.** First check for corner opposition as defined in Quick. If it
  applies, complete that mating task. Otherwise continue with B1–B3.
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
for an R1 shrink again after Black replies.

In PR2 and PF2, keeping our king outside the cage and protecting the rook
take priority over a direct approach. The nearest legal step can temporarily
increase the distance to the target.

### Prepare both parts of the finish

Remember two requirements: the last cage and our king on its target. If the
rook has made the last cage first, continue positioning the king before F.

Think of the waiting rook move as opening the corner for Black while our king
covers the inward exits. Keep our king on its target and complete the rook's
waiting-and-mating sequence.

## Details and examples

### Q1 during cage building

White king c1, rook d1, Black king a2 does not match any Quick starting check.
B3 permits the rook to step to d2. After Black enters a1, the position has
Q1 geometry and now also satisfies B's Q1 check: our king is c1
and Black's king is a1. Complete the shortest mating task instead of B1.

[FEN "8/8/8/8/8/8/k7/2KR4 w - - 0 1"].

### Q1 during connection

White king c1, rook e3, Black king a2 permits **1. Re2+ Ka1**. The pieces are
still unconnected, but our king is now in corner opposition. C checks Q1
before C1, and completes the mating task.

### Q1, Q2 and Q3 at a1

| Check | Black king | Our king |
| --- | --- | --- |
| Q1 | a1 | a3 or c1 |
| Q2 | a1 | c3, b3 or c2 |
| Q3 | b1 | b3 or c3 |
| Q3 | a2 | c2 or c3 |

The rook can be anywhere that makes the position legal. Rotate or reflect
these shapes for the other corners.

### Finishing a rank cage at a1

These examples illustrate positions within ordinary play, after the initial
Quick check. If used as starting positions, Q2 or Q3 would own their mating task.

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
