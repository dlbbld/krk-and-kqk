# The KQK knight approach method

## Plan of play

1. Build a queen quarter cage.
2. Follow Black with queen moves to knight distance until Black is confined to
   two neighbouring edge squares.
3. Bring our king to support the mate, then mate.

## The words

### Distances and squares

**King distance (Chebyshev distance).** Compare the file and rank differences.
Use the greater number; if they are equal, use that value.

**Opposition.** The kings share a rank or file with one square between them.

**Square guarded by our king.** A square next to our king, including
diagonally.

**Available square.** A square to which the named piece can legally move.

**Free corner.** An unoccupied board corner.

**Bordering edge.** An edge rank or file meeting at Black's corner.

**Inward.** Away from the specified board edge or edges, towards the board's
interior.

**Queen knight distance.** Our queen is two squares along a rank and one along
a file from the black king, or two along a file and one along a rank. We also
say the queen is at knight distance from Black.

### Queen quarter cages

**Queen quarter cage.** Consider the rectangular blocks of board squares whose
opposite corners are the queen's square and a board corner, including both. We
call such a block a queen quarter cage when Black's king occupies a square of
the block that is not on the queen's rank or file, our king is outside the whole
block, and the queen is not a knight's move from the block's corner. The block's
board corner is the queen quarter cage's corner.

**Quarter cage size.** The number of squares in the queen quarter cage. A
smaller queen quarter cage has fewer squares.

**One-line cage.** A queen quarter cage with exactly one interior rank or
exactly one interior file. The queen's rank and file are not counted.

**One-rank cage.** A one-line cage with exactly one interior rank.

**One-file cage.** A one-line cage with exactly one interior file.

**Final cage.** A queen quarter cage with our queen on a cage lock square of
its corner.

### Finishing squares

**Cage lock squares.** Each corner has two, listed in the table.

**Cage lock square of a one-line cage.** For a one-rank cage, the cage lock
square of its corner on the queen's rank. For a one-file cage, the one on the
queen's file.

**Support mating square.** The square in the table row of the one-line cage's
cage lock square. It is a knight's move from the corner.

**Mating square.** The square one step diagonally inward from the corner.

| Corner | Cage lock square | Support mating square | Mating square |
| --- | --- | --- | --- |
| a8 | d7 | b6 | b7 |
| a8 | b5 | c7 | b7 |
| h8 | e7 | g6 | g7 |
| h8 | g5 | f7 | g7 |
| a1 | d2 | b3 | b2 |
| a1 | b4 | c2 | b2 |
| h1 | e2 | g3 | g2 |
| h1 | g4 | f2 | g2 |

### Edges

**Empty edge line.** One of the four outer lines - rank 1, rank 8, the a-file
or the h-file - with neither king standing on it.

## How to play

We play White's king and queen against Black's king, with White to move,
in any legal position.

### How to perform the instructions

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

**Exit state** describes the position when a phase is left: after Black's
reply to the phase's last White move, or at mate. It adds no check for the
player.

**Note:** The instructions are designed so that, whenever you enter a phase,
one pass through its rules provides a move. We assume that the
half-move clock is zero in the starting position. Following the rules leads
to mate within 50 White moves, whichever permitted candidates and Black
replies are chosen.

### Phase zero A: corner opposition

**Enter if:** Black's king is in a corner and our king stands on a bordering
edge with one square between the kings.

**Exit state:** mate.
- **ZA1 Corner opposition mate.** Play any mate in one.

### Phase zero B: guarded corner mate

**Enter if:** Black's king is in a corner, our queen is at knight distance
from Black, and our king guards the square one step diagonally inward from
that corner.

**Exit state:** mate.
- **ZB1 Guarded corner mate.** * Move the queen to the square one step
  diagonally inward from Black's corner. This is mate.

### Phase one: build a queen quarter cage

**Enter if:** there is no queen quarter cage.

**Exit state:** a queen quarter cage.
- **C1 Build a queen quarter cage.** If a queen move to a square guarded by our
  king or a square not attacked by the black king can build a queen quarter
  cage, play it - Then after any Black move, proceed to phase two.
- **C2 Reach an empty edge line.** If the queen is neither in a corner nor on an
  empty edge line, move it to any empty edge line, to a square not attacked by
  the black king, including a corner of that line, whether the other edge line
  through the corner is empty or occupied by either king - Then after Black's
  move, if there is a queen quarter cage, proceed to phase two. Otherwise,
  continue with C1.
- **C3 Reach a corner.** Move the
  queen to any free corner not attacked by the black king - Then after any Black
  move, continue with C1.

### Phase two: bring the queen to knight distance

**Enter if:** there is no final cage and our queen is not at knight distance.

