# The KQK cage method

## How to play

### The words

**King distance (Chebyshev distance).** The larger of the file difference
and the rank difference.

**Manhattan distance.** The file difference plus the rank difference.

**Knight distance, or L-distance.** Two squares along a rank and one along
a file, or two along a file and one along a rank.

**Guarded square.** A square next to our king, including diagonally.

**Cage.** The queen's rank and file, together with two board edges, bound a
rectangle containing the black king. The cage includes its bordering queen
rank and file and the square the queen stands on. Our king must be outside
this rectangle. There is no cage if Black stands on the queen's rank or file.

**Cage size.** The number of squares of the cage. **Smaller** means fewer
squares.

**Valid cage.** A cage containing at least two squares unoccupied by White
and not attacked by our king or queen. Black's current square counts if
it is not attacked.

**L cage.** A valid cage with the queen at knight distance from the black king.

**Empty edge line.** A board-edge rank or file occupied by neither king.
The line includes its two corner squares.

**Final cage.** A valid cage confining Black to exactly two neighbouring
edge squares: a corner and the square next to it. With our pieces in place,
Black can only move from one to the other.

**Target band.** Three squares opposite the final cage, with one empty
rank or file between:

- If Black's two squares share a rank, the band lies two ranks inward,
  from the corner's file to the file two squares inward.
- If they share a file, the band lies two files inward,
  from the corner's rank to the rank two squares inward.

The distance to the band is the **king distance to its nearest square**.

### The method

#### How to perform the instructions

At the start, check Q1. If it applies, complete that mating task.
Otherwise follow the five phases below.

Use the instructions of the current phase, starting with its first rule.
Play a move allowed by the first rule that supplies one. If it allows
several moves, any may be chosen. Wait for Black's reply and repeat.

Start with phase one. Enter a phase if its entry condition holds;
otherwise skip it. When its goal is reached, continue to the next phase
and apply the same check. Once a phase is skipped or completed, leave it
behind. In particular, after reaching an L cage, remain in phase three
even if Black steps out of knight distance.

#### The rules

##### Quick check

- **Q1 Corner opposition.** If Black is in a corner and our king stands
  on a bordering edge with one square between the kings, play the mate in one.

##### Phase one: build the cage

**Enter if:** there is no valid cage.

**Goal:** a valid cage. This phase takes at most three White moves.

- **C1 Build a cage.** If a queen move can build a valid cage with the
  queen not attacked by the black king or guarded by our king, play it.
  Any cage size is allowed.
- **C2 Reach an empty edge line.** If the queen is neither in a corner
  nor on an empty edge line, move it to any empty edge line, to a square
  not attacked by the black king.
- **C3 Reach a corner.** Otherwise move the queen to any free corner
  not attacked by the black king.

##### Phase two: reach an L cage

**Enter if:** there is a valid cage, but neither an L cage nor the final cage.

**Goal:** an L cage. Keep our king where it is. This phase takes at most
two White moves.

- **L1 Make an L cage.** If a queen move can make an L cage without
  crossing Black's rank or file, play it. Any cage size is allowed.
- **L2 Shrink the cage.** Otherwise, if a queen move can make the cage
  strictly smaller while keeping it valid, without crossing Black's rank
  or file, choose a move giving the smallest cage size. The queen must be
  unattacked by the black king or guarded by our king. If several moves
  give the same smallest cage size, choose any.

##### Phase three: keep the L cage until the final cage

**Enter if:** an L cage has been reached, but the final cage has not.

**Goal:** the final cage.

- **H1 Build the final cage.** If a queen move can make the final cage
  without crossing Black's rank or file, play it.
- **H2 Make an L cage.** If the queen stands on a board edge and can
  move **along its rank or file** to an L cage with the queen **off every
  board edge**, do so. Only this inward edge move may cross Black's rank
  or file. Otherwise, if a queen move can make an L cage without crossing
  Black's rank or file, play it. Any resulting cage size is allowed.
- **H3 King march.** Otherwise move our king to any legal square outside
  the cage that reduces its **Manhattan distance** to Black.
- **H4 Keep king distance.** If no such step is possible, move our king
  to any legal square outside the cage that keeps its king distance to
  Black unchanged.

##### Phase four: reach the target band

**Enter if:** the final cage is present and our king is not on the target band.

**Goal:** our king on any square of the target band. Keep the queen where
it is, and keep our king outside the cage.

- **F1 Reach the target band.** If our king can step onto a square of the
  target band, move it to any such square.
- **F2 Reduce target-band distance.** Otherwise move our king to any legal
  square outside the cage that reduces its king distance to the nearest
  square of the target band.
- **F3 Keep target-band distance.** If no such step is possible, move our
  king to any legal square outside the cage that keeps that distance
  unchanged.

