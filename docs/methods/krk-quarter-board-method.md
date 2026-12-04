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
during the rare corner start mate and on the mating move of phase five.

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

**Note:** If our king guards the rook in a quarter cage of two times two squares
and Black's king is in the corner, Black has no legal move when it is Black's
turn. This is stalemate.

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
The numbered steps in 3.2, 5.R2, 5.F2 and the rare corner start mate are the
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

### How this is organized

Start with phase 1. If its entry condition does not apply, go on to the next
phase. On each turn, concentrate on the rules of your current phase. Steps
can repeat, but the phases go forward only. Once you leave or skip a phase,
you can set it aside for the rest of the game.

**Tip · If you spot a mate**
Each phase gives you one task to concentrate on. The method can take several
moves even when you could mate at once. If you spot a mate in one or a forced
mate in two, you can of course always leave the method and play it. Following the instructions
guarantees checkmate without having to look for a quicker finish.

### Phase one: connect king and rook

**Enter if:** our king and rook are not connected.

**Exit state:** our king and rook connected, or checkmate.
- **1.1 Rare corner start.** If Black's king is in a corner and the kings
  are in opposition, perform the rare corner start mate.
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
  are in opposition, perform the rare corner start mate.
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

  1. **King to shrink target.** Move our king to that king shrink target. *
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
- **3.4 King waiting move.** * If the kings are in opposition, make the only king move
  that breaks opposition and keeps the rook guarded. Otherwise, move our king
  into opposition. Then after any Black move, continue with 3.1.

**Note:** When 3.1 applies, the rook moves at most two squares.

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
  rook onto Black's king's rank. That is mate.
- **5.R2 Wait and mate.** Perform this two-move manoeuvre:

  1. **Rook waiting move.** Move the rook one square along its file to the square guarded
     by our king. *
  2. **Rank mate.** After Black's reply, move the rook onto Black's
     king's rank. That is mate. *

**Otherwise, for a one-file quarter cage, follow 5.F1–5.F2.**
- **5.F1 Mate.** * If Black's king is in the quarter cage's corner, move the
  rook onto Black's king's file. That is mate.
- **5.F2 Wait and mate.** Perform this two-move manoeuvre:

  1. **Rook waiting move.** Move the rook one square along its rank to the square guarded
     by our king. *
  2. **File mate.** After Black's reply, move the rook onto Black's
     king's file. That is mate. *

### Rare corner start mate

Follow A if the kings share a file; follow B if the kings share a rank.

#### A: kings sharing a file

If the rook is on the kings' file or an adjacent file, perform this
three-move manoeuvre:

1. **Prepare rook waiting move.** Move the rook to file c if
   the kings are on file a, or to file f if the kings are on file h. *
2. **Rook waiting move.** After Black's reply, move the rook one square along its
   file farther from Black's king's rank. If that would leave the board, move
   it one square the other way instead. *
3. **Rank mate.** After Black's reply, move the rook onto
   Black's king's rank. This is mate. *

Otherwise:

1. **Rank mate.** Move the rook onto Black's king's rank.
   This is mate. *

#### B: kings sharing a rank

If the rook is on the kings' rank or an adjacent rank, perform this
three-move manoeuvre:

1. **Prepare rook waiting move.** Move the rook to rank 3 if
   the kings are on rank 1, or to rank 6 if the kings are on rank 8. *
2. **Rook waiting move.** After Black's reply, move the rook one square along its
   rank farther from Black's king's file. If that would leave the board, move
   it one square the other way instead. *
3. **File mate.** After Black's reply, move the rook onto
   Black's king's file. This is mate. *

Otherwise:

1. **File mate.** Move the rook onto Black's king's file.
   This is mate. *

**Note:** In either three-move manoeuvre, Black has exactly one legal reply after
the first move and exactly one after the second. No mating search is required.

## Explanations

