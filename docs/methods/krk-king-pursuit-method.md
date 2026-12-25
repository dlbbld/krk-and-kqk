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
Playing instructions. Its four points are the four phases.

1. Set up: the rook cuts Black's king off along an edge as soon as our king is in
   place for it. Until then, put the rook behind our king and bring our king
   towards Black's king.
2. Cage play: our king walks towards Black's king, and the rook makes the cage
   narrower.
3. Push: our king takes the opposition and the rook moves up beside Black's
   king, again and again. This leads to mate or back to cage play.
4. Rook in front: in some positions the rook cuts from beyond Black's king. Our
   king takes the opposition as long as he can. Then the rook goes back, and the
   push goes on.

## Definitions

### Squares and distances

**Edge.** The files a and h and the ranks 1 and 8.

**Corner.** The squares a1, a8, h1 and h8.

**Files plus ranks.** The difference in files between two squares plus the
difference in ranks. From b1 to d4 it is 2 + 3 = 5.

**Square guarded by our king.** A square next to our king, including diagonally.

**Square attacked by Black's king.** A square next to Black's king, including
diagonally.

**Opposition.** The kings share a rank or file with one square between them.

**Rook behind the king.** The rook stands on the other side of our king from
Black's king, both by files and by ranks. Black's king may stand on our king's
file or rank; the rook may not.

**Note:** With our king on d4 and Black's king on e6, the rook is behind our
king on any square of files a to c and ranks 1 to 3. With Black's king on d6,
files e to h also count.

### Picture and cage

**Board picture.** Black's king is driven to the right, towards file h, and then
up, towards h8. For another edge or corner, turn or mirror the board until the
position fits the description in the rule. There are eight pictures of every
position. Files, ranks, squares and directions in a rule are those of the
picture. A piece is above another when it stands on a higher rank, whatever its
file, and below it when it stands on a lower rank.

In phase one, a rule may be used in any picture that fits it. The move that
begins a later phase also fixes the picture. Keep it until a rule changes it.

**Note:** We name a picture after the edge and the corner of the real board that
become file h and h8. Take our king on a1, the rook on d1 and Black's king on
b3. The picture *file a, corner a8* swaps left and right: our king is on h1, the
rook on e1 and Black's king on g3. With Black's king on e2 instead, the picture
*rank 1, corner h1* turns the board on its side. Ranks 1, 2, 3 and 4 become
files h, g, f and e, and files a to h become ranks 1 to 8. Our king is on h1,
the rook on h4 and Black's king on g5.

**Cage.** The files from the rook's file to file h, when Black's king is to the
right of the rook's file. The rook's file counts: with the rook on file e it is
a four-file cage. A cage with fewer files is narrower. Our king may be inside
the cage too.

### King moves

**Not moving back.** Our king moves up, diagonally up to either side, or one
square to the right.

**Taking the opposition.** Our king moves, without moving back, to the square
two ranks directly below Black's king. If the parallel pursuit applies, he makes
that move instead.

**Parallel pursuit.** Our king keeps two files away from the rook. This applies
when he can move, without moving back, to the square two ranks directly below
Black's king and

- the rook is on file d, e or f, and Black's king is on the next file to the
  right;
- Black's king is exactly three ranks above our king, but not on rank 8 if the
  rook is on file f; and
- our king can move to the square two files to the right of the rook and two
  ranks below Black's king.

Our king moves to that square.

## How to follow the instructions

**Permitted moves.** A move is permitted unless Black's king can then capture
the rook, or Black is stalemated. The rules choose only among permitted moves:
words such as "nearest" and "as far as possible" compare permitted moves only.
When a rule moves the rook to a square of a file or rank, a rook that already
stands on that file or rank may move along it.

Each rule begins with a bold heading that describes its purpose. The headings
add no instruction. Rule numbers identify the phase and the rule within it:
**1.1** is the first rule of phase one.

Start with phase one. At every White move, check the rules of the current phase
in order and use the first one that supplies a move. If it supplies several
moves, or the same move in several pictures, any may be chosen. The instructions
guarantee that one of the rules supplies a move.

Stay in the current phase until a rule tells you to continue with another one.
The new phase begins after Black's reply, unless the rule says *now*.

An instruction marked (*) allows exactly one move when it applies. This applies
to positions reached by following the method and adds no check for the player.

## Playing instructions

### Phase one: set up

- **1.1 Mate.** * If a move mates, play it.
- **1.2 Escape along an existing cut.** * If both kings are on file h with our
  king below, and Black's king attacks the rook on file g while our king does
  not guard it, move the rook to g1. Continue with phase two.
- **1.3 Cut.** Move the rook to a square of the file directly to the left of
  Black's king. Use a picture in which
  - Black's king is on file e, f, g or h, and our king is at least two ranks
    below it, on the same file or the next file to the right; or
  - Black's king is on file f, and our king is on file h, below Black's king or
    on the same rank.

  Do not use a picture in which
  - Black's king is on an edge, but not on file h; or
  - the rook is already below Black's king on the file directly to the left of
    Black's king.

  If several of these moves are possible, in one picture or in different ones,
  choose the narrowest cage. Among the moves that give it, put the rook as far
  from Black's king as possible, counting files plus ranks. Then continue with
  phase two, or with phase four if the kings stand in opposition on file g and the
  rook moves along its rank to a square at least three ranks above Black's king.
