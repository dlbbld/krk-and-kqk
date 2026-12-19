# The KRK King-Pursuit method

© 2026 Daniel Bächli. Instructions licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

We play White's king and rook against Black's king, with White to move
in any legal position without castling rights.

The KRK King-Pursuit method gives concrete instructions for choosing White's
moves. We assume that the halfmove clock is zero in the starting position.
Following the instructions leads to checkmate within 50 White moves, whichever
permitted moves White chooses and however Black replies.

The method develops an idea from Jesús de la Villa, *100 Basic Endgames You
Must Know: A Starter’s Guide to Chess Endings* (New In Chess, 2026), chapter 1,
Ending 6: king and rook work together to take space from Black's king.

Text introduced by **Note** provides explanation outside the playing
instructions.

## Plan of play

This plan is an informal overview; the playing instructions follow under
Playing instructions.

1. Set up: put the rook behind our king and bring our king towards Black's king.
2. Push: our king takes the opposition and the rook moves up beside Black's
   king, again and again, until mate.

## Definitions

### Squares and distances

**Edge.** The files a and h and the ranks 1 and 8.

**Corner.** The squares a1, a8, h1 and h8.

**Files plus ranks.** The difference in files between two squares plus the
difference in ranks. From b1 to d4 it is 2 + 3 = 5.

**Opposition.** The kings share a rank or file with one square between them.

**Rook behind the king.** The rook stands on the other side of our king from
Black's king, both by files and by ranks. Black's king may stand on our king's
file or rank; the rook may not.

**Note:** With our king on d4 and Black's king on e6, the rook is behind our
king on any square of files a to c and ranks 1 to 3. With Black's king on d6,
files e to h also count.

### The push

**Push.** Phase two. When it begins, the kings stand in opposition and the rook
is behind our king. Two things are fixed then and kept until mate:

- **File push** if the kings share a file, **rank push** if they share a rank.
- **Push corner:** the corner on Black's side of the rook, both by files and by
  ranks.

**Board picture.** Directions in a push are given as if the push corner were
h8, with rank 8 at the top and file h on the right. If the push corner is a8,
swap left and right; if it is h1, swap top and bottom; if it is a1, swap both.
In this picture:

- In a **file push** our king is below Black's king. The rook drives Black's
  king to the right, file by file.
- In a **rank push** our king is to the left of Black's king. The rook drives
  Black's king up, rank by rank.

**Not moving back.** In a file push our king moves up, diagonally up to either
side, or one square to the right. In a rank push he moves to the right,
diagonally to the right (up or down), or one square up.

## How to follow the instructions

**Permitted moves.** A move is permitted unless Black's king can then capture
the rook, or Black is stalemated. The rules choose only among permitted moves:
words such as "nearest" and "as far as possible" compare permitted moves only.

Each rule begins with a bold heading that describes its purpose. The headings
add no instruction. Rule numbers identify the phase and the rule within it:
**1.1** is the first rule of phase one.

Start with phase one. At every White move, check the rules of the current phase
in order and use the first one that supplies a move. If it supplies several,
any may be chosen. The instructions guarantee that one of the rules supplies a
move.

Phase one ends when rule 1.2 starts the push. From then on, use phase two until
mate. Phases go forward only.

An instruction marked (*) allows exactly one move when it applies. This applies
to positions reached by following the method and adds no check for the player.

## Playing instructions

### Phase one: set up

- **1.1 Mate.** * If a move mates, play it.
- **1.2 Start the push.** Unless Black's king is in a corner:
  - * If our king can move into the opposition so that the rook is behind him
    after the move, without moving back, play that move. Judge "moving back" for
    the push this move begins. The push begins with this move: after Black's
    reply, continue with phase two.
  - Otherwise, if the kings already stand in opposition with the rook behind our
    king, the push has begun: proceed to phase two now and choose this move
    there.
- **1.3 King off the edge.** If our king is on the edge, use the first of these
  that supplies a move:
  - **a.** Move our king off the edge.
  - **b.** If our king is in a corner, move him out of the corner along the edge.
  - **c.** Move the rook beside Black's king. Picture the board turned so that
    our king's edge is at the bottom; in a corner, either of his two edges will
    do. In that picture, move the rook to the file next to Black's king's file,
    on our king's side, at least three ranks above Black's king. If Black's king
    is on our king's file, the file on either side will do.
  - **d.** Move the rook to a square as far from Black's king as possible,
    counting files plus ranks.