The positions below illustrate when the order of the rules or a prepared move
determines how play continues. The method book gives a [complete illustrated game
from an unconnected rook to mate](book/krk-quarter-board-method-book.html#chapter-game).

### Phase one: connect king and rook

Ordinary connection takes at most two White moves. Rule 1.1 can instead
start the separate corner mate.

With our king on c1 and rook on e3 against Black's king on a2, 1.4 permits
**1.Re2+ Ka1**. The pieces are still unconnected, but the kings are now in
corner opposition. Returning to 1.1 finds the rare corner start mate.
Moving **2.Rb2** to connect instead would stalemate Black.

### Phase two: build a valid quarter cage

This phase takes at most four White moves. With our king on c1 and
rook on d1 against Black's king on a2, 2.3 permits **1.Rd2+**. After
**1...Ka1**, 2.1 finds the corner opposition before 2.2 tries to build a valid quarter cage.

### Phase three: reduce the quarter cage to one line

Either piece may move. This phase takes at most 30 White moves.

In 3.2 our king reaches a shrink target on a quarter cage wall. The valid quarter
cage temporarily disappears. After Black replies, the pending rook step
completes the manoeuvre and restores a smaller valid quarter cage.

In 3.4, compare two positions with the same rook on d4 and Black's king on
e3. With our king on **e5**, the kings are in opposition and Black attacks
e4 between them. White plays **Kd5**, keeping the rook guarded. With our king
on **d5** instead, the same rule plays **Ke5**, taking the opposition.

### Phase four: build the target cage

Either piece may move. This phase takes at most 12 White moves.

With our king on c3 and rook on d2 against Black's king on c1, the quarter cage
corner is a1. The rook's lock square is c2 and our king's is b3. **Rc2+**
is legal and our king guards c2, but Black would stand on the rook's file.
The move therefore fails to build the smaller valid quarter cage required
by 4.R1. Rule 4.R2 also requires the rook already to be on c2. With the rook
still on d2, 4.R3 plays **Kd3**.

### Phase five: mate

Only the rook moves. Once the rook is on c2 and our king on b3, Black's square determines the
finish. Against **Ka1**, 5.R1 plays **Rc1#**. Against **Kb1**, 5.R2 plays
**Rc3 Ka1 Rc1#**. After the waiting move Rc3 our king and rook share a rank.
The pending mating move still follows directly.

### Complete games

Each table gives every White move with its rule and Black’s reply. In the teaching
game Black defends as long as possible from the first move. The game uses every
rule except the rare corner start, 1.2 and 5.R1, with phases four and five in
their rank form. No game contains more rules. The corner game shows all three
rook moves. The final game reaches the maximum of 36 White moves.

**Most rules in one game, 18 White moves**

White king C3, White rook A1, Black king E2.

[FEN "8/8/8/8/8/2K5/4k3/R7 w - - 0 1"].

| Move | White | Rule | Black |
| --- | --- | --- | --- |
| 1 | Rb1 | 1.4 Prepare the connection | Kf2 |
| 2 | Rb3 | 1.3 Connect | Ke2 |
| 3 | Rb4 | 2.3 Step the rook off the shared line | Kf2 |
| 4 | Rd4 | 2.2 Build a valid quarter cage | Ke3 |
| 5 | Kc4 | 3.4 King waiting move | Ke2 |
| 6 | Rd3 | 3.1 Shrink | Ke1 |
| 7 | Kd4 | 3.3 Approach | Ke2 |
| 8 | Ke4 | 3.4 King waiting move | Ke1 |
| 9 | Ke3 | 3.2(1) King to shrink target | Kf1 |
| 10 | Rd2 | 3.2(2) Shrink with rook | Ke1 |
| 11 | Kd3 | 4.R3 King backward step to force shrinking | Kf1 |
| 12 | Re2 | 4.R1 Approach or reach the rook cage lock square | Kg1 |
| 13 | Ke3 | 4.R4 Approach the king cage lock square | Kf1 |
| 14 | Kf3 | 4.R4 Approach the king cage lock square | Kg1 |
| 15 | Rf2 | 4.R1 Approach or reach the rook cage lock square | Kh1 |
| 16 | Kg3 | 4.R2 Build the target cage | Kg1 |
| 17 | Rf3 | 5.R2(1) Rook waiting move | Kh1 |
| 18 | Rf1# | 5.R2(2) Rank mate |  |

[Annotated PGN](examples/krk-quarter-explanation-game.pgn)

**Rare corner start, 3 White moves**

White king H6, White rook H2, Black king H8.

[FEN "7k/8/7K/8/8/8/7R/8 w - - 0 1"].

| Move | White | Rule | Black |
| --- | --- | --- | --- |
| 1 | Rf2 | 1.1(1) Prepare rook waiting move | Kg8 |
| 2 | Rf1 | 1.1(2) Rook waiting move | Kh8 |
| 3 | Rf8# | 1.1(3) Rank mate |  |

[Annotated PGN](examples/krk-quarter-explanation-1-1-rank.pgn)

**A longest defense**

White king B1, White rook H8, Black king E3.

[FEN "7R/8/8/8/8/4k3/8/1K6 w - - 0 1"].

| Move | White | Rule | Black |
| --- | --- | --- | --- |
| 1 | Ra8 | 1.4 Prepare the connection | Kd2 |
| 2 | Ra1 | 1.3 Connect | Kc3 |
| 3 | Ra2 | 2.2 Build a valid quarter cage | Kb3 |
| 4 | Ka1 | 3.4 King waiting move | Kc4 |
| 5 | Rb2 | 3.1 Shrink | Kd4 |
| 6 | Ka2 | 3.3 Approach | Kc3 |
| 7 | Ka3 | 3.4 King waiting move | Kd3 |
| 8 | Kb3 | 3.2(1) King to shrink target | Ke4 |
| 9 | Rc2 | 3.2(2) Shrink with rook | Kd3 |
| 10 | Kb2 | 3.4 King waiting move | Ke4 |
| 11 | Rc3 | 3.1 Shrink | Ke5 |
| 12 | Kb3 | 3.3 Approach | Kd4 |
| 13 | Kb4 | 3.4 King waiting move | Ke4 |
| 14 | Kc4 | 3.2(1) King to shrink target | Kf5 |
| 15 | Rd3 | 3.2(2) Shrink with rook | Ke4 |
| 16 | Kc3 | 3.4 King waiting move | Kf5 |
| 17 | Rd4 | 3.1 Shrink | Kf6 |
| 18 | Kc4 | 3.3 Approach | Ke5 |
| 19 | Kc5 | 3.4 King waiting move | Kf5 |
| 20 | Kd5 | 3.2(1) King to shrink target | Kg6 |
| 21 | Re4 | 3.2(2) Shrink with rook | Kf5 |
| 22 | Kd4 | 3.4 King waiting move | Kg6 |
| 23 | Re5 | 3.1 Shrink | Kg7 |
| 24 | Kd5 | 3.3 Approach | Kf6 |
| 25 | Kd6 | 3.4 King waiting move | Kg6 |
| 26 | Ke6 | 3.2(1) King to shrink target | Kh7 |
| 27 | Rf5 | 3.2(2) Shrink with rook | Kg6 |
| 28 | Ke5 | 3.4 King waiting move | Kh7 |
| 29 | Rf6 | 3.1 Shrink | Kh8 |
| 30 | Ke6 | 3.3 Approach | Kg7 |
| 31 | Ke7 | 3.4 King waiting move | Kh8 |
| 32 | Rf7 | 3.1 Shrink | Kg8 |
| 33 | Kf6 | 4.R4 Approach the king cage lock square | Kh8 |
| 34 | Kg6 | 4.R2 Build the target cage | Kg8 |
| 35 | Rf6 | 5.R2(1) Rook waiting move | Kh8 |
| 36 | Rf8# | 5.R2(2) Rank mate |  |

[Annotated PGN](examples/krk-quarter-illustrated-longest.pgn)

The maximum of 36 White moves can be reached from 1,096 starting positions on the labelled board.
Counting rotations and reflections as the same gives **137 distinct starting positions**
and **3,505,320,360 distinct complete games** of that length. A different White choice
or Black reply counts as a different game unless one rotation or reflection maps
the starting position and every move of one game onto the other.
[How the games were counted](../../decisions/longest-games-up-to-symmetry-2026-12-03.md)

### The rules in detail, with examples

Each position gives the applicable rule, its FEN and every permitted first move.
Where the rule is a manoeuvre, the example gives every move of the manoeuvre.
Open the group for the phase you want to check.

<details>
<summary>Phase one: connect king and rook</summary>

**Example — 1.1: rare corner start, kings sharing a file, mate at once**

White king H3, White rook B8, Black king H1.

[FEN "1R6/8/8/8/8/7K/8/7k w - - 0 1"].

White plays **Rb1#**.

**Example — 1.1: rare corner start, kings sharing a rank, mate at once**

White king C8, White rook H2, Black king A8.

[FEN "k1K5/8/8/8/8/8/7R/8 w - - 0 1"].

White plays **Ra2#**.

**Example — 1.1: rare corner start, kings sharing a rank**

White king F8, White rook B8, Black king H8.

[FEN "1R3K1k/8/8/8/8/8/8/8 w - - 0 1"].

White plays **1.Rb6 Kh7 2.Ra6 Kh8 3.Rh6#**.

**Example — 1.1: rare corner start, kings sharing a file**

White king H6, White rook H2, Black king H8.

[FEN "7k/8/7K/8/8/8/7R/8 w - - 0 1"].

White plays **1.Rf2 Kg8 2.Rf1 Kh8 3.Rf8#**.

**Example — 1.2: connect with a valid quarter cage**

White king B6, White rook C4, Black king B8.

[FEN "1k6/8/1K6/8/2R5/8/8/8 w - - 0 1"].

White plays **Rc7**.

**Example — 1.3: connect**

White king C2, White rook C8, Black king A1.

[FEN "2R5/8/8/8/8/8/2K5/k7 w - - 0 1"].

White plays **Rc3**.

**Example — 1.4: prepare the connection**

White king H8, White rook E6, Black king F7.

[FEN "7K/5k2/4R3/8/8/8/8/8 w - - 0 1"].

White plays **Rh6**.

</details>

<details>
<summary>Phase two: build a valid quarter cage</summary>

**Example — 2.1: rare corner start, kings sharing a rank**

White king F8, White rook E8, Black king H8.

[FEN "4RK1k/8/8/8/8/8/8/8 w - - 0 1"].

White plays **1.Re6 Kh7 2.Rd6 Kh8 3.Rh6#**.

**Example — 2.1: rare corner start, kings sharing a file**

White king H6, White rook H5, Black king H8.

[FEN "7k/8/7K/7R/8/8/8/8 w - - 0 1"].

White plays **1.Rf5 Kg8 2.Rf4 Kh8 3.Rf8#**.

**Example — 2.2: build a valid quarter cage**

White king B6, White rook C5, Black king B8.

[FEN "1k6/8/1K6/2R5/8/8/8/8 w - - 0 1"].

White plays **Rc7**.

**Example — 2.3: step the rook off the shared line**

White king D8, White rook E8, Black king B8.

[FEN "1k1KR3/8/8/8/8/8/8/8 w - - 0 1"].

White plays **Re7**.

</details>

<details>
<summary>Phase three: reduce the quarter cage to one line</summary>

**Example — 3.1: shrink**

White king D7, White rook C6, Black king B8.

[FEN "1k6/3K4/2R5/8/8/8/8/8 w - - 0 1"].

White plays **Rc7**.

**Example — 3.2: shrink with king and rook**

White king B5, White rook C6, Black king B8.

[FEN "1k6/8/2R5/1K6/8/8/8/8 w - - 0 1"].

White plays **1.Kb6 Ka8 2.Rc7**.

**Example — 3.3: approach**

White king D5, White rook C6, Black king B7.

[FEN "8/1k6/2R5/3K4/8/8/8/8 w - - 0 1"].

White may play **Kc5** or **Kd6**.

**Example — 3.4: king waiting move**

White king D7, White rook C6, Black king B7.

[FEN "8/1k1K4/2R5/8/8/8/8/8 w - - 0 1"].

White plays **Kd6**.

</details>

<details>
<summary>Phase four: build the target cage</summary>

**Example — 4.R1: approach or reach the rook cage lock square**

White king F6, White rook E7, Black king H8.

[FEN "7k/4R3/5K2/8/8/8/8/8 w - - 0 1"].

White plays **Rf7**.

**Example — 4.R2: build the target cage**

White king C6, White rook C7, Black king B8.

[FEN "1k6/2R5/2K5/8/8/8/8/8 w - - 0 1"].

White plays **Kb6**.

**Example — 4.R3: king backward step to force shrinking**

White king C6, White rook D7, Black king C8.

[FEN "2k5/3R4/2K5/8/8/8/8/8 w - - 0 1"].

White plays **Kd6**.

**Example — 4.R4: approach the king cage lock square**

White king E7, White rook F7, Black king H8.

[FEN "7k/4KR2/8/8/8/8/8/8 w - - 0 1"].

White plays **Kf6**.

**Example — 4.F1: approach or reach the rook cage lock square**

White king F6, White rook G5, Black king H8.

[FEN "7k/8/5K2/6R1/8/8/8/8 w - - 0 1"].

White plays **Rg6**.

**Example — 4.F2: build the target cage**

White king F3, White rook G3, Black king H2.

[FEN "8/8/8/8/8/5KR1/7k/8 w - - 0 1"].

White plays **Kf2**.

**Example — 4.F3: king backward step to force shrinking**

White king F3, White rook G4, Black king H3.

[FEN "8/8/8/8/6R1/5K1k/8/8 w - - 0 1"].

White plays **Kf4**.

**Example — 4.F4: approach the king cage lock square**

White king G5, White rook G6, Black king H8.

[FEN "7k/8/6R1/6K1/8/8/8/8 w - - 0 1"].

White plays **Kf6**.

</details>

<details>
<summary>Phase five: mate</summary>

**Example — 5.R1: mate**

White king G6, White rook F7, Black king H8.

[FEN "7k/5R2/6K1/8/8/8/8/8 w - - 0 1"].

White plays **Rf8#**.

**Example — 5.R2: wait and mate**

White king B6, White rook C7, Black king B8.

[FEN "1k6/2R5/1K6/8/8/8/8/8 w - - 0 1"].

White plays **1.Rc6 Ka8 2.Rc8#**.

**Example — 5.F1: mate**

White king F7, White rook G6, Black king H8.

[FEN "7k/5K2/6R1/8/8/8/8/8 w - - 0 1"].

White plays **Rh6#**.

**Example — 5.F2: wait and mate**

White king F2, White rook G3, Black king H2.

[FEN "8/8/8/8/8/6R1/5K1k/8 w - - 0 1"].

White plays **1.Rf3 Kh1 2.Rh3#**.

</details>

### Verification and scope

The [recorded quarter-board verification](../../decisions/approved-method-refinements-2026-11-16.md)
gives a maximum of **36 White moves** across **175,168** legal starting
positions and a mean longest line of **24.908864633 White moves**.
The [verification methodology](../verification-methodology.md) describes
how pending manoeuvre steps and all permitted choices are checked.

[More annotated games](examples/README.md#krk-quarter-board) cover individual rules and continuations.
For another example, give an AI a starting position and the [1.0.0 project](https://github.com/dlbbld/krk-and-kqk/tree/1.0.0).
Ask it to return an annotated PGN and verify each move and its applicable rule against that tag’s implementation.
