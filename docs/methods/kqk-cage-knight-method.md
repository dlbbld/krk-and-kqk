# The KQK cage method

Development instructions, adopted 2026-10-12. Publication review is pending.

## The words

### Distances

**King distance (Chebyshev distance).** The larger of the file difference
and the rank difference.

**Queen knight distance.** Our queen is two squares along a rank and one
along a file from the black king, or two along a file and one along a rank.
We also say the queen is at knight distance from Black.

### Cages

**Cage.** The queen's rank and file, together with two board edges, bound a
rectangle. The rectangle includes its bordering queen rank and file and
the square the queen stands on. We call it a cage when the black king is
inside it, our king is outside it, and the queen is either not attacked by
the black king or guarded by our king. There is no cage if Black stands on
the queen's rank or file.

**Cage size.** The number of squares inside the cage, including the square
the black king stands on. The queen's rank and file form the walls and are
not counted.

**Valid cage.** A cage with a cage size greater than two.

**Final cage.** A valid cage confining Black to exactly two neighbouring
edge squares: a corner and the square next to it. With our pieces in place,
Black can only move from one to the other.

### Edges and target band

**Empty edge line.** A board-edge rank or file occupied by neither king.
The line includes its two corner squares.

**Target band.** Three squares opposite the final cage, with one empty
rank or file between:

- If Black's two squares share a rank, the band lies two ranks inward,
  from the corner's file to the file two squares inward.
- If they share a file, the band lies two files inward,
  from the corner's rank to the rank two squares inward.

**Target band distance.** The king distance from our king to the nearest
square on the target band.

## Instructions

We play White's king and queen against Black's king. We assume White has
the move.

### How to perform the instructions

Start with phase zero and follow through until checkmate in phase five.
When proceeding to a phase, enter it if its entry condition holds;
otherwise skip it.

Use the rules of the current phase in order, and play a move allowed by the
first rule that supplies one. If a rule allows several moves, any may be chosen.

**Note:** The instructions are designed so that one pass through the
phase's rules always provides a move.

### Phase zero: quick check

- **Z1 Corner opposition.** If Black is in a corner and our king stands
  on a bordering edge with one square between the kings, play the mate in one.
  Otherwise proceed to phase one.

### Phase one: build a valid cage

**Enter if:** there is no valid cage.

**Result:** a valid cage.

- **C1 Build a valid cage.** If a queen move can build a valid cage,
  play it - Then after any Black move, proceed to phase two.
- **C2 Reach an empty edge line.** If the queen is neither in a corner
  nor on an empty edge line, move it to any empty edge line, to a square
  not attacked by the black king - Then after any Black move, proceed to
  phase two if there is a valid cage; otherwise continue with C1.
- **C3 Reach a corner.** Move the queen to any free corner
  not attacked by the black king - Then after any Black move, continue with C1.

### Phase two: bring the queen to knight distance

**Enter if:** there is no final cage and our queen is not at knight distance.

**Result:** queen knight distance or the final cage.

- **K1 Bring the queen to knight distance.** If the queen, without crossing
  Black's rank or file, can reach knight distance while keeping a valid cage,
  play it - Then after any Black move, proceed to phase three.
- **K2 Move a wall next to Black.** If neither queen wall is next to Black's
  king, move the queen, without crossing Black's rank or file, to a valid cage
  with a wall next to Black - Then if there is a final cage, after any Black
  move, proceed to phase four. Otherwise, after any Black move, continue with K1.
- **K3 Create the final cage.** Move the queen to create the final cage - Then
  after any Black move, proceed to phase four.

### Phase three: reach the final cage

**Enter if:** there is no final cage.

**Result:** the final cage.

- **F1 Corner finish.** If Black is in a corner, move the queen one square
  straight towards the nearest board edge - Then after any Black move,
  proceed to phase four.
- **F2 Invert.** If the queen stands on a board edge and Black is at knight
  distance, move the queen orthogonally inward to knight distance - Then
  after any Black move, continue with F1.
- **F3 Follow.** If you can move the queen, without crossing Black's rank or
  file, to another square at knight distance, while keeping a valid cage,
  play it - Then if there is a final cage, after any Black move,
  proceed to phase four. Otherwise, after any Black move, continue with F1.
- **F4 King march.** Move our king to any square outside the cage - Then
  after any Black move, continue with F1.

### Phase four: reach the target band

**Enter if:** the final cage is present and our king is not on the target band.

**Result:** our king on any square of the target band.

- **T1 Reach the target band.** If our king can step onto a square of the
  target band, move it to any such square - Then after any Black move,
  proceed to phase five.
- **T2 Reduce target band distance.** If our king can move to a square outside
  the cage that reduces the target band distance, play it - Then
  after any Black move, continue with T1.
- **T3 Keep target band distance.** Move our king to any square outside
  the cage that keeps the target band distance unchanged - Then after any
  Black move, continue with T1.

### Phase five: mate