- **1.4 Walk to Black.** If the rook is behind our king and our king can move so
  that it stays behind him, play one of these king moves. Choose one that ends
  nearest to a square a knight's move from Black's king, counting files plus
  ranks.
- **1.5 Rook behind the king.** If the rook can move to a square diagonally next
  to our king where it stands behind him, do so.
- **1.6 Prepare the rook move.** Move the rook to any square of the file next to
  our king's file, or of the rank next to our king's rank, on the side away from
  Black's king. If Black's king is on our king's file, the file on either side
  will do; the same holds for ranks.

### Phase two: push

Use the board picture of the push throughout.

- **2.1 Mate.** * If a move mates, play it.
- **2.2 Corner.** * If Black's king is on h8, move our king to g6 in a file
  push, or to f7 in a rank push, if he can.
- **2.3 Opposition.** * If our king can move into the opposition below Black's
  king (file push) or to the left of it (rank push), without moving back, do so.
- **2.4 Rook to the line beside Black.** * In a file push, if the rook is not on
  the file directly to the left of Black's king, move it along its rank to that
  file. In a rank push, if the rook is not on the rank directly below Black's
  king, move it along its file to that rank.
- **2.5 Wait.** Move the rook one square along its file in a file push, staying
  below our king's rank. In a rank push, move it one square along its rank,
  staying to the left of our king's file. If the rook is on the edge and has no
  such square, move it one square up (file push) or to the right (rank push),
  level with our king.

**Note:** In 2.2, g6 and f7 are a knight's move from h8.

## Explanations

The positions below show how the rules work together. Each table gives every
White move with its rule and Black's reply. Black defends as long as possible.

### Phase one: set up

This phase takes at most 18 White moves.

With the rook behind our king, our king stands between the rook and Black's
king, by files and by ranks. With our king on the edge there is usually no square behind him for
the rook, so 1.3 brings him off the edge first. Rules 1.5 and 1.6 put the rook
behind our king, and 1.4 brings our king to Black's king while the rook stays
behind. Rule 1.2 then starts the push.

Rule 1.2 starts no push while Black's king is in a corner; the set-up rules
continue meanwhile.

### Phase two: push

This phase takes at most 31 White moves.

Our king follows Black's king into the opposition (2.3), and the rook moves up
to the line beside Black's king (2.4). When neither is possible, the rook waits
(2.5), below our king's rank in a file push. When Black's king reaches the push
corner, 2.2 brings our king a knight's move from it if he can reach that
square.

### Complete games

**Set-up and complete push, 26 White moves**

White king C3, White rook H8, Black king F6.

[FEN "7R/8/5k2/8/8/2K5/8/8 w - - 0 1"].

The push begins with 3.Kd3. It is a file push with push corner h8.

| Move | White | Rule | Black |
| --- | --- | --- | --- |
| 1 | Rb8 | 1.6 Prepare the rook move | Ke6 |
| 2 | Rb2 | 1.5 Rook behind the king | Kd5 |
| 3 | Kd3 | 1.2 Start the push | Kc5 |
| 4 | Rb1 | 2.5 Wait | Kc6 |
| 5 | Kc4 | 2.3 Opposition | Kd6 |
| 6 | Kd4 | 2.3 Opposition | Kc6 |
| 7 | Rb2 | 2.5 Wait | Kc7 |
| 8 | Kc5 | 2.3 Opposition | Kd7 |
| 9 | Kd5 | 2.3 Opposition | Kc7 |
| 10 | Rb1 | 2.5 Wait | Kd7 |
| 11 | Rc1 | 2.4 Rook to the line beside Black | Ke7 |
| 12 | Ke5 | 2.3 Opposition | Kd7 |
| 13 | Rc2 | 2.5 Wait | Ke7 |
| 14 | Rd2 | 2.4 Rook to the line beside Black | Kf7 |
| 15 | Kf5 | 2.3 Opposition | Ke7 |
| 16 | Rd1 | 2.5 Wait | Kf7 |
| 17 | Re1 | 2.4 Rook to the line beside Black | Kg7 |
| 18 | Kg5 | 2.3 Opposition | Kf7 |
| 19 | Re2 | 2.5 Wait | Kg7 |
| 20 | Rf2 | 2.4 Rook to the line beside Black | Kh7 |
| 21 | Kh5 | 2.3 Opposition | Kg7 |
| 22 | Rf1 | 2.5 Wait | Kh7 |
| 23 | Rg1 | 2.4 Rook to the line beside Black | Kh8 |
| 24 | Kg6 | 2.2 Corner | Kg8 |
| 25 | Rf1 | 2.4 Rook to the line beside Black | Kh8 |
| 26 | Rf8# | 2.1 Mate |  |