- **1.4 Start the push.** Unless Black's king is in a corner:
  - * If our king can take the opposition, and the rook is to the left of the
    square two ranks directly below Black's king and on a lower rank than this
    square, do so. After the opposition continue with phase three; rule 3.2 is
    used for the first move there. After a parallel pursuit continue with phase
    two, and **tighten first** if the rook is on file e or f.
  - Otherwise, if our king is already in opposition below Black's king, and the
    rook is to the left of our king and on a lower rank, the push has begun:
    proceed to phase three *now* and choose this move there. Rule 3.2 is not used.
- **1.5 King off the edge.** If our king is on the edge, use the first of these
  that supplies a move. Count files plus ranks for "near" and "far".
  - **a.** * Move our king to a square that is not on the edge, as near to
    Black's king as possible.
  - **b.** If our king is in a corner, move him out of the corner along the edge,
    as near to Black's king as possible.
  - **c.** If our king is in a corner, the rook is one rank below Black's king
    in the picture for d, and d supplies a move, use d instead. Otherwise take a
    picture with our king on rank 1; in a corner, either edge may be rank 1.
    Move the rook to a square of the file next to Black's king's file, on our
    king's side, at least three ranks above Black's king. If Black's king is on
    our king's file, the file on either side will do. Compare all these squares
    and put the rook as far from Black's king as possible.
  - **d. Nearest safe cage.** * If Black's king is on file g, but not on g1 or g8,
    and attacks the rook on file h, and our king is on file f, g or h at least
    three ranks below Black's king, move the rook along its rank to file e.
    Continue with phase two and **tighten first**.
  - **e. Five-file cage.** * If Black's king is on e4, e5 or e6, the rook is on
    file d one rank below Black's king, and our king is on f1 or g1, move the
    rook to d8. Continue with phase two.
  - **f.** Move the rook as far from Black's king as possible.
- **1.6 Walk to Black.** If the rook is behind our king and our king can move so
  that it stays behind him, play one of these king moves. Choose one that ends
  nearest to a square a knight's move from Black's king, counting files plus
  ranks.
- **1.7 Rook behind the king.** If the rook can move to a square diagonally next
  to our king where it stands behind him, do so.
- **1.8 Prepare the rook move.** Move the rook to any square of the file next to
  our king's file, or of the rank next to our king's rank, on the side away from
  Black's king. If Black's king is on our king's file, the file on either side
  will do; the same holds for ranks.

### Phase two: cage play

If the rule that began this phase says **tighten first**, use rules 2.2 and 2.9
throughout the phase and leave out rule 2.3. Otherwise use rule 2.3 and leave out
rules 2.2 and 2.9. A parallel pursuit by rule 2.4 begins this phase again, with or
without **tighten first**.

- **2.1 Mate.** * If a move mates, play it.
- **2.2 Tighten first.** * Move the rook along its rank to the right, as far as
  possible while
  - it goes no farther than the file directly to the left of Black's king; and
  - our king is then to the right of the rook's file, or on g1 with the rook on
    file g.

  Leave this rule out if Black's king is on h8 and the rook on file f.
- **2.3 Choose the side.** If our king is on file h and the rook on file e, use
  the first of these that supplies a move. If Black's king is below our king,
  swap top and bottom in the picture before b, c or d, and keep it so.
  - **a.** If Black's king attacks the rook or is on our king's rank, move the
    rook along file e as far from Black's king as possible.
  - **b.** * If Black's king is on file g or h, move the rook along its rank to
    the file directly to the left of Black's king.
  - **c.** * If our king is on h1 or h2 and Black's king is exactly one rank
    above our king, move our king one square up.
  - **d.** * Move our king to file g, to the highest square that is at least two
    ranks below Black's king.
- **2.4 Start the push.** Use rule 1.4, in any picture. Rule 3.2 is not used
  afterwards.
- **2.5 Tighten the five-file cage.** * If the rook is on file d, and either
  Black's king is on file f or our king is on file g, move the rook along its rank
  to the right, as far as possible while
  - it goes no farther than the file directly to the left of Black's king; and
  - our king is then to the right of the rook's file.
- **2.6 Corner.** * If Black's king is on h8, move our king to g6 if he can.
- **2.7 Rook closer.** * If the rook is not on the file directly to the left of
  Black's king, move it along its rank to that file. Our king must be to the
  right of that file. If that file is file g, he may also be on g1; and he may be
  on file g below the rook if the rook comes from file f and is above Black's
  king.
- **2.8 Rook out of reach.** * If Black's king attacks the rook and our king does
  not guard it, move the rook down its file as far as it goes. If that move is not
  possible or not permitted, move it up its file as far as it goes.
- **2.9 Return on the cut.** * If both kings are on file h and the rook is on
  file g above Black's king, move the rook to g1, unless our king is on h1.
