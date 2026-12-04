# The KQK Knight Follow method

We play White's king and queen against Black's king, with White to move
in any legal position.

The KQK Knight Follow method gives concrete instructions for choosing White's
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

1. Build a valid quarter cage, then bring the queen to knight distance from
   Black's king.
2. Follow Black's king with queen moves to knight distance until Black is confined to
   two neighbouring edge squares.
3. Bring our king to support the mate, then mate.

## Definitions

### Distances and squares

**Square guarded by our king.** A square next to our king, including
diagonally.

**Square attacked by Black's king.** A square next to Black's king, including
diagonally.

**Free corner.** An unoccupied board corner.

**Knight distance.** Our queen is at knight distance from Black's king when
a knight on our queen's square would attack Black's king.

### Quarter cages

**Quarter cage.** Consider the rectangular blocks of board squares whose
opposite corners are the queen's square and a board corner, including both.
We call such a block a quarter cage when Black's king occupies a square of
the block that is not on the queen's rank or file and our king is outside the
whole block. The block's board corner is the quarter cage's corner.

**Valid quarter cage.** A quarter cage in which the queen is neither
diagonally next to its corner nor a knight's move from its corner.

**Note:** With the queen a knight's move from its corner, the quarter cage
consists of two times three or three times two squares. With Black's king in
its corner and Black to move, Black has no legal move. With the queen
diagonally next to its corner, the quarter cage consists of two times two
squares, and Black's king in its corner is in check. The rules therefore
require a valid quarter cage.

### Finishing squares and cages

**Queen cage lock squares.** Each corner has two, listed in the table.

**Support mating square.** The square two diagonal steps from the quarter cage
corner.

**Mating square.** The square diagonally next to the quarter cage corner.

| Quarter cage corner | Queen cage lock square | Support mating square | Mating square |
| --- | --- | --- | --- |
| a8 | d7 | c6 | b7 |
| a8 | b5 | c6 | b7 |
| h8 | e7 | f6 | g7 |
| h8 | g5 | f6 | g7 |
| a1 | d2 | c3 | b2 |
| a1 | b4 | c3 | b2 |
| h1 | e2 | f3 | g2 |
| h1 | g4 | f3 | g2 |

**Target cage.** A valid quarter cage with our queen on a queen cage lock square of
its quarter cage corner.

## How to follow the instructions

Each rule begins with a bold heading that describes its purpose. The heading
adds no instruction.

Rule numbers identify the phase and the rule within it: **1.1** is the first
rule of phase one. **0.1** is the rule of phase zero.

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

**Scope of the move guarantees.** From every legal starting position, first
check the entry condition of phase zero. A guarantee about a rule applies only when the
instructions actually lead you to check that rule in that position. This
covers every permitted White choice and every legal Black reply. To test
a proposed counterexample, show how the method reaches both the board
position and the rule being checked.

Whenever you enter a phase or resume at a specified rule, one pass through
the applicable rules supplies a move. When you reach a rule whose condition
holds, it supplies at least one move. An instruction marked (*) allows
exactly one move when it applies. These guarantees add no check for the player.

**Exit state** describes the position in which a phase is left: after Black's
reply to the phase's last White move, or immediately after that White move if
it gives checkmate. A phase that can end the game
says so in its exit state. It adds no check for the player.

## Playing instructions

### How this is organized

Start with phase 0. If its entry condition does not apply, go on to the next
phase. On each turn, concentrate on the rules of your current phase. Steps
can repeat, but the phases go forward only. Once you leave or skip a phase,
you can set it aside for the rest of the game.

**Tip · If you spot a mate**
Each phase gives you one task to concentrate on. The method can take several
moves even when you could mate at once. If you spot a mate in one or a forced
mate in two, you can of course always leave the method and play it. Following the instructions
guarantees checkmate without having to look for a quicker finish.

### Phase zero: corner mate

**Enter if:** Black's king is in a corner, our king guards the square
diagonally next to that corner, and the queen can move to that square.

**Exit state:** checkmate.
- **0.1 Corner mate.** * Move the queen to that guarded square diagonally
  next to Black's king. This is mate.