**Enter if:** the final cage is present and our king is on the target band.

**Result:** checkmate.

- **M1 Mate in one.** Play a mate in one. If several mating moves are
  available, choose any of them.

## Explanations

### Phase zero: quick check

With Black on a1 and our king on c1, the queen can mate on b2 or the
a-file. With our king on a3, it can mate on b2 or the first rank.
Choose an available mating move. Use the same pattern at the other corners.

### Phase one: build a valid cage

**Information:** This phase takes at most three White moves.

The queen's rank and file make the walls. Any valid cage will do; if none
can be built immediately, the edge and corner moves prepare one.

Black's reply to C2 can itself complete a valid cage. With White Kb1/Qd7
against Kc3, C2 permits Qh3; after Kb4 the queen's rank and file form a valid
cage. C2's continuation then proceeds to phase two.

Our king stays outside the cage because standing on a wall can block the
queen's control and let Black through. Our king must also stay off the
wall ends on the board edges.

Cages of size one or two are invalid. A cage of size two leaves only the
corner square unattacked. With Black in the corner, it has no legal move.
On the neighbouring edge square, Black is in check and can only move into
the corner.

### Phase two: bring the queen to knight distance

**Information:** This phase takes at most three White moves. Only the queen moves.

Knight distance gives a picture for placing the queen without bringing it
next to Black. K1 takes priority whenever its move is available.

In K2, a wall is next to Black when the queen's file is next to Black's file
or its rank is next to Black's rank. Any permitted move establishing that
adjacency may be chosen; no cage-area comparison is needed. K2 cannot itself
reach knight distance, because K1 would already have supplied that move.
Black can move away from the new wall, so K2 may be needed a second time.
After K2, continue directly with K1, even if Black's reply puts the queen
at knight distance; the phase entry condition is not checked again.

Whenever K3 is reached, Black is in a corner and exactly one queen move
creates the final cage. Use that move and proceed directly to phase four.
K1 and K2 can also create a final cage, advancing directly to phase four.

### Phase three: reach the final cage

After following the method into a phase-three position with Black in a corner,
the queen is two squares from one of that corner's edges and three from the
other. F1 moves it one square along its rank or file towards the nearer edge,
establishing the final cage. This guarantee concerns positions reached by the
method, rather than arbitrary positions with Black in a corner.

A queen on either inward knight-distance square would leave only one
unattacked square in the cage. Such a cage is invalid.

Otherwise, restore knight distance whenever Black steps out of it. F2
applies when the queen is on an edge and Black is already at knight distance.
Its inward destination is unique. This inversion always shrinks the cage:
from an edge, the interior spans seven files or seven ranks. Moving
inward shortens that span while the other wall stays where it is.

F3 uses the same queen move as K1: reach another square at knight distance
without crossing Black's rank or file, keeping a valid cage. In phase two,
K1 completes the preparation; in phase three, F3 continues the final-cage task.
Following can enlarge the cage.
It can also establish the final cage. If two Follow moves are available,
one may establish the final cage while the other continues phase three;
either may be chosen.

Our king waits while a permitted queen move is available. Otherwise move it
to any square outside the cage, staying off its walls. In positions reached
by the method, every such king step lets the queen move again after any
Black reply. There is no need to compare distances to Black.

### Phase four: reach the target band

The final cage holds Black on two neighbouring edge squares. The queen
stays where it is while our king approaches the target band. A sideways
step may be needed before the king can get closer.
T2 reduces the target band distance. If that is not possible, T3
keeps that distance unchanged.

### Phase five: mate

On the target band, our king supports a mate in one against either of
Black's two remaining squares.
The mating move need not preserve or create a cage. Any mate in one may
be played.

## Details and examples

### Phase one: preparing to build a cage

White king e6, queen e2, Black king f8.

```text
1. Qe1 Ke8 2. Qa1 Kd8 3. Qa7
```

No queen move builds a cage initially. Qe1 reaches an empty edge line;
Qa1 reaches a corner. Qa7 then builds the cage. At each turn, try C1
before making the next preparation move.

#### Invalid cage sizes

For the a8 corner, these cages have size two and are invalid:

| Black king | Queen |
| --- | --- |
| a8 | b6 |
| a8 | c7 |
| a7 | b6 |
| b8 | c7 |

With Black on a8 and the queen on b7, guarded by our king outside the cage,
the cage has size one and is also invalid. Use the same pictures at the
other corners, rotated or reflected.

### Phase two: knight distance, adjacency and the final cage

With our king a1, queen b1 and Black d4, K1 permits **Qb3 or Qc2**
to reach queen knight distance. Qb5 crosses Black's rank and is not permitted.

With our king a1, queen b1 and Black g4, queen knight distance cannot be
reached immediately while keeping the cage valid. K2 permits **Qf1, Qb3 or
Qd3**. Qf1 puts the f-file next to Black's g-file; the other choices put the
third rank next to Black's fourth rank. There is no need to compare their areas.