- **2.10 King walk.** * Only if Black's king is on rank 3 or higher. The target is
  the square two files to the right of the rook and two ranks below Black's king.
  With the rook on file g the target is on file h. With the rook on file d, and
  Black's king on file g or h at least two ranks above or below the rook, the
  target is on file g. Move our king nearer to the target, but not to a lower
  rank. Choose the square nearest to the target, counting files plus ranks.
- **2.11 Wait.** If the rook is below our king's rank, move it one square along
  its file to a square that is still below our king's rank. If there is no such
  square, move it one square up. If the rook is not below our king's rank, move
  it along its file as rule 2.8 says, attacked or not.

### Phase three: push

- **3.1 Mate.** * If a move mates, play it.
- **3.2 New cut.** * Only for the first White move after our king's move by rule
  1.4 in phase one. Use rule 1.3, in any picture. If it supplies no move, look
  again at the picture of the push: if our king is on file c and Black's king on
  file b, move the rook along its rank to file d, swap left and right in the
  picture and continue with phase two.
- **3.3 Corner.** * If Black's king is on h8, move our king to g6 if he can.
- **3.4 Opposition.** * If our king can take the opposition, do so. After a
  parallel pursuit continue with phase two, and **tighten first** if the rook is
  on file e or f.
- **3.5 Rook to the file beside Black.** * If the rook is not on the file
  directly to the left of Black's king, move it along its rank to that file.
- **3.6 Wait.** Move the rook one square along its file to a square below our
  king's rank. If there is no such square, move it one square up.

### Phase four: rook in front

- **4.1 Mate.** * If a move mates, play it.
- **4.2 Opposition.** * If the rook is above Black's king, and our king can move,
  without moving back, to the square two ranks directly below Black's king, do so.
  The parallel pursuit is not used here.
- **4.3 Rook back.** * If the rook is above Black's king, move it to f1.
- **4.4 March.** * If Black's king is at least four ranks above our king, move our
  king one square up.
- **4.5 Push.** Use the first of rules 3.3 to 3.6 that supplies a move, and stay
  in phase four. After a parallel pursuit continue with phase two, and **tighten
  first** if the rook is on file e or f. In two cases there is a second choice:
  - when rule 3.3 supplies Kg6, our king may instead take the opposition on h6;
  - when rule 3.4 supplies a move while both kings are on file h and the rook is
    on file f, the rook may instead move along its rank to file g.

## Explanations

The positions below show how the rules work together. Each table gives every
White move with its rule and Black's reply. The moves in the tables and after
"White plays" are those on the real board, not in the picture.

### Phase one: set up

This phase takes at most 14 White moves, counting the move that ends it.

Apart from mate and the escape by rule 1.2, look for a cut first (1.3). The rook
closes the file next to Black's king, and both kings are inside the cage.
Black's king cannot leave it as long as the rook keeps the file closed. Rules
1.2, 1.5d and 1.5e save an attacked rook and leave Black's king in a cage.

If no cut is possible, rule 1.4 starts the push from the opposition, with the
rook behind our king. The other rules prepare the cut or the push. With our king
on the edge there is usually no square behind him for the rook, so 1.5 brings
him off the edge. Rule 1.7 puts the rook behind our king, 1.8 prepares this, and
1.6 brings our king to Black's king while the rook stays behind.

Rule 1.4 starts no push while Black's king is in a corner; the set-up rules
continue meanwhile.

### Phase two: cage play

After the move that begins this phase, mate takes at most 21 more White
moves.

The rook stays on its file when it is attacked (2.3a, 2.8), when it returns to
our king's end (2.9) and when it waits (2.11). So the cage stays closed. The
rook makes the cage narrower only when this does not shut our king out (2.2,
2.3b, 2.5, 2.7). Just before mate it goes back one file (2.7, or 3.5 in the
push): with our king on g6 and Black's king on g8, it moves from file g to file
f. Black's king must go to h8, and Rf8 mates.

Our king walks to a square two ranks below Black's king, usually two files from
the rook (2.10). From there he guards squares below Black's king.

With our king on file h in a four-file cage, Black's king can still be driven up
or down, unless the phase began with **tighten first**. Rule 2.3 decides it once
the rook is not attacked and the kings stand on different ranks. The picture is
mirrored if necessary, so that Black's king is above our king. If Black's king
is on file g or h, the rook closes the file next to it if it can. Otherwise our
king goes to file g, or first one square up file h (2.3c).

### Phase three: push

After the move that begins this phase, mate takes at most 27 more White
moves.

Our king follows Black's king into the opposition (3.4), and the rook moves
along its rank to the file beside Black's king (3.5). When neither is possible,
the rook waits (3.6). When Black's king reaches h8, 3.3 brings our king to g6, a
knight's move away, if he can reach that square. Only at the first move after
rule 1.4 does a new cut come first (3.2).

### Phase four: rook in front

After the move that begins this phase, mate takes at most 16 more White
moves.

At the beginning the rook stands above Black's king and closes the file next to
it. Our king takes the opposition again and again (4.2). When he cannot, the
rook goes back to rank 1 (4.3), and the push goes on from there (4.4, 4.5).

### Complete games

**Cut at once, 13 White moves**

White king A1, White rook D1, Black king B3.