**Exit state:** the final cage, or a queen quarter cage in which our last move put the
queen at knight distance, or in which Black's reply to K2 put the queen at knight
distance. After K1, Black's reply may have left knight distance.
- **K1 Bring the queen to knight distance.** If the queen can reach knight
  distance while keeping a queen quarter cage with the same corner, play it -
  Then after any Black move, proceed to phase three.
- **K2 Reposition the queen.** If Black's king is adjacent to neither the
  queen's rank nor the queen's file, move the queen to a square guarded by our
  king or a square not
  attacked by the black king, keeping a queen quarter cage with the same corner
  and with Black's king adjacent to the queen's rank or file - Then if after
  White's move there is a final cage, after any Black move, continue with M1.
  Otherwise, after Black's move, if the queen is at knight distance, proceed
  to phase three. Otherwise, continue with K1.
- **K3 Create the final cage.** * If there is a one-line cage, move the queen to
  its cage lock square - Then after any Black move, continue with M1.

### Phase three: reach the final cage

**Enter if:** there is no final cage.

**Exit state:** the final cage.
- **F1 Corner finish.** * If Black is in a corner, move the queen to a cage
  lock square of that corner - Then after any Black move, continue with M1.

Note: In positions reached here, the queen can reach exactly one of the two
cage lock squares, and this move creates the final cage.
- **F2 Invert.** * If the queen stands on a board edge and Black's king is at
  knight distance, move the queen orthogonally inward to knight distance
  from Black's king - Then after any Black move, continue with F1.
- **F3 Follow.** If you can move the queen to another square at knight
  distance, keeping a queen quarter cage with the same corner, play it - Then if after
  White's move there is a final cage, after any
  Black move, continue with M1. Otherwise, after any Black move,
  continue with F1.
- **F4 King march.** Move our king to any square outside the queen quarter cage - Then
  after any Black move, continue with F1.

### Phase four: mate

**Enter if:** the final cage is present.

**Exit state:** checkmate.

Use the support mating square and mating square of the final cage.
- **M1 Reach the support mating square.** If our king is not on the support
  mating square, move it to an available square outside the queen quarter cage with the
  smallest king distance to the support mating square - Then after any
  Black move, continue with M1.
- **M2 Mate.** * Move the queen to the mating square. This is mate.

## Explanations

### Phase zero A: corner opposition

With Black on a1 and our king on c1, the queen can mate on b2 or the
a-file. With our king on a3, it can mate on b2 or the first rank.
Choose an available mating move. Use the same pattern at the other corners.
This phase is checked before phase zero B, including when the queen is
also at knight distance from Black.

### Phase zero B: guarded corner mate

ZB1 covers the remaining guarded corner mates from queen knight distance.
With Black on a8, Qc7 and Kb6 or Kc6 permit Qb7#; Qb6 and Kc6 or Kc7
also permit Qb7#. Reflect these pictures at the other corners. Both
phase-zero phases are checked only at startup.

### Phase one: build a queen quarter cage

**Information:** This phase takes at most three White moves.

The queen's rank and file make the walls. Any queen quarter cage will do; if
none can be built immediately, the edge and corner moves prepare one.

Black's reply to C2 can itself complete a queen quarter cage. With White Kb1/Qd7
against Kc3, C2 permits Qh3+; after Kb4 the queen's rank and file form a
queen quarter cage. C2's continuation then proceeds to phase two.

A queen quarter cage describes geometry, independently of whose turn it is or whether
the queen is guarded. C1 and K2 state their safety conditions explicitly.
The knight-distance moves are not attacked by Black, and the prescribed
final-cage moves also keep the queen safe. Any queen quarter cage formed after C2 has
at least 16 squares: its queen remains on an edge, so it is never a
knight's move from the block's corner.

Our king stays outside the queen quarter cage because standing on a wall can block the
queen's control and let Black through. Our king must also stay off the
wall ends on the board edges.

A block with the queen a knight's move from its corner is not a queen quarter
cage. Such a block has six squares and leaves only the corner square unattacked.
With Black in the corner, it has no legal move. On the neighbouring edge square,
Black is in check and can only move into the corner.

### Phase two: bring the queen to knight distance

**Information:** This phase takes at most three White moves. Only the queen moves.

Knight distance gives a picture for placing the queen without bringing it
next to Black. K1 takes priority whenever its move is available.

In K2, Black's king is adjacent to the queen's rank or file when the queen's
file is next to Black's file or its rank is next to Black's rank. Any permitted
move establishing that adjacency may be chosen; no queen quarter cage-area
comparison is needed. K2 cannot itself reach knight distance, because K1 would
already have supplied that move. Black's reply can put the queen at knight
distance; phase two's goal is then reached, so proceed to phase three.
Otherwise Black has moved away from the new wall or kept it, and K1 is tried
again, so K2 may be needed a second time.