### Phase one: build a valid quarter cage

**Enter if:** there is no valid quarter cage.

**Exit state:** a valid quarter cage, or checkmate by 1.2.
- **1.1 Build a valid quarter cage.** If a queen move to a square guarded by
  our king or a square not attacked by Black's king can build a valid quarter
  cage, play it - Then after any Black move, proceed to phase two.
- **1.2 Reach the edge.** If the queen is off the edge, move it to any edge
  square that Black's king does not attack, including a corner. If this move
  gives checkmate, the game is over. After any Black reply, proceed to phase
  two if there is a valid quarter cage. Otherwise, continue with 1.1.
- **1.3 Go to a corner.** If the queen is not in a corner, move it to any
  free corner not attacked by Black's king - Then after any Black move,
  continue with 1.1.
- **1.4 Go to another corner.** Move the queen to any other free corner not
  attacked by Black's king - Then after any Black move, continue with 1.1.

**Note:** Rules 1.3 and 1.4 are played at most once in total. After either
rule, 1.1 builds a valid quarter cage on our next move.

### Phase two: establish knight distance

**Enter if:** there is no target cage and the queen is not at knight distance.

**Exit state:** a valid quarter cage in which the queen is at knight distance
after Black's move, or in which the queen's last move went to knight distance.
Either 2.1 or 2.2 can already have built the target cage. In that case, skip
phase three and proceed to phase four.
- **2.1 Move to knight distance.** If you can move the queen to a square at
  knight distance, keeping a valid quarter cage with the same quarter cage
  corner, play it - Then after any Black move, proceed to phase three.
- **2.2 Move to an adjacent rank or file.** Move the queen to a square on a
  rank next to Black's king's rank or on a file next to Black's king's file.
  The queen may move along such a rank or file if she is already on it.
  Choose a square guarded by our king or not attacked by Black's king,
  keeping a valid quarter cage with the same quarter cage corner.
  After any Black move, if the queen is at knight
  distance, proceed to phase three. Otherwise, continue with 2.1.

### Phase three: follow at knight distance until the target cage is reached

**Enter if:** there is no target cage.

**Exit state:** the target cage.
- **3.1 Corner finish.** * If Black's king is in a corner, move the queen to the reachable queen cage lock square of that corner - Then after any Black move, continue with 4.1.

**Note:** In positions reached here, the queen can reach exactly one of the two
queen cage lock squares, and this move creates the target cage.
- **3.2 Invert from edge rank.** * If the queen stands on either edge rank
  (1 or 8) and is at knight distance, move the queen along its file to knight
  distance from Black's king - Then after any Black move, continue with 3.1.
- **3.3 Invert from edge file.** * If the queen stands on either edge file
  (the a-file or the h-file) and is at knight distance, move the queen along its rank to knight
  distance from Black's king - Then after any Black move, continue with 3.1.
- **3.4 Follow.** If you can move the queen to a square at knight distance,
  keeping a valid quarter cage with the same quarter cage corner, play it
  (also if the queen is already at knight distance). Immediately after moving
  the queen, check whether there is a target cage. If so, continue with 4.1
  after Black's reply. Otherwise, continue with 3.1 after Black's reply.
- **3.5 Keep the queen in place.** Move our king to any square outside the valid quarter cage - Then
  after any Black move, continue with 3.1.

### Phase four: mate

**Enter this phase whenever you reach it.**

**Exit state:** checkmate.

Use the support mating square and mating square of the target cage.
- **4.1 Mate.** * If our king is on the support mating square, move the queen
  to the mating square. This is mate.
- **4.2 Approach along a rank or file.** * If our king shares the support
  mating square's rank or file, move our king one square along that line
  towards the support mating square.
- **4.3 Walk around the queen.** * If our king is on the edge of the board
  and diagonally next to our queen, move our king one square orthogonally off
  that edge.
- **4.4 Approach diagonally.** * Move our king one square diagonally, closer
  to both the support mating square's rank and its file.

After each king move and Black's reply, continue with 4.1.