[FEN "8/8/8/8/8/1k6/8/K2R4 w - - 0 1"].

The cut fixes the picture file a, corner a8. Black defends as long as possible.

| Move | White | Rule | Black |
| --- | --- | --- | --- |
| 1 | Rc1 | 1.3 Cut | Ka4 |
| 2 | Ka2 | 2.4 Start the push | Kb4 |
| 3 | Rc2 | 3.6 Wait | Ka5 |
| 4 | Ka3 | 3.4 Opposition | Kb5 |
| 5 | Rc1 | 3.6 Wait | Ka6 |
| 6 | Ka4 | 3.4 Opposition | Kb6 |
| 7 | Rc2 | 3.6 Wait | Ka7 |
| 8 | Ka5 | 3.4 Opposition | Kb7 |
| 9 | Rc1 | 3.6 Wait | Ka7 |
| 10 | Rb1 | 3.5 Rook to the file beside Black | Ka8 |
| 11 | Kb6 | 3.3 Corner | Kb8 |
| 12 | Rc1 | 3.5 Rook to the file beside Black | Ka8 |
| 13 | Rc8# | 3.1 Mate |  |

**Choosing the side, 18 White moves**

White king A1, White rook D1, Black king C2.

[FEN "8/8/8/8/8/8/2k5/K2R4 w - - 0 1"].

The cut on rank 4 fixes the picture rank 1, corner h1. With 3.Kb1 and 4.Kc1 our
king follows along rank 1. Then 5.Kb2 chooses the side, and Black's king is driven
towards h1. Black defends as long as possible.

| Move | White | Rule | Black |
| --- | --- | --- | --- |
| 1 | Rh1 | 1.5c King off the edge | Kc3 |
| 2 | Rh4 | 1.3 Cut | Kb3 |
| 3 | Kb1 | 2.3c Choose the side | Kc3 |
| 4 | Kc1 | 2.3c Choose the side | Kd3 |
| 5 | Kb2 | 2.3d Choose the side | Ke3 |
| 6 | Kc2 | 2.10 King walk | Kf3 |
| 7 | Kd2 | 2.10 King walk | Kf2 |
| 8 | Rh3 | 2.7 Rook closer | Kg2 |
| 9 | Ra3 | 2.8 Rook out of reach | Kf2 |
| 10 | Rb3 | 2.4 Start the push, then 3.6 Wait | Kf1 |
| 11 | Kd1 | 3.4 Opposition | Kf2 |
| 12 | Ra3 | 3.6 Wait | Kg1 |
| 13 | Ke1 | 3.4 Opposition | Kg2 |
| 14 | Rb3 | 3.6 Wait | Kg1 |
| 15 | Rb2 | 3.5 Rook to the file beside Black | Kh1 |
| 16 | Kf2 | 3.3 Corner | Kh2 |
| 17 | Rb3 | 3.5 Rook to the file beside Black | Kh1 |
| 18 | Rh3# | 3.1 Mate |  |

**Seventeen moves by seventeen instructions**

White king H1, White rook E3, Black king D4.

[FEN "8/8/8/8/3k4/4R3/8/7K w - - 0 1"].

The cut with 6.Rd1 fixes the picture file h, corner h8, so picture and board are
the same. After the parallel pursuit with 13.Kh5 the game returns to phase two.
Black does not always choose the longest defence.

| Move | White | Rule | Black |
| --- | --- | --- | --- |
| 1 | Re8 | 1.5c King off the edge | Kc4 |
| 2 | Kg2 | 1.5a King off the edge | Kd3 |
| 3 | Rh8 | 1.8 Prepare the rook move | Kd4 |
| 4 | Rh1 | 1.7 Rook behind the king | Ke4 |
| 5 | Kf2 | 1.6 Walk to Black | Ke5 |
| 6 | Rd1 | 1.3 Cut | Kf6 |
| 7 | Re1 | 2.5 Tighten the five-file cage | Kg6 |
| 8 | Kg3 | 2.10 King walk | Kf5 |
| 9 | Re2 | 2.11 Wait | Kg6 |
| 10 | Kg4 | 2.4 Start the push | Kf6 |
| 11 | Re1 | 3.6 Wait | Kg6 |
| 12 | Rf1 | 3.5 Rook to the file beside Black | Kg7 |
| 13 | Kh5 | 3.4 Opposition, parallel pursuit | Kh7 |
| 14 | Rg1 | 2.2 Tighten first | Kh8 |
| 15 | Kg6 | 2.6 Corner | Kg8 |
| 16 | Rf1 | 2.7 Rook closer | Kh8 |
| 17 | Rf8# | 2.1 Mate |  |

**A longest game, 30 White moves**

White king A1, White rook D2, Black king C3.

[FEN "8/8/8/8/8/2k5/3R4/K7 w - - 0 1"].

Black's king escapes to the centre before a cut is possible. The push begins with
8.Kc5 in the picture rank 8, corner h8.