With our king a1, queen c1 and Black f6, K2 permits **Qe1, Qe3 or Qc5**.
Each creates a valid cage with one queen wall next to Black.

Black may remove that adjacency. With our king a1, queen b1 and Black g8:

```text
1. Qf5 Kh8 2. Qd7 Kg8 3. Qe7
```

The first two White moves are K2, placing a file wall and then a rank wall
next to Black. After each Black reply, try K1 first. Qe7 is a K1 move that
reaches knight distance and creates the final cage g8/h8; advance to phase
four after Black replies. This illustrates the three-move preparation bound.

Knight distance alone is not enough. With White king d6, queen h2 and Black
king b8, **1. Qh7 Ka8** leaves White in phase two. **2. Qc7 is stalemate**:
it reaches knight distance, but a8 is the cage's only unattacked square.
K1 therefore has no permitted move. The queen's seventh-rank wall is already
next to Black, so K2 does not apply. K3 requires **2. Qd7**, establishing the
final cage a8/b8. One continuation is **2...Kb8 3. Kc6 Ka8 4. Qb7#**.
The final cage advances play directly to phase four after **2. Qd7**;
after Black's reply, T1 supplies **3. Kc6**. T1 then advances play to phase
five, where M1 supplies **4. Qb7#** after **3...Ka8**.

### Phase three: reaching the final cage

#### Moving from an edge

White king f1, queen a2, Black king c3. F2 requires **Qe2**.
It reaches queen knight distance inside the board by a move along the
queen's rank.
Qd5 also reaches knight distance while keeping the cage valid, but the inversion
takes priority.

An inward edge move is not always available after Black's reply. With our
king a1, queen b1 and Black e2, phase two permits **1. Qc1 Kf2**.
F3 then requires **2. Qd1**, restoring knight distance along the edge.

#### Finishing when Black enters a corner

White king e5, queen d3, Black king b2. After **1. Qc4 Ka1**, F1 requires
**2. Qb4**, building the final cage. Qb3 and Qc2 would restore knight
distance but stalemate Black, so neither keeps the cage valid.

The same invalid corner pictures, reflected around the board:

| Black's corner | Queen positions leaving only one unattacked square |
| --- | --- |
| a1 | b3, c2 |
| a8 | b6, c7 |
| h1 | f2, g3 |
| h8 | f7, g6 |

#### Follow can also establish the final cage

White king a1, queen c4, Black king a7; White to move, already in phase three.
F3 permits **Qb5 or Qc6**. Qb5 establishes the final cage a7/a8 and completes
phase three. Qc6 keeps a valid cage but continues phase three, with Black's
only reply being Kb8. F1 applies only when Black is in a corner.

#### Following can enlarge the cage

Follow can enlarge the cage. With our king a1, queen b2 and Black d1, F3
requires **Qc3**: the cage grows from 6 to 10 squares. It remains valid.

#### Choosing a king step

With our king d1, queen f2 and Black d3, phase three permits **Kc1 or Ke1**
under F4: both stay outside the cage.

With our king c3, queen g4 and Black e5, F4 permits **Kb2, Kc2, Kd2,
Kb3 or Kd3**. Kb2 moves our king farther from Black, but is still permitted.
The cage's fourth-rank wall excludes Kb4 and Kc4; Kd4 is also next to Black.

### Phase four: approaching the target band

| Corner | Final cage along a rank: band | Final cage along a file: band |
| --- | --- | --- |
| a1 | a3, b3, c3 | c1, c2, c3 |
| a8 | a6, b6, c6 | c8, c7, c6 |
| h1 | f3, g3, h3 | f1, f2, f3 |
| h8 | f6, g6, h6 | f6, f7, f8 |

With our king e8, queen d7 and Black a8, the final cage is ready.
No legal step reduces the king distance to the band a6/b6/c6.
T3 permits **Ke7**, keeping that distance at two.

### Phase five: mating choices

With our king c2, queen b4 and Black a2, the final cage is ready and
our king is on its target band. M1 permits **Qb2#**, **Qa4#** or **Qa5#**.

### A complete game

White king f2, queen g2, Black king c4.

[FEN "8/8/8/8/2k5/8/5KQ1/8 w - - 0 1"].

```text
1. Qf3 Kc5 2. Qd3 Kb4 3. Qc2 Ka3 4. Qb1 Ka4
5. Qb2 Ka5 6. Qb3 Ka6 7. Qb4 Ka7 8. Qb5 Ka8
9. Ke3 Ka7 10. Kd4 Ka8 11. Kc5 Ka7 12. Kc6 Ka8 13. Qb7#
```

The queen establishes a valid cage and reaches knight distance. In phase three,
it restores knight distance after Black's replies. With Qb5, the final
cage is ready: Black alternates between a7 and a8. The queen stays while
our king approaches the band c8/c7/c6, then Qb7 mates.