##### Phase five: mate

**Enter if:** the final cage is present and our king is on the target band.

**Goal:** checkmate.

- **M1 Mate in one.** Play a mate in one. If several mating moves are
  available, choose any of them.

## Understanding the method

### The Q1 mating pattern

With Black on a1 and our king on c1, the queen can mate on b2 or the
a-file. With our king on a3, it can mate on b2 or the first rank.
Choose an available mating move. Use the same pattern at the other corners.

### Remember the queen's two jobs

The queen's rank and file make the walls. Knight distance gives a useful
picture for placing the queen without bringing it next to Black.
First make any cage, then reach the L picture. In phase three, restore
that picture whenever Black steps out of it. Our king waits while a
permitted queen move is available; otherwise, bring it closer.

Our king stays outside the cage because standing on a wall can block the
queen's control and let Black through. The bordering wall ends on the
board edges count too.

### Keep the choices simple

In phase one, any valid cage will do. In phase two, make an L cage
immediately if possible; otherwise choose the smallest available cage.
An L cage can then be made on the next move, unless the final cage is
already reached. In phase three, any permitted L cage will do.
The edge exception has one clear direction: move along the queen's
rank or file into the board, restoring the L picture.

The inward edge move in H2 always shrinks the cage. From an edge, the cage
spans all eight files or all eight ranks. Moving the queen inward shortens
that span while the other wall stays where it is.

In phase two, only the queen moves. In phase three, when no permitted
queen move is available, bring the king closer along the ranks and files
by Manhattan distance. If that is blocked, keep the king distance unchanged.

### Near a corner, change the queen's job

H1 gives building the final cage priority over making another L cage.
Once the final cage is ready, stop adjusting the queen and bring our king
towards the target band.

With Black in a corner, a queen on either inward knight-distance square
leaves only one unattacked square in the cage. Such a cage is invalid.

## Details and examples

### Corner pictures and target bands

The listed queen positions leave only one unattacked square when Black
stands **on the corner**. The target band depends on the direction of the
final cage.

| Corner | Queen positions giving an invalid cage | Final cage along a rank: band | Final cage along a file: band |
| --- | --- | --- | --- |
| a1 | b3, c2 | a3, b3, c3 | c1, c2, c3 |
| a8 | b6, c7 | a6, b6, c6 | c8, c7, c6 |
| h1 | f2, g3 | f3, g3, h3 | f1, f2, f3 |
| h8 | f7, g6 | f6, g6, h6 | f6, f7, f8 |

### Preparing to build a cage

White king e6, queen e2, Black king f8.

```text
1. Qe1 Ke8 2. Qa1 Kd8 3. Qa7
```

No queen move builds a cage initially. Qe1 reaches an empty edge line;
Qa1 reaches a corner. Qa7 then builds the cage. At each turn, try C1
before making the next preparation move.

### An edge queen moves into the board

White king f1, queen a2, Black king c3. H2 requires **Qe2**.
It makes an interior L cage by a move along the queen's rank.
Qd5 also makes an L cage, but the inward edge move takes priority.

An inward edge move is not always available after Black's reply. With our
king a1, queen b1 and Black e2, phase two permits **1. Qc1 Kf2**.
Phase three then requires **2. Qd1**, restoring the L cage along the edge.

### Building the final cage takes priority

White king e5, queen d3, Black king b2. After **1. Qc4 Ka1**, H1 requires
**2. Qb4**, building the final cage. Qb3 and Qc2 would restore knight
distance but stalemate Black, so neither makes a valid L cage.

### Cage size

With our king a1, queen b1 and Black d4, the cage size is **56**:
seven files, b–h, and eight ranks, 1–8. Phase two permits **Qb3 or Qc2**
to make an L cage. Qb5 crosses Black's rank and is not permitted.

### Smallest shrink and ties

With our king a1, queen b1 and Black g4, no L cage is immediately
available. L2 requires **Qf1**, giving a cage of 24 squares. After any
Black reply, an L cage can be made on the next move.

With our king a1, queen c1 and Black f6, L2 permits **Qe3 or Qc5**.
Both give the smallest available cage, of 24 squares. Either may be played.

### King steps and the finish

With our king d1, queen f2 and Black d3, phase three permits **Kc1 or Ke1**
under H4: both keep the king distance to Black at two and stay outside
the cage.

With our king e8, queen d7 and Black a8, the final cage is ready.
No legal step reduces the king distance to the band a6/b6/c6.
F3 permits **Ke7**, keeping that distance at two.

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

The queen establishes a cage and reaches the L picture. In phase three,
it restores knight distance after Black's replies. With Qb5, the final
cage is ready: Black alternates between a7 and a8. The queen stays while
our king approaches the band c8/c7/c6, then Qb7 mates.