| Move | White | Rule | Black |
| --- | --- | --- | --- |
| 1 | Rh2 | 1.5c King off the edge | Kd4 |
| 2 | Kb2 | 1.5a King off the edge | Kd5 |
| 3 | Rh1 | 1.8 Prepare the rook move | Ke4 |
| 4 | Ra1 | 1.7 Rook behind the king | Kd4 |
| 5 | Kb3 | 1.6 Walk to Black | Kd5 |
| 6 | Kb4 | 1.6 Walk to Black | Kd6 |
| 7 | Kc4 | 1.6 Walk to Black | Ke5 |
| 8 | Kc5 | 1.4 Start the push | Kf4 |
| 9 | Kd4 | 3.4 Opposition | Kg3 |
| 10 | Ke3 | 3.4 Opposition | Kg2 |
| 11 | Rb1 | 3.6 Wait | Kg3 |
| 12 | Rb2 | 3.5 Rook to the file beside Black | Kg4 |
| 13 | Ke4 | 3.4 Opposition | Kg3 |
| 14 | Ra2 | 3.6 Wait | Kg4 |
| 15 | Ra3 | 3.5 Rook to the file beside Black | Kg5 |
| 16 | Ke5 | 3.4 Opposition | Kg4 |
| 17 | Rb3 | 3.6 Wait | Kg5 |
| 18 | Rb4 | 3.5 Rook to the file beside Black | Kg6 |
| 19 | Ke6 | 3.4 Opposition | Kg5 |
| 20 | Ra4 | 3.6 Wait | Kg6 |
| 21 | Ra5 | 3.5 Rook to the file beside Black | Kg7 |
| 22 | Ke7 | 3.4 Opposition | Kg6 |
| 23 | Rb5 | 3.6 Wait | Kg7 |
| 24 | Rb6 | 3.5 Rook to the file beside Black | Kg8 |
| 25 | Ke8 | 3.4 Opposition | Kg7 |
| 26 | Ra6 | 3.6 Wait | Kg8 |
| 27 | Ra7 | 3.5 Rook to the file beside Black | Kh8 |
| 28 | Kf7 | 3.3 Corner | Kh7 |
| 29 | Ra6 | 3.5 Rook to the file beside Black | Kh8 |
| 30 | Rh6# | 3.1 Mate |  |

[These games and eleven more as PGN](../../decisions/evidence/krk-king-pursuit-rook-cuts/games.pgn)

### The rules in detail, with examples

Each position gives the applicable rule, its FEN and every move the rule allows.
In phases two to four the picture belongs to the position.

**Example — 1.1: mate**

White king E6, White rook A1, Black king E8.

[FEN "4k3/8/4K3/8/8/8/8/R7 w - - 0 1"].

White plays **Ra8#**.

**Example — 1.2: escape along an existing cut**

White king A1, White rook D2, Black king E1.

[FEN "8/8/8/8/8/8/3R4/K3k3 w - - 0 1"].

Both kings are on rank 1, and Black's king attacks the rook on rank 2. The rook
stays on its rank and goes to our king's end: White plays **Ra2**. Continue with
phase two in the picture rank 1, corner h1.

**Example — 1.3: cut**

White king A1, White rook D1, Black king B3.

[FEN "8/8/8/8/8/1k6/8/K2R4 w - - 0 1"].

In the picture file a, corner a8, Black's king is on file g and our king on file
h, two ranks below. The rook goes to file f. White plays **Rc1**.

**Example — 1.3: the narrowest cage and the farthest square**

White king A1, White rook H1, Black king C3.

[FEN "8/8/8/8/8/2k5/8/K6R w - - 0 1"].

The rook can cut on file d or on rank 4: d1 and h4 each give a four-file cage.
From h4 the rook is farther from Black's king. White plays **Rh4** and continues
in the picture rank 1, corner h1.

**Example — 1.3: the rook already stands on the file**

White king A1, White rook B8, Black king A4.

[FEN "1R6/8/8/8/k7/8/8/K7 w - - 0 1"].

In the picture file a, corner a8, the rook is on file g above Black's king. It
moves along this file. Both b1 and b7 are four files plus ranks from Black's
king. White plays **Rb1** or **Rb7**.

**Example — 1.3: cut with the rook in front**

White king B1, White rook F8, Black king B3.

[FEN "5R2/8/8/8/8/1k6/8/1K6 w - - 0 1"].

The kings stand in opposition on file b. In the picture file a, corner a8, the
rook moves along rank 8, five ranks above Black's king. White plays **Rc8** and
continues with phase four.

**Example — 1.4: start the push**

White king B1, White rook A1, Black king C4.

[FEN "8/8/8/8/2k5/8/8/RK6 w - - 0 1"].

White plays **Kc2**. The kings stand in opposition on file c, and the rook is
behind our king. The push begins in the picture file h, corner h8. If Black
replies Kb4 or Kb5, rule 3.2 plays Rd1.

**Example — 1.4: parallel pursuit**

White king E4, White rook D2, Black king E7.

[FEN "8/4k3/8/8/4K3/8/3R4/8 w - - 0 1"].

Our king could take the opposition on e5, with the rook behind him. But the rook
is on file d, and Black's king is on file e, three ranks above our king. So our
king keeps two files from the rook. White plays **Kf5**. Continue with phase two
in the picture file h, corner h8, without tightening first.

**Example — 1.4: the push has already begun**

