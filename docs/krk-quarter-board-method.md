# The quarter-board method

## How to play

### The words

**King distance (Chebyshev distance)** is the larger of the file difference
and the rank difference.

**Connected** means that our king and rook stand next to each other, including
diagonally. A **guarded square** is a square next to our king.

#### Cages

**Cage.** The rook's rank and file, together with two board edges, bound a
rectangle containing the black king. The cage includes its bordering rook
rank and file and the square the rook stands on. There is no cage if our
king stands in this rectangle, or if the black king stands on the rook's
rank or file.

**Cage size.** The number of squares in the cage, including its bordering
rook rank and file and the rook's square. **Smaller** means fewer squares.

**One-line cage.** A cage confining the black king to a single rank or file.

**Rank cage.** A one-line cage along rank 1 or rank 8, with the rook on the
neighbouring rank.

**File cage.** A one-line cage along the a-file or h-file, with the rook on
the neighbouring file.

#### Once the cage is one line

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

### The method

#### How to perform the instructions

Start with phase zero and follow through until checkmate in phase five.
When proceeding to a phase, enter it if its entry condition holds;
otherwise skip it.

Use the rules of the current phase in order, and play a move allowed by the
first rule that supplies one. If a rule allows several moves, any may be chosen.

After Black's reply, follow the rule's continuation. If none is given,
restart the phase's rules unless its goal is reached; then proceed to the next
phase. Complete any two-move manoeuvre or finishing sequence as directed.

**Note:** The instructions are designed so that one pass through the
phase's rules always provides a move.

#### Phase zero

- **Q1 Corner opposition.** If Black's king is in a corner and our king is in
  opposition along either bordering edge, with one square between the kings,
  find and play the mate in at most three moves.
- **Q2 Corner diagonal and knight distance.** If Black's king is in a corner
  and our king is either two squares inward on the diagonal, with one diagonal
  square between the kings, or at one of the two inward knight-distance posts,
  find and play the mate in at most three moves.
- **Q3 Beside the corner.** If Black's king is one square from a corner along
  an edge and our king is either in opposition two squares inward from that
  edge or at knight distance (two squares inward and one square farther along
  the edge away from the corner), find and play the mate in at most three moves.
  Otherwise proceed to phase one.

#### Phase one: connect king and rook

**Use these rules when our king and rook are not connected.**

- **C1 Check.** If the kings are in Q1 corner opposition, find and play the
  mate in at most three moves.
- **C2 Build the cage.** If the rook can move to a guarded square making
  a cage, do so, making the **smallest available cage** - Then after any
  Black move, proceed to phase three.
- **C3 Connect.** Move the rook to a guarded square - Then after any Black
  move, proceed to phase two.
- **C4 Prepare the connection.** If no guarded square is one rook move
  away, choose a guarded target that the rook can reach in two moves:
  first along a file and then along a rank, or first along a rank and then
  along a file. The first destination must not be attacked by the black
  king. Play the first move only - Then after any Black move, continue with C1.

#### Phase two: build the cage

**Use these rules when our king and rook are connected but there is no cage.**

- **B1 Check.** If the kings are in Q1 corner opposition, play Q1.
- **B2 Build with the rook.** If the rook can move to a guarded square
  making a cage, do so.
- **B3 Build with the king.** If B2 cannot be played and a king move can make
  a cage, do so. Our king must remain next to the rook. If several such king
  moves are available, any may be played.
- **B4 Step the rook off the shared line.** If neither piece can make a cage,
  move the rook one square perpendicular to the rank or file it shares with
  our king. If both directions are available, either may be played.

#### Phase three: reduce the cage to one line

**Use these rules when our king and rook are connected and there is a cage,
but it is not yet a one-line cage.**

- **R1 Shrink.** If the rook can move to a guarded square making the cage
  strictly smaller, do so. Any such move.
- **R2 Enable the next shrink.**

  1. **Determine the two possible shrink target squares** each time R2 is used:

     - on the rook's file, one rank towards the black king's rank;
     - on the rook's rank, one file towards the black king's file.

  2. **Choose the shrink target nearer our king** by king distance. If they are
     equally near, either may be chosen.
  3. **Move our king:**

     - **At king distance greater than one:** move to the square that guards
       the rook and reduces the king distance to the shrink target by one.
     - **At king distance one, if our king can step onto the shrink target:**
       do so. After Black's reply, move the rook to the guarded square that
       forms a cage strictly smaller than before the king move.
     - **Otherwise:** move to the other square that guards the rook and is
       also at king distance one from the shrink target.

#### Phase four: build the final cage

**With king and rook connected, follow these rules for a one-line cage
until both pieces are on their final targets.**

**For a rank cage, follow FR1–FR2.**

- **FR1 Shrink along the rank.** If the rook is not on the **final rook
  target** and can move along its rank towards the black king to a guarded
  square making the cage smaller, do so as far as possible **without passing
  the final rook target**.