K1's knight distance often ends with Black's reply. The exit state therefore
names our last move: the queen reached knight distance, and phase three
restores it after Black steps away. After K2, the exit state names Black's
reply instead.

Whenever K3 is reached, Black is in a corner and a one-line cage exists.
Moving the queen to its cage lock square creates the final cage. Use that
move and continue directly with M1 in phase four.
K1 can also create a final cage, in which case phase three is skipped.
K2's final-cage branch continues directly with M1.

### Phase three: reach the final cage

After following the method into a phase-three position with Black in a corner,
the queen is one move from exactly one of that corner's two cage lock squares.
F1 moves it there, establishing the final cage. With Black on h8, Qe6 moves
to e7; in the corresponding file-oriented position, Qf5 moves to g5.
This guarantee concerns positions reached by the method, rather than
arbitrary positions with Black in a corner.

A queen on either inward knight-distance square would leave only one
unattacked square in the block. Such a block is not a queen quarter cage.

Otherwise, restore knight distance whenever Black steps out of it. F2
applies when the queen is on an edge and Black's king is already at knight
distance. Its inward destination is unique. The queen may move more than
one square: with Qa4 against Kb6, play Qc4. This inversion always shrinks the
queen quarter cage: from an edge, the interior spans seven files or seven ranks. Moving
inward shortens that span while the other wall stays where it is.

F3 uses the same queen move as K1: reach another square at knight distance,
keeping a queen quarter cage with the same corner. In phase two, K1 completes
the preparation; in phase three, F3 continues the final-cage task. Following can
enlarge the queen quarter cage. It can also establish the final cage. If two
Follow moves are available, one may establish the final cage while the other
continues phase three; either may be chosen.

Our king waits while a permitted queen move is available. Otherwise move it to
any square outside the queen quarter cage, staying off its walls. In positions
reached by the method, every such king step lets the queen move again after any
Black reply. There is no need to compare distances to Black.

### Phase four: mate

The final cage holds Black on two neighbouring edge squares. Our queen stays on
the cage lock square while our king approaches the support mating square. M1
chooses the smallest king distance among available destinations outside the
queen quarter cage. The queen quarter cage includes its walls. Every tied
closest destination is permitted. A step may have to keep or increase the
distance to go around a wall.

On the support mating square, our king guards the mating square. Moving the
queen there checkmates against either of Black's two remaining squares.
There is no search among mating moves: M2 names the destination directly.
The separate startup phases zero A and zero B retain their immediate mates.

## Details and examples

### Phase one: preparing to build a queen quarter cage

White king e6, queen e2, Black king f8.

```text
1. Qe1 Ke8 2. Qa1 Kd8 3. Qa7
```

No queen move builds a queen quarter cage initially. Qe1 reaches an empty edge line;
Qa1 reaches a corner. Qa7 then builds the queen quarter cage. At each turn, try C1
before making the next preparation move.

#### The queen a knight's move from the corner

For the a8 corner, these blocks have six squares and are not queen quarter cages:

| Black king | Queen |
| --- | --- |
| a8 | b6 |
| a8 | c7 |
| a7 | b6 |
| b8 | c7 |

Use the same pictures at the other corners, rotated or reflected.
A four-square block is a queen quarter cage: the queen on b7 is not a knight's move from
a8. With Black on a8 and the queen on b7,
guarded by our king outside the queen quarter cage, it is checkmate. ZB1 handles the
additional starting mates; no preparatory rule reaches such a mate later.

### Phase two: knight distance, adjacency and the final cage

With our king a1, queen b1 and Black d4, K1 permits **Qb3 or Qc2**
to reach queen knight distance. Qb5 crosses Black's rank and is not permitted.

With our king a1, queen b1 and Black g4, queen knight distance cannot be
reached immediately while keeping a queen quarter cage with the same corner. K2 permits **Qf1, Qb3 or
Qd3**. Qf1 puts the f-file next to Black's g-file; the other choices put the
third rank next to Black's fourth rank. There is no need to compare their areas.

With our king a1, queen c1 and Black f6, K2 permits **Qe1, Qe3 or Qc5**.
Each creates a queen quarter cage with Black's king adjacent to
the queen's rank or file.

Black's reply can complete the phase. With our king a1, queen b1 and Black g4,
**1. Qf1 Kg3** puts the queen at knight distance. K2's continuation proceeds to
phase three, where F2 moves the queen off the edge with **2. Qf5**.

Black may remove that adjacency. With our king a1, queen b1 and Black g8:

```text
1. Qf5 Kh8 2. Qd7 Kg8 3. Qe7
```

The first two White moves are K2, bringing the queen's file and then its rank
next to Black. After each Black reply, try K1 first. Qe7 is a K1 move that
reaches knight distance and creates the final cage g8/h8; advance to phase
four after Black replies. This illustrates the three-move preparation bound.

Knight distance alone is not enough. With White king d6, queen h2 and Black
king b8, **1. Qh7 Ka8** leaves White in phase two. **2. Qc7 is stalemate**:
it reaches knight distance, but a8 is the queen quarter cage's only unattacked square.
K1 therefore has no permitted move. The queen's seventh-rank wall is already
next to Black, so K2 does not apply. K3 requires **2. Qd7**, establishing the
final cage a8/b8. One continuation is **2...Kb8 3. Kc6 Ka8 4. Kb6 Kb8
5. Qb7#**. **2. Qd7** establishes the final cage; after Black's reply,
continue directly with M1 in phase four. M1 supplies **3. Kc6** and
**4. Kb6**, reaching the support
mating square. After **4...Kb8**, M2 moves the queen to the mating square
with **5. Qb7#**.

### Phase three: reaching the final cage

#### Moving from an edge

White king f1, queen a2, Black king c3. F2 requires **Qe2**.
It reaches queen knight distance inside the board by a move along the
queen's rank.
Qd5 also reaches knight distance while keeping a queen quarter cage, but
the inversion takes priority.

An inward edge move is not always available after Black's reply. With our
king a1, queen b1 and Black e2, phase two permits **1. Qc1 Kf2**.
F3 then requires **2. Qd1**, restoring knight distance along the edge.

#### Finishing when Black enters a corner

White king e5, queen d3, Black king b2. After **1. Qc4 Ka1**, F1 requires
**2. Qb4**, building the final cage. Qb3 and Qc2 would restore knight
distance, but each puts the queen a knight's move from the corner: there is
no queen quarter cage, and Black is stalemated.

The same corner pictures, reflected around the board:

| Black's corner | Queen positions leaving only one unattacked square |
| --- | --- |
| a1 | b3, c2 |
| a8 | b6, c7 |
| h1 | f2, g3 |
| h8 | f7, g6 |

#### Follow can also establish the final cage

White king a1, queen c4, Black king a7; White to move, already in phase three.
F3 permits **Qb5 or Qc6**. Qb5 establishes the final cage a7/a8 and completes
phase three. Qc6 keeps a queen quarter cage but continues phase
three, with Black's only reply being Kb8. F1 applies only when Black is in a corner.

#### Following can enlarge the queen quarter cage

Follow can enlarge the queen quarter cage. With our king a1, queen b2 and Black d1, F3
requires **Qc3**: the queen quarter cage grows from 14 to 18 squares.

#### Choosing a king step

With our king d1, queen f2 and Black d3, phase three permits **Kc1 or Ke1**
under F4: both stay outside the queen quarter cage.

With our king c3, queen g4 and Black e5, F4 permits **Kb2, Kc2, Kd2, Kb3 or
Kd3**. Kb2 moves our king farther from Black, but is still permitted. The queen
quarter cage's fourth-rank wall excludes Kb4 and Kc4; Kd4 is also next to Black.

### Phase four: mate

#### Approaching the support mating square

With our king e8, queen d7 and Black a8, the final cage is ready.
The support mating square is b6. Our king cannot step through the queen's
wall, so M1 supplies **Ke7**, even though the king distance to b6 stays three.

With our king d6, queen d7 and Black a8, M1 permits **Kc5 or Kc6**.
Both are one king move from b6. Our king must then reach b6 before M2.

#### The mating square

With our king c2, queen b4 and Black a2, our king has reached the support
mating square. M2 supplies **Qb2#**. Other available mates are outside M2.

### A complete game

White king f2, queen g2, Black king c4.

[FEN "8/8/8/8/2k5/8/5KQ1/8 w - - 0 1"].

```text
1. Qf3 Kc5 2. Qd3 Kb4 3. Qc2 Ka3 4. Qb1 Ka4
5. Qb2 Ka5 6. Qb3 Ka6 7. Qb4 Ka7 8. Qb5 Ka8
9. Ke3 Ka7 10. Kd4 Ka8 11. Kc5 Ka7 12. Kc6 Ka8 13. Kc7 Ka7 14. Qb7#
```

The queen establishes a queen quarter cage and reaches knight
distance. In phase three,
it restores knight distance after Black's replies. With Qb5, the final
cage is ready: Black alternates between a7 and a8. The queen stays while
our king approaches the support mating square c7. M2 then moves the queen
to the mating square b7.