White king E2, White rook D1, Black king E4.

[FEN "8/8/8/8/4k3/8/4K3/3R4 w - - 0 1"].

The kings stand in opposition on file e, and the rook on d1 is behind our king.
Phase three chooses the move: 3.6 plays **Rd2**, level with our king.

**Example — 1.5a: king off the edge**

White king B1, White rook B8, Black king D4.

[FEN "1R6/8/8/8/3k4/8/8/1K6 w - - 0 1"].

The square c2 is nearer to Black's king than b2. White plays **Kc2**.

**Example — 1.5a: no cut across an edge**

White king B1, White rook C4, Black king A3.

[FEN "8/8/8/8/2R5/k7/8/1K6 w - - 0 1"].

Black's king is on file a. Rule 1.3 may therefore only use pictures in which
file a becomes file h, and there our king is on file g. White plays **Kc2**.
Black's only reply is Ka2, and Ra4 mates.

**Example — 1.5b: out of the corner**

White king A1, White rook A4, Black king C3.

[FEN "8/8/8/8/R7/2k5/8/K7 w - - 0 1"].

Our king cannot leave the edge: b2 is next to Black's king. White plays **Ka2**
or **Kb1**.

**Example — 1.5c: rook to the file beside Black's king**

White king A1, White rook D1, Black king C2.

[FEN "8/8/8/8/8/8/2k5/K2R4 w - - 0 1"].

No king move is permitted: after Ka2 Black's king captures the rook. With file a
as rank 1 of the picture, the rook moves along rank 1 of the board to a square
at least three files beyond Black's king. White plays **Rh1**, the farthest of
these squares.

**Example — 1.5d: nearest safe cage**

White king A1, White rook G1, Black king F2.

[FEN "8/8/8/8/8/8/5k2/K5R1 w - - 0 1"].

Black's king attacks the rook. In the picture rank 1, corner h1, the rook leaves
file h for file e. White plays **Rg4**. Continue with phase two and tighten
first.

**Example — 1.5d: nearest safe cage from the corner**

White king A1, White rook D1, Black king E2.

[FEN "8/8/8/8/8/8/4k3/K2R4 w - - 0 1"].

Our king is in a corner, and in the picture rank 1, corner h1, the rook is one
rank below Black's king. So d comes before c. White plays **Rd4**. Continue with
phase two and tighten first.

**Example — 1.5e: five-file cage**

White king B1, White rook E3, Black king D4.

[FEN "8/8/8/8/3k4/4R3/8/1K6 w - - 0 1"].

In the picture file a, corner a8, Black's king is on e4, the rook on d3 and our
king on g1. White plays **Re8**. File e of the board, which is file d of the
picture, stays closed.

**Example — 1.5f: rook far from Black's king**

White king C1, White rook H3, Black king G4.

[FEN "8/8/8/8/6k1/7R/8/2K5 w - - 0 1"].

White plays **Ra3**, seven files plus ranks from Black's king.

**Example — 1.6: walk to Black**

White king E4, White rook F3, Black king B6.

[FEN "8/8/1k6/8/4K3/5R2/8/8 w - - 0 1"].

The rook is behind our king. White plays **Kd5**, a knight's move from Black's
king, and the rook stays behind our king.

**Example — 1.7: rook behind the king**

White king C3, White rook B8, Black king E6.

[FEN "1R6/8/4k3/8/8/2K5/8/8 w - - 0 1"].

White plays **Rb2**.

**Example — 1.8: prepare the rook move**

White king C3, White rook H8, Black king F6.

[FEN "7R/8/5k2/8/8/2K5/8/8 w - - 0 1"].

The rook cannot reach b2 in one move. White plays **Rb8**, onto file b, or
**Rh2**, onto rank 2.

**Example — 2.1: mate**

Picture file h, corner h8. White king H6, White rook F6, Black king H8.

[FEN "7k/8/5R1K/8/8/8/8/8 w - - 0 1"].

White plays **Rf8#**.

**Example — 2.2: tighten first**

Picture rank 1, corner h1, tighten first. White king A1, White rook A4, Black
king D2.

[FEN "8/8/8/8/R7/8/3k4/K7 w - - 0 1"].

White plays **Ra3**, onto the rank next to Black's king.

**Example — 2.3a: choose the side, rook far away**

Picture file h, corner h8. White king H3, White rook E4, Black king F5.

[FEN "8/8/8/5k2/4R3/7K/8/8 w - - 0 1"].

Black's king attacks the rook. White plays **Re1**, the square of file e
farthest from Black's king.

**Example — 2.3b: choose the side, cut closer**

Picture file h, corner h8. White king H3, White rook E2, Black king G8.

[FEN "6k1/8/8/8/8/7K/4R3/8 w - - 0 1"].

White plays **Rf2**.

**Example — 2.3c: choose the side, wait on the edge**

Picture rank 1, corner h1. White king A1, White rook H4, Black king B3.

[FEN "8/8/8/8/7R/1k6/8/K7 w - - 0 1"].

In the picture our king is on h1, and Black's king is one rank above him. White
plays **Kb1**.

**Example — 2.3d: choose the side**

Picture rank 1, corner h1. White king C1, White rook H4, Black king D3.