- **FR2 Position the king.** Among the squares our king can move to that
  **guard the rook** and are **outside the cage**, move to the square nearest
  the **final king target** by **king distance**.

**For a file cage, follow FF1–FF2.**

- **FF1 Shrink along the file.** If the rook is not on the **final rook
  target** and can move along its file towards the black king to a guarded
  square making the cage smaller, do so as far as possible **without passing
  the final rook target**.
- **FF2 Position the king.** Among the squares our king can move to that
  **guard the rook** and are **outside the cage**, move to the square nearest
  the **final king target** by **king distance**.

#### Phase five: mate

**With the final cage ready, play mate in at most two White moves. Our king
stays on the final king target throughout.**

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

## Explanations

### Remember the five goals

Bring the rook beside our king, build a cage, reduce it to one line, prepare
the finishing position, then finish with the rook. Think of our king as the
rook's bodyguard and the rook's rank and file as the cage walls.

At each turn, look at what is already achieved. A starting position may let
you begin with a later phase.

### Phase zero

Check if any of the positions Q1, Q2 or Q3 is on the board. In each,
White can mate in at most three moves. The rules give the three pictures
to recognise before entering the ordinary phases.

Remember three pictures: corner opposition, a corner with our king on a
diagonal or knight post, and Black beside a corner. These short mating tasks
avoid stalemate while keeping the ordinary instructions lean; their purpose
is not to shorten mates overall.

During connection and cage building, remember the Q1 corner-opposition check
before making an ordinary move. Once a mating task applies, concentrate on completing
that mate even when the king positions change.

### Phase one: connect king and rook

C2 connects the pieces and creates the smallest available cage, so play
can proceed directly to phase three. C3 connects them without a cage;
proceed to phase two to build it.

After a C4 preparation, Black may enter the corner and create Q1 opposition.
The C1 check is still needed before attempting the connection. After C3,
the pieces are connected and phase two's B1 supplies its own corner check.

### Helping the rook shrink

In R1, look beyond a one-square rook step. A two-square move can also reach a
guarded destination and make the cage smaller.

When the rook cannot shrink, R2 brings our king towards the shrink target.
If Black guards that target, use the other adjacent square. Reaching the
target begins a two-move manoeuvre: our king steps onto a cage wall, then
the rook moves after Black's reply to restore a smaller cage. Complete both
moves within phase three.

In FR2 and FF2, keeping our king outside the cage and guarding the rook
take priority over a direct approach. The nearest legal step can temporarily
increase the distance to the final king target.

### Prepare both parts of the finish

Remember both final targets. If the rook reaches its final target first,
continue positioning our king.

Think of the waiting rook move as opening the corner for Black while our king
covers the inward exits. Keep our king on the final king target and complete
the rook's waiting-and-mating sequence.

## Details and examples

### Q1 during cage building

White king c1, rook d1, Black king a2 does not match any phase-zero position.
B4 permits the rook to step to d2. After Black enters a1, B1 applies:
our king is c1 and Black's king is a1. Play Q1.

[FEN "8/8/8/8/8/8/k7/2KR4 w - - 0 1"].

### Q1 after preparing the connection

White king c1, rook e3, Black king a2 permits **1. Re2+ Ka1**. The pieces are
still unconnected after this C4 move, but our king is now in corner opposition.
C1 applies: play Q1. Skipping C1 would permit **2. Rb2**, which stalemates
Black; this is why C4 continues with C1.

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

### R2 when Black guards the shrink target

White king e5, rook d4, Black king e3. R2's shrink target is e4, between the
kings. Black guards it, so our king cannot move there. Play **1.Kd5**, keeping
the rook guarded and remaining at king distance one from e4.

- **1...Ke2 2.Ke4 Kf2 3.Rd3:** R2 reaches the shrink target, then completes
  the manoeuvre by restoring a smaller cage.
- **1...Kf3 2.Re4:** R1 can shrink the cage with the rook instead.

[FEN "8/8/8/4K3/3R4/4k3/8/8 w - - 0 1"].

### Finishing a rank cage at a1

These examples illustrate positions within ordinary play, after the initial
phase-zero check. If used as starting positions, Q2 or Q3 would own their mating task.

With our rook on c2 and king on b3, Black is confined to a1 and b1.
This is the final cage:

- Black king on a1: **Rc1#** (MR1).
- Black king on b1: **Rc3 Ka1 Rc1#** (MR2, then MR1).

If the rook has reached c2 but our king has not reached b3, the final cage
is not yet ready. Continue FR2.

### Finishing a file cage at a1

With our rook on b3 and king on c2, Black is confined to a1 and a2.
This is the final cage:

- Black king on a1: **Ra3#** (MF1).
- Black king on a2: **Rc3 Ka1 Ra3#** (MF2, then MF1).

If our king has not reached c2, the final cage is not yet ready. Continue FF2.
