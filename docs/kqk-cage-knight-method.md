# The KQK cage method

## The words

**King distance (Chebyshev distance).** The larger of the file difference
and the rank difference.

**Queen knight distance.** Our queen is two squares along a rank and one
along a file from the black king, or two along a file and one along a rank.
We also say the queen is at knight distance from Black.

**Cage.** The queen's rank and file, together with two board edges, bound a
rectangle. The rectangle includes its bordering queen rank and file and
the square the queen stands on. We call it a cage when the black king is
inside it, our king is outside it, and the queen is either not attacked by
the black king or guarded by our king. There is no cage if Black stands on
the queen's rank or file.

**Cage size.** The number of squares of the cage. **Smaller** means fewer
squares.

**Valid cage.** A cage is valid unless the queen is at knight distance from
a board corner and the black king is either:

- in that corner; or
- on an edge square next to that corner, diagonally adjacent to the queen.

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

## Instructions

### How to perform the instructions

At the start, check Q1. If it applies, complete that mating task.
Otherwise follow the five phases below.

Use the instructions of the current phase, starting with its first rule.
Play a move allowed by the first rule that supplies one. If it allows
several moves, any may be chosen. After Black's reply, start again with
the first rule of the current phase.

**Note:** The instructions are designed so that one pass through the
phase's rules always provides a move.

Start with phase one. Enter a phase if its entry condition holds;
otherwise skip it. When its goal is reached, continue to the next phase
and apply the same check. Once a phase is skipped or completed, leave it
behind. In particular, after reaching queen knight distance, remain in phase
three even if Black steps out of knight distance.

In phases two and three, every move must keep the cage valid.

### Quick check

- **Q1 Corner opposition.** If Black is in a corner and our king stands
  on a bordering edge with one square between the kings, play the mate in one.

### Phase one: build a valid cage

**Enter if:** there is no valid cage.

**Goal:** a valid cage.

- **C1 Build a valid cage.** If a queen move can build a valid cage, play it.
  Any cage size is allowed.
- **C2 Reach an empty edge line.** If the queen is neither in a corner
  nor on an empty edge line, move it to any empty edge line, to a square
  not attacked by the black king.
- **C3 Reach a corner.** Otherwise move the queen to any free corner
  not attacked by the black king.

### Phase two: bring the queen to knight distance

**Enter if:** there is a valid cage, but no final cage, and our queen is not
at knight distance.

**Goal:** queen knight distance.

- **L1 Bring the queen to knight distance.** If the queen can reach knight
  distance while keeping a valid cage, without crossing Black's rank or file,
  play it.
- **L2 Shrink the cage.** Otherwise, if a queen move can make the cage
  strictly smaller while keeping it valid, without crossing Black's rank
  or file, choose a move giving the smallest cage size. If several moves
  give the same smallest cage size, choose any.

### Phase three: reach the final cage

**Enter if:** there is a valid cage, but no final cage, and our queen is at
knight distance.

**Goal:** the final cage.

- **H1 Corner finish.** If Black is in a corner, move the queen one square
  straight towards the nearest board edge.
- **H2 Invert.** If the queen stands on a board edge and Black is at knight
  distance, move the queen orthogonally inward to knight distance.
- **H3 Follow.** If you can move the queen to another square at knight
  distance while keeping a valid cage, without crossing Black's rank or file,
  play it.
- **H4 King march.** Otherwise move our king to any legal square outside
  the cage. Reduce its king distance to Black if possible;
  otherwise keep it unchanged.

### Phase four: reach the target band

**Enter if:** the final cage is present and our king is not on the target band.

**Goal:** our king on any square of the target band.

- **F1 Reach the target band.** If our king can step onto a square of the
  target band, move it to any such square.
- **F2 Reduce target-band distance.** Otherwise move our king to any legal
  square outside the cage that reduces its king distance to the nearest
  square of the target band.
- **F3 Keep target-band distance.** If no such step is possible, move our
  king to any legal square outside the cage that keeps that distance
  unchanged.

### Phase five: mate

**Enter if:** the final cage is present and our king is on the target band.

**Goal:** checkmate.

- **M1 Mate in one.** Play a mate in one. If several mating moves are
  available, choose any of them.

## Explanations

### Quick check

With Black on a1 and our king on c1, the queen can mate on b2 or the
a-file. With our king on a3, it can mate on b2 or the first rank.
Choose an available mating move. Use the same pattern at the other corners.

### Phase one: build a valid cage

**Information:** This phase takes at most three White moves.

The queen's rank and file make the walls. Any valid cage will do; if none
can be built immediately, the edge and corner moves prepare one.

Our king stays outside the cage because standing on a wall can block the
queen's control and let Black through. The bordering wall ends on the
board edges count too.

The invalid pictures leave only the corner square unattacked. With Black
in the corner, it has no legal move. On the neighbouring edge square,
Black is in check and can only move into the corner.