[FEN "8/8/8/8/7R/3k4/8/2K5 w - - 0 1"].

In the picture Black's king is above our king. White plays **Kb2**, and Black's
king is driven towards h1.

**Example — 2.3d: choose the other side**

Picture rank 1, corner h1. White king C1, White rook H4, Black king B3.

[FEN "8/8/8/8/7R/1k6/8/2K5 w - - 0 1"].

In the picture Black's king is below our king. With top and bottom swapped, the
picture is rank 1, corner a1. White plays **Kd2**, and Black's king is driven
towards a1.

**Example — 2.4: start the push**

Picture file a, corner a8. White king A1, White rook C1, Black king A4.

[FEN "8/8/8/8/k7/8/8/K1R5 w - - 0 1"].

White plays **Ka2**. The kings stand in opposition on file a, and the rook is
behind our king. Continue with phase three.

**Example — 2.4: the push has already begun**

Picture rank 1, corner h1. White king B1, White rook A2, Black king D1.

[FEN "8/8/8/8/8/8/R7/1K1k4 w - - 0 1"].

The kings stand in opposition on rank 1, and the rook is behind our king. Phase
three chooses the move: 3.6 plays **Rb2**, level with our king in the picture.

**Example — 2.4: parallel pursuit**

Picture rank 1, corner h1, tighten first. White king B1, White rook A3, Black
king E2.

[FEN "8/8/8/8/8/R7/4k3/1K6 w - - 0 1"].

Our king could take the opposition on c2. But in the picture the rook is on file
f, and Black's king is on file g, three ranks above our king. White plays
**Kc1**, two ranks from the rook. Phase two begins again, and White tightens
first.

**Example — 2.5: tighten the five-file cage**

Picture file a, corner a8. White king C1, White rook E8, Black king C3.

[FEN "4R3/8/8/8/8/2k5/8/2K5 w - - 0 1"].

In the picture the rook is on file d and Black's king on file f. White plays
**Rd8**.

**Example — 2.6: corner**

Picture file h, corner h8. White king G5, White rook F2, Black king H8.

[FEN "7k/8/8/6K1/8/8/5R2/8 w - - 0 1"].

White plays **Kg6**.

**Example — 2.7: rook closer**

Picture rank 1, corner h1. White king B2, White rook H4, Black king D2.

[FEN "8/8/8/8/7R/8/1K1k4/8 w - - 0 1"].

White plays **Rh3**, onto the rank next to Black's king. Our king stays inside
the cage.

**Example — 2.7: rook closer on our king's rank**

Picture rank 1, corner h1. White king B2, White rook H3, Black king D1.

[FEN "8/8/8/8/8/7R/1K6/3k4 w - - 0 1"].

In the picture our king is on g2, and the rook comes from file f above Black's
king. White plays **Rh2**.

**Example — 2.8: rook out of reach**

Picture file a, corner a8. White king C4, White rook E8, Black king D7.

[FEN "4R3/3k4/8/8/2K5/8/8/8 w - - 0 1"].

Black's king attacks the rook. White plays **Re1**, down file e as far as the
rook can go.

**Example — 2.8: rook out of reach along rank 2**

Picture rank 1, corner h1. White king D1, White rook H2, Black king G1.

[FEN "8/8/8/8/8/8/7R/3K2k1 w - - 0 1"].

White plays **Ra2**. In the picture this is down file g to g1.

**Example — 2.9: return on the cut**

Picture rank 1, corner h1, tighten first. White king C1, White rook H2, Black
king F1.

[FEN "8/8/8/8/8/8/7R/2K2k2 w - - 0 1"].

In the picture both kings are on file h, and the rook is on file g above Black's
king. White plays **Ra2**.

**Example — 2.10: king walk**

Picture file a, corner a8. White king C1, White rook E8, Black king D4.

[FEN "4R3/8/8/8/3k4/8/8/2K5 w - - 0 1"].

In the picture our king is on f1, the rook on d8 and Black's king on e4. The
target is f2. White plays **Kc2**.

**Example — 2.10: king walk along rank 1**

Picture rank 1, corner h1, tighten first. White king B1, White rook H3, Black
king E2.

[FEN "8/8/8/8/8/7R/4k3/1K6 w - - 0 1"].

In the picture the rook is on f8 and Black's king on g5. The target is h3. White
plays **Kc1**.

**Example — 2.11: wait**

Picture rank 1, corner h1, tighten first. White king C2, White rook A4, Black
king E3.

[FEN "8/8/8/8/R7/4k3/2K5/8 w - - 0 1"].

In the picture our king is on g3, and the rook on e1 is below our king's rank.
White plays **Rb4**, one square up in the picture.

**Example — 2.11: wait at the other end**

Picture rank 1, corner h1, tighten first. White king A1, White rook A3, Black
king C2.

[FEN "8/8/8/8/8/R7/2k5/K7 w - - 0 1"].

In the picture the kings are on h1 and g3, and the rook on f1 is not below our
king's rank. It moves up its file as far as it goes. White plays **Rh3**.

**Example — 3.1: mate**

Picture file h, corner h8. White king G6, White rook E1, Black king G8.