**A longest game, 39 White moves**

White king A1, White rook D1, Black king C2.

[FEN "8/8/8/8/8/8/2k5/K2R4 w - - 0 1"].

At move 9 the kings already stand in opposition with the rook behind our king,
so 1.2 sends the move to phase two. It is a file push with push corner h8.

| Move | White | Rule | Black |
| --- | --- | --- | --- |
| 1 | Rf1 | 1.3c King off the edge | Kb3 |
| 2 | Kb1 | 1.3b King off the edge | Kc3 |
| 3 | Rf8 | 1.3d King off the edge | Kb3 |
| 4 | Ra8 | 1.3c King off the edge | Kc3 |
| 5 | Rb8 | 1.3c King off the edge | Kd4 |
| 6 | Kb2 | 1.3a King off the edge | Kd5 |
| 7 | Ra8 | 1.6 Prepare the rook move | Kc5 |
| 8 | Ra1 | 1.5 Rook behind the king | Kb4 |
| 9 | Ra2 | 1.2 Start the push, then 2.5 Wait | Kc4 |
| 10 | Kc2 | 2.3 Opposition | Kb4 |
| 11 | Ra1 | 2.5 Wait | Kb5 |
| 12 | Kb3 | 2.3 Opposition | Kc5 |
| 13 | Kc3 | 2.3 Opposition | Kb5 |
| 14 | Ra2 | 2.5 Wait | Kb6 |
| 15 | Kb4 | 2.3 Opposition | Kc6 |
| 16 | Kc4 | 2.3 Opposition | Kb6 |
| 17 | Ra1 | 2.5 Wait | Kb7 |
| 18 | Kb5 | 2.3 Opposition | Kc7 |
| 19 | Kc5 | 2.3 Opposition | Kb7 |
| 20 | Ra2 | 2.5 Wait | Kc7 |
| 21 | Rb2 | 2.4 Rook to the line beside Black | Kd7 |
| 22 | Kd5 | 2.3 Opposition | Kc7 |
| 23 | Rb1 | 2.5 Wait | Kd7 |
| 24 | Rc1 | 2.4 Rook to the line beside Black | Ke7 |
| 25 | Ke5 | 2.3 Opposition | Kd7 |
| 26 | Rc2 | 2.5 Wait | Ke7 |
| 27 | Rd2 | 2.4 Rook to the line beside Black | Kf7 |
| 28 | Kf5 | 2.3 Opposition | Ke7 |
| 29 | Rd1 | 2.5 Wait | Kf7 |
| 30 | Re1 | 2.4 Rook to the line beside Black | Kg7 |
| 31 | Kg5 | 2.3 Opposition | Kf7 |
| 32 | Re2 | 2.5 Wait | Kg7 |
| 33 | Rf2 | 2.4 Rook to the line beside Black | Kh7 |
| 34 | Kh5 | 2.3 Opposition | Kg7 |
| 35 | Rf1 | 2.5 Wait | Kh7 |
| 36 | Rg1 | 2.4 Rook to the line beside Black | Kh8 |
| 37 | Kg6 | 2.2 Corner | Kg8 |
| 38 | Rf1 | 2.4 Rook to the line beside Black | Kh8 |
| 39 | Rf8# | 2.1 Mate |  |

[Both games and two shorter ones as PGN](../../decisions/evidence/krk-king-pursuit-all-starts/games.pgn)

### The rules in detail, with examples

Each position gives the applicable rule, its FEN and every permitted move.

**Example — 1.1: mate**

White king E6, White rook A1, Black king E8.

[FEN "4k3/8/4K3/8/8/8/8/R7 w - - 0 1"].

White plays **Ra8#**.

**Example — 1.2: start the push**

White king C3, White rook B2, Black king D5.

[FEN "8/8/8/3k4/8/2K5/1R6/8 w - - 0 1"].

White plays **Kd3**. The kings stand in opposition on file d, and the rook on
b2 is behind our king. This begins a file push with push corner h8.