### Phase two: bring the queen to knight distance

**Information:** This phase takes at most two White moves. Only the queen moves.

Knight distance gives a picture for placing the queen without bringing it
next to Black. Reach it immediately if possible; otherwise choose the
smallest available cage. Queen knight distance can then be reached on the
next move, unless the final cage is already reached.

### Phase three: reach the final cage

After following the method into a phase-three position with Black in a corner,
the queen is two squares from one of that corner's edges and three from the
other. H1 moves it one square along its rank or file towards the nearer edge,
establishing the final cage. This guarantee concerns positions reached by the
method, rather than arbitrary positions with Black in a corner.

A queen on either inward knight-distance square would leave only one
unattacked square in the cage. Such a cage is invalid.

Otherwise, restore knight distance whenever Black steps out of it. H2
applies when the queen is on an edge and Black is already at knight distance.
Its inward destination is unique. This inversion always shrinks the cage:
from an edge, the cage spans all eight files or all eight ranks. Moving
inward shortens that span while the other wall stays where it is.

H3 permits any other queen square at knight distance that keeps the cage
valid without crossing Black's rank or file. Following can enlarge the cage.
It can also establish the final cage. If two Follow moves are available,
one may establish the final cage while the other continues phase three;
either may be chosen.

Our king waits while a permitted queen move is available. Otherwise reduce
its king distance to Black if possible, or keep that distance unchanged.

### Phase four: reach the target band

The final cage holds Black on two neighbouring edge squares. The queen
stays where it is while our king approaches the target band. A sideways
step may be needed before the king can get closer.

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

#### Invalid cage pictures

For the a8 corner, these are the four invalid cages:

| Black king | Queen |
| --- | --- |
| a8 | b6 |
| a8 | c7 |
| a7 | b6 |
| b8 | c7 |

Use the same pictures at the other corners, rotated or reflected.

### Phase two: reaching knight distance or shrinking

With our king a1, queen b1 and Black d4, the cage size is **56**:
seven files, b–h, and eight ranks, 1–8. L1 permits **Qb3 or Qc2**
to reach queen knight distance. Qb5 crosses Black's rank and is not permitted.

With our king a1, queen b1 and Black g4, queen knight distance cannot be
reached immediately while keeping the cage valid. L2 requires **Qf1**, giving
a cage of 24 squares. After any Black reply, queen knight distance can be
reached on the next move while keeping the cage valid.

With our king a1, queen c1 and Black f6, L2 permits **Qe3 or Qc5**.
Both give the smallest available cage, of 24 squares. Either may be played.

Knight distance alone is not enough. With White king d6, queen h2 and Black
king b8, **1. Qh7 Ka8** leaves White in phase two. **2. Qc7 is stalemate**:
it reaches knight distance, but a8 is the cage's only unattacked square.
L1 therefore has no permitted move. L2 requires **2. Qd7**, establishing the
final cage a8/b8. One continuation is **2...Kb8 3. Kc6 Ka8 4. Qb7#**.

### Phase three: reaching the final cage

#### Moving from an edge

White king f1, queen a2, Black king c3. H2 requires **Qe2**.
It reaches queen knight distance inside the board by a move along the
queen's rank.
Qd5 also reaches knight distance while keeping the cage valid, but the inversion
takes priority.

An inward edge move is not always available after Black's reply. With our
king a1, queen b1 and Black e2, phase two permits **1. Qc1 Kf2**.
H3 then requires **2. Qd1**, restoring knight distance along the edge.

#### Finishing when Black enters a corner

White king e5, queen d3, Black king b2. After **1. Qc4 Ka1**, H1 requires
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
H3 permits **Qb5 or Qc6**. Qb5 establishes the final cage a7/a8 and completes
phase three. Qc6 keeps a valid cage but continues phase three, with Black's
only reply being Kb8. H1 applies only when Black is in a corner.

#### Following can enlarge the cage

Follow can enlarge the cage. With our king a1, queen b2 and Black d1, H3
requires **Qc3**: the cage grows from 14 to 18 squares. It remains valid.

#### A king step that keeps the distance

With our king d1, queen f2 and Black d3, phase three permits **Kc1 or Ke1**
under H4: both keep the king distance to Black at two and stay outside
the cage.

### Phase four: approaching the target band

| Corner | Final cage along a rank: band | Final cage along a file: band |
| --- | --- | --- |
| a1 | a3, b3, c3 | c1, c2, c3 |
| a8 | a6, b6, c6 | c8, c7, c6 |
| h1 | f3, g3, h3 | f1, f2, f3 |
| h8 | f6, g6, h6 | f6, f7, f8 |

With our king e8, queen d7 and Black a8, the final cage is ready.
No legal step reduces the king distance to the band a6/b6/c6.
F3 permits **Ke7**, keeping that distance at two.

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