## Explanations

The method book illustrates a [complete game from an open board to mate](book/kqk-knight-follow-method-book.html#game)
and explains [why Knight Follow works](book/kqk-knight-follow-method-book.html#why-the-method-works).

### Phase zero: corner mate

At the start, a guarded queen move diagonally next to the cornered king takes
priority even if the target cage already exists.

### Phase one: build a valid quarter cage

This phase takes at most three White moves.

A block with the queen a knight's move from its corner is excluded. For
example, place our king on h8 and queen on c2. With Black's king on a1 and
Black to move, it is stalemate. Move Black's king to b1 in the same diagram
and it is in check with two legal replies, **Ka1** and **Kxc2**. The queen
covers the same squares in both positions, but on b1 Black can capture her.

A single queen move can sometimes build the valid quarter cage and reach
knight distance from Black's king. If you spot such a move, you can do both at once.
Rule 1.1 also permits a move that builds a valid quarter cage without reaching
knight distance. Black's reply can itself complete a valid quarter cage after 1.2. With our
king on b1 and queen on d7 against Black's king on c3, **1.Qh3+ Kb4** brings
play to phase two.

### Phase two: establish knight distance

This phase takes at most three White moves, of which at most two use 2.2.

With our king on a1 and queen on g1 against Black's king on h8, **Qg6**
would stalemate. The queen is already on a file next to Black's file.
Rule 2.2 permits **Qg2, Qg3, Qg4, Qg5** on that file and **Qa7** on
the adjacent rank. Of those five choices, **Qg5** builds the target cage.

### Phase three: follow at knight distance until the target cage is reached

With our king on f1 and queen on a2 against Black's king on c3, both **Qe2**
and **Qd5** would reach knight distance. Rule 3.3 takes priority and plays the
inversion **Qe2**.

When 3.4 does offer two moves, their continuations can differ. Start with
our king on a1 and queen on a4 against Black's king on b6. Rule 3.3 gives
**1.Qc4**. After **1...Ka7**, resume at 3.1. Rule 3.4 now offers two moves:
**2.Qb5** builds the target cage, while **2.Qc6** keeps play in phase three.

When 3.5 is reached, the queen is already at knight distance. Our king either
occupies the intended diagonal follow square or would stand elsewhere in
the resulting quarter cage, including on a wall. The queen stays in place
while our king takes a permitted step outside the current valid quarter cage.

### Phase four: mate

With our king on e8 and queen on d7 against Black's king on a8, the queen
occupies the diagonal step towards the support mating square c6. Rule 4.3
plays **Ke7**. By comparison, with our king on h5 and queen on e7 against
Black's king on h8, the diagonal towards f6 is clear. Rule 4.4 plays **Kg6**.

### Complete games

Each table gives every White move with its rule and Black’s reply. In the teaching
game Black’s first seven replies let White use as many rules as possible. From
move 8 Black defends as long as possible. The game leaves out 1.2, 1.4, 2.2,
3.3 and 4.3. No game contains more rules. The corner game mates in one move.
The final game reaches the maximum of 31 White moves.

**Most rules in one game, 11 White moves**

White king D1, White queen C1, Black king F2.

[FEN "8/8/8/8/8/8/5k2/2QK4 w - - 0 1"].

| Move | White | Rule | Black |
| --- | --- | --- | --- |
| 1 | Qa1 | 1.3 Go to a corner | Ke3 |
| 2 | Qa2 | 1.1 Build a valid quarter cage | Ke4 |
| 3 | Qd2 | 2.1 Move to knight distance | Kf3 |
| 4 | Qe1 | 3.4 Follow | Kg2 |
| 5 | Qe3 | 3.2 Invert from edge rank | Kf1 |
| 6 | Kd2 | 3.5 Keep the queen in place | Kg2 |
| 7 | Qf4 | 3.4 Follow | Kh1 |
| 8 | Qg4 | 3.1 Corner finish | Kh2 |
| 9 | Ke3 | 4.4 Approach diagonally | Kh1 |
| 10 | Kf3 | 4.2 Approach along a rank or file | Kh2 |
| 11 | Qg2# | 4.1 Mate |  |

[Annotated PGN](examples/kqk-knight-follow-explanation-game.pgn)

**Corner mate, 1 White move**

White king C6, White queen D7, Black king A8.

[FEN "k7/3Q4/2K5/8/8/8/8/8 w - - 0 1"].

| Move | White | Rule | Black |
| --- | --- | --- | --- |
| 1 | Qb7# | 0.1 Corner mate |  |

[Annotated PGN](examples/kqk-knight-follow-illustrated-corner-mate.pgn)

**A longest defense**

White king A1, White queen H3, Black king C2.

[FEN "8/8/8/8/8/7Q/2k5/K7 w - - 0 1"].

| Move | White | Rule | Black |
| --- | --- | --- | --- |
| 1 | Qh1 | 1.3 Go to a corner | Kd3 |
| 2 | Qg2 | 1.1 Build a valid quarter cage | Ke3 |
| 3 | Kb1 | 3.5 Keep the queen in place | Kf4 |
| 4 | Qh3 | 3.4 Follow | Ke5 |
| 5 | Qf3 | 3.4 Follow | Kd4 |
| 6 | Qe2 | 3.4 Follow | Kc3 |
| 7 | Ka1 | 3.5 Keep the queen in place | Kd4 |
| 8 | Qf3 | 3.4 Follow | Ke5 |
| 9 | Qg4 | 3.4 Follow | Kf6 |
| 10 | Qh5 | 3.4 Follow | Ke7 |
| 11 | Qf5 | 3.4 Follow | Kd6 |
| 12 | Qe4 | 3.4 Follow | Kc5 |
| 13 | Qd3 | 3.4 Follow | Kb4 |
| 14 | Qc2 | 3.4 Follow | Ka3 |
| 15 | Kb1 | 3.5 Keep the queen in place | Kb4 |
| 16 | Qd3 | 3.4 Follow | Kc5 |
| 17 | Qe4 | 3.4 Follow | Kd6 |
| 18 | Qf5 | 3.4 Follow | Ke7 |
| 19 | Qg6 | 3.4 Follow | Kd8 |
| 20 | Qe6 | 3.4 Follow | Kc7 |
| 21 | Qd5 | 3.4 Follow | Kb6 |
| 22 | Qc4 | 3.4 Follow | Ka5 |
| 23 | Qb3 | 3.4 Follow | Ka6 |
| 24 | Qb4 | 3.4 Follow | Ka7 |
| 25 | Qb5 | 3.4 Follow | Ka8 |
| 26 | Kc2 | 4.4 Approach diagonally | Ka7 |
| 27 | Kc3 | 4.2 Approach along a rank or file | Ka8 |
| 28 | Kc4 | 4.2 Approach along a rank or file | Ka7 |
| 29 | Kc5 | 4.2 Approach along a rank or file | Ka8 |
| 30 | Kc6 | 4.2 Approach along a rank or file | Ka7 |
| 31 | Qb7# | 4.1 Mate |  |

[Annotated PGN](examples/kqk-knight-follow-illustrated-longest.pgn)

The maximum of 31 White moves can be reached from 56 starting positions on the labelled board.
Counting rotations and reflections as the same gives **7 distinct starting positions**
and **175 distinct complete games** of that length. A different White choice
or Black reply counts as a different game unless one rotation or reflection maps
the starting position and every move of one game onto the other.
[How the games were counted](../../decisions/longest-games-up-to-symmetry-2026-12-03.md)

### The rules in detail, with examples

Each position gives the applicable rule, its FEN and every permitted first move.
Where the rule is a manoeuvre, the example gives every move of the manoeuvre.
Open the group for the phase you want to check.

<details>
<summary>Phase zero: corner mate</summary>

**Example — 0.1: corner mate**

White king C3, White queen B8, Black king A1.

[FEN "1Q6/8/8/8/8/2K5/8/k7 w - - 0 1"].

White plays **Qb2#**.

</details>

<details>
<summary>Phase one: build a valid quarter cage</summary>

**Example — 1.1: build a valid quarter cage**

White king C6, White queen D2, Black king B8.

[FEN "1k6/8/2K5/8/8/8/3Q4/8 w - - 0 1"].

White plays **Qd7**.

**Example — 1.2: reach the edge**

White king D6, White queen B4, Black king C8.

[FEN "2k5/8/3K4/8/1Q6/8/8/8 w - - 0 1"].

White may play **Qa3**, **Qa4**, **Qa5**, **Qb1**, **Qe1**, or **Qh4**.

**Example — 1.3: go to a corner**

White king F8, White queen E8, Black king H8.

[FEN "4QK1k/8/8/8/8/8/8/8 w - - 0 1"].

White plays **Qa8**.

**Example — 1.4: go to another corner**

White king F6, White queen H8, Black king D7.

[FEN "7Q/3k4/5K2/8/8/8/8/8 w - - 0 1"].

White may play **Qa8** or **Qh1**.

</details>

<details>
<summary>Phase two: establish knight distance</summary>

**Example — 2.1: move to knight distance**

White king C3, White queen B8, Black king A2.

[FEN "1Q6/8/8/8/8/2K5/k7/8 w - - 0 1"].

White plays **Qb4**.

**Example — 2.2: move to an adjacent rank or file**

White king D4, White queen C8, Black king A1.

[FEN "2Q5/8/8/8/3K4/8/8/k7 w - - 0 1"].

White may play **Qb7** or **Qb8**.

</details>

<details>
<summary>Phase three: follow at knight distance until the target cage is reached</summary>

**Example — 3.1: corner finish**

White king D4, White queen C8, Black king B2.

[FEN "2Q5/8/8/8/3K4/8/1k6/8 w - - 0 1"].

After **1.Qc4 Ka1**, White plays **2.Qb4**.

**Example — 3.2: invert from edge rank**

White king C6, White queen B8, Black king A6.

[FEN "1Q6/8/k1K5/8/8/8/8/8 w - - 0 1"].

White plays **Qb4**.

**Example — 3.3: invert from edge file**

White king C6, White queen A7, Black king C8.

[FEN "2k5/Q7/2K5/8/8/8/8/8 w - - 0 1"].

White plays **Qe7**.

**Example — 3.4: follow**

White king B5, White queen C6, Black king B8.

[FEN "1k6/8/2Q5/1K6/8/8/8/8 w - - 0 1"].

White plays **Qd7**.

**Example — 3.5: keep the queen in place**

White king H8, White queen G6, Black king F8.

[FEN "5k1K/8/6Q1/8/8/8/8/8 w - - 0 1"].

White plays **Kh7**.

</details>

<details>
<summary>Phase four: mate</summary>

**Example — 4.1: mate**

White king C6, White queen D7, Black king B8.

[FEN "1k6/3Q4/2K5/8/8/8/8/8 w - - 0 1"].

White plays **Qb7#**.

**Example — 4.2: approach along a rank or file**

White king B6, White queen D7, Black king B8.

[FEN "1k6/3Q4/1K6/8/8/8/8/8 w - - 0 1"].

White plays **Kc6**.

**Example — 4.3: walk around the queen**

White king E8, White queen D7, Black king B8.

[FEN "1k2K3/3Q4/8/8/8/8/8/8 w - - 0 1"].

White plays **Ke7**.

**Example — 4.4: approach diagonally**

White king B5, White queen D7, Black king B8.

[FEN "1k6/3Q4/8/1K6/8/8/8/8 w - - 0 1"].

White plays **Kc6**.

</details>

### Verification and scope

The opening corner mate applies to **192** legal starting positions.
The [verification methodology](../verification-methodology.md) describes
the checks on move choices and continuations.

[More annotated games](examples/README.md#kqk-knight-follow) cover individual rules and continuations.
For another example, give an AI a starting position and the [1.0.0 project](https://github.com/dlbbld/krk-and-kqk/tree/1.0.0).
Ask it to return an annotated PGN and verify each move and its applicable rule against that tag’s implementation.