**Example — 1.2: the push has already begun**

White king D5, White rook F3, Black king B5.

[FEN "8/8/8/1k1K4/8/5R2/8/8 w - - 0 1"].

The kings stand in opposition on rank 5, with the rook behind our king. This is
a rank push with push corner a8: in the board picture, left and right are
swapped. Phase two chooses the move: 2.4 plays **Rf4**, onto the rank directly
below Black's king.

**Example — 1.3a: king off the edge**

White king B1, White rook B8, Black king D4.

[FEN "1R6/8/8/8/3k4/8/8/1K6 w - - 0 1"].

White plays **Kb2** or **Kc2**.

**Example — 1.3b: out of the corner**

White king A1, White rook H5, Black king A3.

[FEN "8/8/8/7R/8/k7/8/K7 w - - 0 1"].

Our king cannot leave the edge: b2 is next to Black's king. White plays
**Kb1**.

**Example — 1.3c: rook beside Black's king**

White king B1, White rook H8, Black king C3.

[FEN "7R/8/8/8/8/2k5/8/1K6 w - - 0 1"].

Our king cannot leave the edge. The file next to Black's king on our king's side
is file b, and the rook needs rank 6 or higher. White plays **Rb8**.

**Example — 1.3d: rook far from Black's king**

White king B1, White rook H5, Black king B3.

[FEN "8/8/8/7R/8/1k6/8/1K6 w - - 0 1"].

Black's king is on our king's file, so files a and c both count, from rank 6
up. The rook on h5 reaches none of those squares. White plays **Rh8**, eleven
files plus ranks from Black's king.

**Example — 1.4: walk to Black**

White king E4, White rook F3, Black king B6.

[FEN "8/8/1k6/8/4K3/5R2/8/8 w - - 0 1"].

The rook is behind our king. White plays **Kd5**, a knight's move from Black's
king, and the rook stays behind our king.

**Example — 1.5: rook behind the king**

White king C3, White rook B8, Black king E6.

[FEN "1R6/8/4k3/8/8/2K5/8/8 w - - 0 1"].

White plays **Rb2**.

**Example — 1.6: prepare the rook move**

White king C3, White rook H8, Black king F6.

[FEN "7R/8/5k2/8/8/2K5/8/8 w - - 0 1"].

The rook cannot reach b2 in one move. White plays **Rb8**, onto file b, or
**Rh2**, onto rank 2.

**Example — 2.2: corner**

File push with push corner h8. White king H5, White rook G1, Black king H8.

[FEN "7k/8/8/7K/8/8/8/6R1 w - - 0 1"].

White plays **Kg6**.

**Example — 2.3: opposition**

File push with push corner h8. White king D3, White rook B1, Black king C6.

[FEN "8/8/2k5/8/8/3K4/8/1R6 w - - 0 1"].

White plays **Kc4**, moving diagonally up.

**Example — 2.4: rook to the line beside Black**

File push with push corner h8. White king D5, White rook B1, Black king D7.

[FEN "8/3k4/8/3K4/8/8/8/1R6 w - - 0 1"].

White plays **Rc1**.

**Example — 2.5: wait**

File push with push corner h8. White king D5, White rook B2, Black king C7.

[FEN "8/2k5/8/3K4/8/8/1R6/8 w - - 0 1"].

The rook is already on file b, directly to the left of Black's king, and our
king cannot take the opposition. White plays **Rb1** or **Rb3**.

**Example — 2.5: wait from the edge**

File push with push corner h8. White king B2, White rook A1, Black king B4.

[FEN "8/8/8/8/1k6/8/1K6/R7 w - - 0 1"].

The rook on a1 has no square below our king's rank. White plays **Ra2**, level
with our king. Here 1.2 has just sent the move to phase two.

### Verification and scope

All **175,168** legal White-to-move starting positions lead to mate. The
longest permitted game is **39 White moves**. Taking the longest permitted game
from each starting position gives a mean of **24.991939167 White moves**. The
check also excludes repetition.

The [checker](../../tools/checks/krk_king_pursuit_all_starts.py) follows every move
the rules permit and every legal Black reply. From the repository root, with
Python and `python-chess` installed:

```sh
python tools/checks/krk_king_pursuit_all_starts.py
```

It takes about a minute. A second program, written separately in Rust, gives
the same number of moves for every start.