[FEN "6k1/8/6K1/8/8/8/8/4R3 w - - 0 1"].

White plays **Re8#**.

**Example — 3.2: new cut**

Picture file h, corner h8, first move after 1.4. White king F3, White rook C2,
Black king E5.

[FEN "8/8/8/4k3/8/5K2/2R5/8 w - - 0 1"].

Rule 1.3 supplies a cut in this picture. White plays **Rd2** and continues with
phase two.

**Example — 3.2: new cut beyond both kings**

Picture file h, corner h8, first move after 1.4. White king C2, White rook A1,
Black king B4.

[FEN "8/8/8/8/1k6/8/2K5/R7 w - - 0 1"].

Rule 1.3 supplies no move. Our king is on file c and Black's king on file b.
White plays **Rd1**, and both kings are inside the new cage. The picture becomes
file a, corner a8. Continue with phase two.

**Example — 3.3: corner**

Picture file h, corner h8. White king H5, White rook G1, Black king H8.

[FEN "7k/8/8/7K/8/8/8/6R1 w - - 0 1"].

White plays **Kg6**.

**Example — 3.4: opposition**

Picture file h, corner h8. White king D3, White rook B1, Black king C6.

[FEN "8/8/2k5/8/8/3K4/8/1R6 w - - 0 1"].

White plays **Kc4**, moving diagonally up.

**Example — 3.4: parallel pursuit**

Picture file h, corner h8. White king E4, White rook D3, Black king E7.

[FEN "8/4k3/8/8/4K3/3R4/8/8 w - - 0 1"].

The square e5 would give the opposition. The rook is on file d, and Black's king
is on file e, three ranks above our king. White plays **Kf5** and continues with
phase two, without tightening first.

**Example — 3.5: rook to the file beside Black**

Picture file h, corner h8. White king D5, White rook B1, Black king D7.

[FEN "8/3k4/8/3K4/8/8/8/1R6 w - - 0 1"].

White plays **Rc1**.

**Example — 3.6: wait**

Picture file h, corner h8. White king D5, White rook B2, Black king C7.

[FEN "8/2k5/8/3K4/8/8/1R6/8 w - - 0 1"].

The rook is already on file b, directly to the left of Black's king, and our
king cannot take the opposition. White plays **Rb1** or **Rb3**.

**Example — 3.6: wait from the edge**

Picture file a, corner a8. White king A2, White rook C1, Black king B4.

[FEN "8/8/8/8/1k6/8/K7/2R5 w - - 0 1"].

The rook on c1 has no other square below our king's rank. White plays **Rc2**,
level with our king.

**Example — 4.1: mate**

Picture file a, corner a8. White king A6, White rook C2, Black king A8.

[FEN "k7/8/K7/8/8/8/2R5/8 w - - 0 1"].

White plays **Rc8#**.

**Example — 4.2: opposition**

Picture file a, corner a8. White king B1, White rook C8, Black king B4.

[FEN "2R5/8/8/8/1k6/8/8/1K6 w - - 0 1"].

White plays **Kb2**.

**Example — 4.3: rook back**

Picture file a, corner a8. White king B4, White rook C8, Black king B7.

[FEN "2R5/1k6/8/8/1K6/8/8/8 w - - 0 1"].

Black's king attacks the rook. Our king cannot take the opposition on b5,
because Black's king would then capture the rook. White plays **Rc1**.

**Example — 4.4: march**

Picture file a, corner a8. White king B4, White rook C1, Black king B8.

[FEN "1k6/8/8/8/1K6/8/8/2R5 w - - 0 1"].

Black's king is four ranks above our king. White plays **Kb5**.

**Example — 4.5: corner with two choices**

Picture file a, corner a8. White king B5, White rook C1, Black king A8.

[FEN "k7/8/8/1K6/8/8/8/2R5 w - - 0 1"].

Rule 3.3 plays **Kb6**. **Ka6** is allowed too, because it takes the opposition.

**Example — 4.5: opposition with two choices**

Picture file h, corner h8. White king H4, White rook F3, Black king H7.

[FEN "8/7k/8/8/7K/5R2/8/8 w - - 0 1"].

Rule 3.4 plays **Kh5**. Both kings are on file h and the rook on file f, so
**Rg3** is also allowed.

**Example — 4.5: wait on our king's edge**

Picture rank 1, corner h1. White king A1, White rook A2, Black king C1.

[FEN "8/8/8/8/8/8/R7/K1k5 w - - 0 1"].

In the picture our king is on h1 and the rook on g1, so the rook has no square
below our king. Rule 3.6 plays **Rb2**, one square up in the picture, where our
king guards the rook.

### Verification and scope

All **175,168** legal White-to-move starting positions lead to mate. The
longest permitted game is **30 White moves**. Taking the longest permitted game
from each starting position gives a mean of **19.031718122 White moves**. The
check also excludes threefold repetition.

The [checker](../../tools/checks/krk_king_pursuit_method.py) follows every move
the rules permit and every legal Black reply. From the repository root, with
Python and `python-chess` installed:

```sh
python tools/checks/krk_king_pursuit_method.py
```

It takes less than a minute.
