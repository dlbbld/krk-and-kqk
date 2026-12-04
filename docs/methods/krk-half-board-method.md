# The KRK half-board method

We play White's king and rook against Black's king, with White to move
in any legal position without castling rights.

The KRK half-board method gives concrete instructions for choosing White's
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

1. Build a half cage.
2. Shrink it until mate.

## Definitions

### Distances and squares

**Opposition.** The kings share a rank or file with one square between them.

**Square guarded by our king.** A square next to our king, including
diagonally.

**Square attacked by Black's king.** A square next to Black's king, including
diagonally.

**Inward.** Away from the specified board edge or edges, towards the board's
interior.

### Half cages

**Rank cage.** A rank cage exists when the kings are on opposite sides of
the rook's rank. It consists of all ranks from the rook's rank to the edge
rank on Black's king's side (rank 1 or 8), including both.

**File cage.** A file cage exists when the kings are on opposite sides of
the rook's file. It consists of all files from the rook's file to the edge
file on Black's king's side (the a-file or h-file), including both.

**Half cage.** A rank cage or a file cage.

**Depth.** The number of ranks in a rank cage or files in a file cage.
A smaller half cage has a smaller depth.

**Tightening.** Reducing the depth of a half cage.

### King approach

**King approach square.** For rank play, this square is defined only when
Black's king is on a rank immediately next to the rook's rank. Locate it in
two steps.

1. Find the square on Black's king's file, on the rank immediately next to
   the rook's rank on the opposite side from Black's king.
2. From that square, count one square along the same rank towards
   file h if Black's king is on files a-d, or towards file a if Black's king
   is on files e-h. This is the king approach square.

For file play, this square is defined only when Black's king is on a file
immediately next to the rook's file. Locate it in two steps.

1. Find the square on Black's king's rank, on the file immediately next to
   the rook's file on the opposite side from Black's king.
2. From that square, count one square along the same file towards
   rank 8 if Black's king is on ranks 1-4, or towards rank 1 if Black's king
   is on ranks 5-8. This is the king approach square.

**Note:** The king approach square is a knight's move from Black's king.

**Moving our king towards a square.** Step towards it along the shared rank or
file. If neither is shared, step diagonally, reducing both coordinate
differences.

## How to follow the instructions

A **manoeuvre** is a sequence of numbered White moves, with a Black reply
between successive moves. Perform its steps in order before resuming the
rule checks as instructed.

Each rule and each manoeuvre step begins with a bold heading that describes
its purpose. The headings add no instruction.

Rule numbers identify the phase and the rule within it: **1.1** is the first
rule of phase one. **R** and **F**, where present, identify rank and file play.
**0.1** and **0.2** are the rules of phase zero.
The numbered steps in 0.1, 0.2 and the trap-mate manoeuvres for 2.R5 and
2.F5 are the moves of a manoeuvre.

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

Start with phase 0. If its entry condition does not apply, go on to the next
phase. On each turn, concentrate on the rules of your current phase. Steps
can repeat, but the phases go forward only. Once you leave or skip a phase,
you can set it aside for the rest of the game.

**Tip · If you spot a mate**
Each phase gives you one task to concentrate on. The method can take several
moves even when you could mate at once. If you spot a mate in one or a forced
mate in two, you can of course always leave the method and play it. Following the instructions
guarantees checkmate without having to look for a quicker finish.

### Phase zero: rare corner start

**Enter if:** Black's king is in a corner, the kings are in opposition, and
either the kings share a file and the rook stands on the neighbouring file,
or the kings share a rank and the rook stands on the neighbouring rank.

**Exit state:** checkmate.
- **0.1 Kings sharing a file.** If the kings share a file,
  perform this three-move manoeuvre:

  1. **Prepare rook waiting move.** Move the rook to file c if
     the kings are on file a, or to file f if the kings are on file h. *
  2. **Rook waiting move.** After Black's reply, move the rook one square along its
     file farther from Black's king's rank. If that would leave the board,
     move it one square the other way instead. *
  3. **Rank mate.** After Black's reply, move the rook onto
     Black's king's rank: mate. *
- **0.2 Kings sharing a rank.** Perform
  this three-move manoeuvre:

  1. **Prepare rook waiting move.** Move the rook to rank 3 if
     the kings are on rank 1, or to rank 6 if the kings are on rank 8. *
  2. **Rook waiting move.** After Black's reply, move the rook one square along its
     rank farther from Black's king's file. If that would leave the board,
     move it one square the other way instead. *
  3. **File mate.** After Black's reply, move the rook onto
     Black's king's file: mate. *

### Phase one: build a half cage

**Enter if:** there is no half cage.

**Exit state:** a half cage.
- **1.1 Half cage now.** If the rook can make a half cage by moving to a square that
  Black's king does not attack or that our king guards, make the smallest
  rank cage or the smallest file cage such a move can make. If both can be
  made, either may be chosen, even when their depths differ - Then after any
  Black move, proceed to phase two.
- **1.2 Reach the edge.** If the rook is off the edge, move it to any edge
  square that Black's king does not attack - Then after any Black move,
  continue with 1.1.
- **1.3 Go to a corner.** If the rook is not in a corner, move it to a corner
  where Black's king does not attack it - Then after any Black move,
  continue with 1.1.
- **1.4 Go to another corner.** Move the rook to another corner where Black's
  king does not attack it - Then after any Black move, continue with 1.1.

### Phase two: shrink the half cage and mate

**Enter this phase whenever you reach it.**

**Exit state:** checkmate.

#### Select rank or file

Before your first move in this phase, select the playing direction:

- If only a rank cage exists, the playing direction is rank play.
- Otherwise, if only a file cage exists, it is file play.
- Otherwise, both half cages exist: choose either direction.

Keep the chosen playing direction for the rest of the game. Continue
immediately with the corresponding rank or file instructions below and
make a move.

#### Rank Instructions
- **2.R1 Tighten the rank cage.** * If you can tighten the rank cage by moving
  the rook to a square Black's king does not attack, tighten as much as
  possible - Then after any Black move, continue with 2.R1.
- **2.R2 Tightening square attacked.** * If Black's king is a knight's move
  from the rook and there is one rank between them,
  move the rook to the edge file farthest from Black's
  king's file - Then after any Black move, continue with 2.R1.
- **2.R3 Evade rook.** *  If Black's king attacks the rook (it does not matter
  whether our own king guards it or not), move the rook to the
  edge file farthest from Black's king's file - Then after any Black move,
  continue with 2.R1.
- **2.R4 Check in king opposition.** * If the kings stand in opposition, move
  the rook onto Black's king's rank to check. A check on rank
  1 or rank 8 is mate. If the check is on another rank, then after any Black
  move, continue with 2.R1.
- **2.R5 Check with mate trap.** * If our king, the rook and Black's king
  stand on three consecutive ranks with the rook on the middle one, Black's
  king is not on rank 1 or rank 8, and either our king is on file c with
  Black's king on file a or b, or our king is on file f with Black's king on
  file g or h, move the rook onto Black's king's rank to check - Then after
  Black's reply, if we still have a rank cage, continue with 2.R1. Otherwise
  perform the [trap mate in rank play](#trap-mate-in-rank-play-2r5).
- **2.R6 King approach.** * Determine the king approach square anew from
  Black's king's current position. If our king is elsewhere, move it towards that
  square - Then after any Black move, continue with 2.R1.
- **2.R7 Rook waiting move.** * Move the rook to the edge file farthest from
  Black's king's file. If it is already on that file, move it one square
  inward instead - Then after any Black move, continue with 2.R1.

#### File Instructions
- **2.F1 Tighten the file cage.** * If you can tighten the file cage by moving
  the rook to a square Black's king does not attack, tighten as much as
  possible - Then after any Black move, continue with 2.F1.
- **2.F2 Tightening square attacked.** * If Black's king is a knight's move
  from the rook and there is one file between them,
  move the rook to the edge rank farthest from Black's
  king's rank - Then after any Black move, continue with 2.F1.
- **2.F3 Evade rook.** *  If Black's king attacks the rook (it does not matter
  whether our own king guards it or not), move the rook to the
  edge rank farthest from Black's king's rank - Then after any Black move,
  continue with 2.F1.
- **2.F4 Check in king opposition.** * If the kings stand in opposition, move
  the rook onto Black's king's file to check. A check on the
  a-file or h-file is mate. If the check is on another file, then after any
  Black move, continue with 2.F1.
- **2.F5 Check with mate trap.** * If our king, the rook and Black's king
  stand on three consecutive files with the rook on the middle one, Black's
  king is not on file a or file h, and either our king is on rank 3 with
  Black's king on rank 1 or 2, or our king is on rank 6 with Black's king on
  rank 7 or 8, move the rook onto Black's king's file to check - Then after
  Black's reply, if we still have a file cage, continue with 2.F1. Otherwise
  perform the [trap mate in file play](#trap-mate-in-file-play-2f5).
- **2.F6 King approach.** * Determine the king approach square anew from
  Black's king's current position. If our king is elsewhere, move it towards that
  square - Then after any Black move, continue with 2.F1.
- **2.F7 Rook waiting move.** * Move the rook to the edge rank farthest from
  Black's king's rank. If it is already on that rank, move it one square
  inward instead - Then after any Black move, continue with 2.F1.

### Trap mate in rank play (2.R5)

Perform this two-move manoeuvre:

1. **Rook waiting move.** Move the rook to the edge file farthest
   from Black's king's file. If it is already on that file, move it one
   square inward instead. *
2. **File mate.** After Black's reply, move the rook onto
   Black's king's file: mate. *

### Trap mate in file play (2.F5)

Perform this two-move manoeuvre:

1. **Rook waiting move.** Move the rook to the edge rank farthest
   from Black's king's rank. If it is already on that rank, move it one
   square inward instead. *
2. **Rank mate.** After Black's reply, move the rook onto
   Black's king's rank: mate. *

## Explanations

The method book illustrates the [complete rank-play game](book/krk-half-board-method-book.html#chapter-rank-game)
and its [file-play reflection](book/krk-half-board-method-book.html#chapter-file-game).

### Phase zero: rare corner start

In corner opposition with the rook next to Black's king, phase zero takes
priority even when a half cage already exists. The rook mates in three
moves while our king stays in place.

### Phase one: build a half cage

Rule 1.1 compares rank cages with other rank cages and file cages with other
file cages. If both can be built, the player may choose either, even when their
depths differ. The rook's own line counts towards the depth. For example, a
rook on rank 7 confining Black to rank 8 gives a rank cage of depth two.

An attacked square can serve for 1.1 when our king guards it. In 1.2 the
destination must be unattacked. With our king on c4 and rook on c5 against
Black's king on b2, our king blocks Rc3. One permitted preparation is
**1.Rc8 Kc1 2.Rh8 Kd2 3.Rh3**. After each preparation, play resumes at 1.1.

### Phase two: shrink the half cage and mate

The direction for phase two is chosen on White's turn, after Black's reply
if 1.1 built the half cage. If both a rank cage and a file cage exist then,
either direction is available. That choice stays fixed for the rest of the game.

In 2.R2 the knight's-move shape has one intervening **rank**. In 2.F2 it has
one intervening **file**. The rook slide leaves the half cage boundary in
place and changes where the rook can tighten on a later move.

The continuation of 2.R5 depends on Black's reply. With our king on c3 and rook
on h4 against Black's king on a5, **1.Rh5+** can send Black back to rank 6.
After **1...Ka4**, however, play continues with the trap mate,
**2.Rg5 Ka3 3.Ra5#**. Our king stays on c3 even though the rank cage has
temporarily disappeared. The file-play examples below include the transposed finish.

### Complete games

Each table gives every White move with its rule and Black’s reply. The rank-play
game uses every rule of phase one and of rank play. Black’s first eight replies
let White use all those rules. From move 9 Black defends as long as possible.
After the check with mate trap Black retreats. The opposition check occurs twice,
first to shrink the half cage and then to give mate. The file-play PGN mirrors the
game across the a1–h8 diagonal. The corner game shows all three rook moves.
The final game reaches the maximum of 37 White moves.

**Rank play: every rule of phase one and of the rank instructions, 19 White moves**

White king C3, White rook C2, Black king B5.

[FEN "8/8/8/1k6/8/2K5/2R5/8 w - - 0 1"].

| Move | White | Rule | Black |
| --- | --- | --- | --- |
| 1 | Rc1 | 1.2 Reach the edge | Kc5 |
| 2 | Ra1 | 1.3 Go to a corner | Kb5 |
| 3 | Ra8 | 1.4 Go to another corner | Kc5 |
| 4 | Ra4 | 1.1 Half cage now | Kb6 |
| 5 | Rh4 | 2.R2 Tightening square attacked | Ka5 |
| 6 | Rh5+ | 2.R5 Check with mate trap | Kb6 |
| 7 | Kc4 | 2.R6 King approach | Kc6 |
| 8 | Rh6+ | 2.R4 Check in king opposition | Kd7 |
| 9 | Kd5 | 2.R6 King approach | Ke7 |
| 10 | Ra6 | 2.R7 Rook waiting move | Kf7 |
| 11 | Ke5 | 2.R6 King approach | Ke8 |
| 12 | Ra7 | 2.R1 Tighten the rank cage | Kd8 |
| 13 | Ke6 | 2.R6 King approach | Kc8 |
| 14 | Kd6 | 2.R6 King approach | Kb8 |
| 15 | Rh7 | 2.R3 Evade rook | Ka8 |
| 16 | Kc6 | 2.R6 King approach | Kb8 |
| 17 | Rg7 | 2.R7 Rook waiting move | Ka8 |
| 18 | Kb6 | 2.R6 King approach | Kb8 |
| 19 | Rg8# | 2.R4 Check in king opposition |  |

[Annotated PGN](examples/krk-half-explanation-rank.pgn)

[Annotated PGN of the same game reflected into file play](examples/krk-half-explanation-file.pgn)

**When Black goes into the mate trap**

In the main games Black retreats and the half cage shrinks. If Black comes forward,
the rook waits, Black has one reply and the rook gives mate.

| Direction | Reply in the main game | Check and variation to mate |
| --- | --- | --- |
| Rank play | 6...Kb6 | 6.Rh5+ Ka4 7.Rg5 Ka3 8.Ra5# |
| File play | 6...Kf2 | 6.Re8+ Kd1 7.Re7 Kc1 8.Re1# |

**Rare corner start, 3 White moves**

White king A3, White rook B6, Black king A1.

[FEN "8/8/1R6/8/8/K7/8/k7 w - - 0 1"].

| Move | White | Rule | Black |
| --- | --- | --- | --- |
| 1 | Rc6 | 0.1(1) Prepare rook waiting move | Kb1 |
| 2 | Rc7 | 0.1(2) Rook waiting move | Ka1 |
| 3 | Rc1# | 0.1(3) Rank mate |  |

[Annotated PGN](examples/krk-half-illustrated-trap.pgn)

**A longest defense**

White king A1, White rook C1, Black king B3.

[FEN "8/8/8/8/8/1k6/8/K1R5 w - - 0 1"].

| Move | White | Rule | Black |
| --- | --- | --- | --- |
| 1 | Rh1 | 1.3 Go to a corner | Kc2 |
| 2 | Rb1 | 1.1 Half cage now | Kd2 |
| 3 | Rb8 | 2.F2 Tightening square attacked | Kc3 |
| 4 | Ka2 | 2.F6 King approach | Kc4 |
| 5 | Ka3 | 2.F6 King approach | Kc5 |
| 6 | Ka4 | 2.F6 King approach | Kc6 |
| 7 | Ka5 | 2.F6 King approach | Kc7 |
| 8 | Rb1 | 2.F3 Evade rook | Kc6 |
| 9 | Rb2 | 2.F7 Rook waiting move | Kc5 |
| 10 | Rc2+ | 2.F4 Check in king opposition | Kd4 |
| 11 | Kb5 | 2.F6 King approach | Kd3 |
| 12 | Rc8 | 2.F3 Evade rook | Kd2 |
| 13 | Kb4 | 2.F6 King approach | Kd3 |
| 14 | Rc7 | 2.F7 Rook waiting move | Kd2 |
| 15 | Kb3 | 2.F6 King approach | Kd3 |
| 16 | Rd7+ | 2.F4 Check in king opposition | Ke4 |
| 17 | Kc4 | 2.F6 King approach | Ke5 |
| 18 | Rd1 | 2.F7 Rook waiting move | Ke6 |
| 19 | Kc5 | 2.F6 King approach | Ke5 |
| 20 | Re1+ | 2.F4 Check in king opposition | Kf4 |
| 21 | Kd5 | 2.F6 King approach | Kf3 |
| 22 | Kd4 | 2.F6 King approach | Kf2 |
| 23 | Re8 | 2.F3 Evade rook | Kf3 |
| 24 | Re7 | 2.F7 Rook waiting move | Kf2 |
| 25 | Kd3 | 2.F6 King approach | Kf3 |
| 26 | Rf7+ | 2.F4 Check in king opposition | Kg4 |
| 27 | Ke4 | 2.F6 King approach | Kg5 |
| 28 | Rf1 | 2.F7 Rook waiting move | Kg6 |
| 29 | Ke5 | 2.F6 King approach | Kg5 |
| 30 | Rg1+ | 2.F4 Check in king opposition | Kh4 |
| 31 | Kf5 | 2.F6 King approach | Kh3 |
| 32 | Kf4 | 2.F6 King approach | Kh2 |
| 33 | Rg8 | 2.F3 Evade rook | Kh1 |
| 34 | Kf3 | 2.F6 King approach | Kh2 |
| 35 | Rg7 | 2.F7 Rook waiting move | Kh1 |
| 36 | Kf2 | 2.F6 King approach | Kh2 |
| 37 | Rh7# | 2.F4 Check in king opposition |  |

[Annotated PGN](examples/krk-half-illustrated-longest.pgn)

The maximum of 37 White moves can be reached from 60 starting positions on the labelled board.
Counting rotations and reflections as the same gives **8 distinct starting positions**
and **9,801,024 distinct complete games** of that length. A different White choice
or Black reply counts as a different game unless one rotation or reflection maps
the starting position and every move of one game onto the other.
[How the games were counted](../../decisions/longest-games-up-to-symmetry-2026-12-03.md)

### The rules in detail, with examples

Each position gives the applicable rule, its FEN and every permitted first move.
Where the rule is a manoeuvre, the example gives every move of the manoeuvre.
Open the group for the rule you want to check.

<details>
<summary>Phases zero and one</summary>

**Example — 0.1: kings sharing a file**

White king A3, White rook B6, Black king A1.

[FEN "8/8/1R6/8/8/K7/8/k7 w - - 0 1"].

White plays **1.Rc6 Kb1 2.Rc7 Ka1 3.Rc1#**.

**Example — 0.2: kings sharing a rank**

White king C1, White rook F2, Black king A1.

[FEN "8/8/8/8/8/8/5R2/k1K5 w - - 0 1"].

White plays **1.Rf3 Ka2 2.Rg3 Ka1 3.Ra3#**.

**Example — 1.1: choose the smallest rank cage**

White king C4, White rook D1, Black king A6.

[FEN "8/8/k7/8/2K5/8/8/3R4 w - - 0 1"].

White may play **Rb1** or **Rd5**.

**Example — 1.1: choose the smallest file cage**

White king C4, White rook D1, Black king A6.

[FEN "8/8/k7/8/2K5/8/8/3R4 w - - 0 1"].

White may play **Rb1** or **Rd5**.

**Example — 1.1: an attacked but guarded half cage square**

White king B1, White rook H1, Black king D2.

[FEN "8/8/8/8/8/8/3k4/1K5R w - - 0 1"].

White plays **Rc1**.

**Example — 1.2: reach the edge**

White king C1, White rook B3, Black king E2.

[FEN "8/8/8/8/8/1R6/4k3/2K5 w - - 0 1"].

White may play **Ra3**, **Rb1**, **Rb8**, or **Rh3**.

**Example — 1.3: from the edge to a corner**

White king D3, White rook D1, Black king C8.

[FEN "2k5/8/8/8/8/3K4/8/3R4 w - - 0 1"].

White may play **Ra1** or **Rh1**.

**Example — 1.4: the rook is already on a corner**

White king E1, White rook H1, Black king C1.

[FEN "8/8/8/8/8/8/8/2k1K2R w - - 0 1"].

White plays **Rh8**.

</details>

<details>
<summary>Phase two, rank play</summary>

**Example — 2.R1: tighten as much as possible**

Following **rank instructions**. White king A1, White rook H2, Black king D6.

[FEN "8/8/3k4/8/8/8/7R/K7 w - - 0 1"].

White plays **Rh5**.

**Example — 2.R2: the tightening square is attacked**

Following **rank instructions**. White king A1, White rook B2, Black king C4.

[FEN "8/8/8/8/2k5/8/1R6/K7 w - - 0 1"].

White plays **Rh2**.

**Example — 2.R3: evade even when our king guards the rook**

Following **rank instructions**. White king A1, White rook B2, Black king C3.

[FEN "8/8/8/8/8/2k5/1R6/K7 w - - 0 1"].

White plays **Rh2**.

**Example — 2.R4: check before the final edge**

Following **rank instructions**. White king D5, White rook A6, Black king D7.

[FEN "8/3k4/R7/3K4/8/8/8/8 w - - 0 1"].

White plays **Ra7+**.

**Example — 2.R4: the final check is mate**

Following **rank instructions**. White king D6, White rook A7, Black king D8.

[FEN "3k4/R7/3K4/8/8/8/8/8 w - - 0 1"].

White plays **Ra8#**.

**Example — 2.R5: check with mate trap**

Following **rank instructions**. White king C3, White rook H4, Black king A5.

[FEN "8/8/8/k7/7R/2K5/8/8 w - - 0 1"].

White plays **1.Rh5+**; after **1...Ka4** Black has left the rank cage and the trap mate follows: **2.Rg5 Ka3 3.Ra5#**.

**Example — 2.R6: already on the target rank**

Following **rank instructions**. White king B5, White rook A6, Black king C7.

[FEN "8/2k5/R7/1K6/8/8/8/8 w - - 0 1"].

White plays **Kc5**.

**Example — 2.R6: already on the target file**

Following **rank instructions**. White king D3, White rook A6, Black king C7.

[FEN "8/2k5/R7/8/8/3K4/8/8 w - - 0 1"].

White plays **Kd4**.

**Example — 2.R6: on neither target line**

Following **rank instructions**. White king F3, White rook A6, Black king C7.

[FEN "8/2k5/R7/8/8/5K2/8/8 w - - 0 1"].

White plays **Ke4**.

**Example — 2.R6: the target on the other half of the board**

Following **rank instructions**. White king G5, White rook H6, Black king F7.

[FEN "8/5k2/7R/6K1/8/8/8/8 w - - 0 1"].

White plays **Kf5**.

**Example — 2.R7: wait on our king's side**

Following **rank instructions**. White king D1, White rook B2, Black king E3.

[FEN "8/8/8/8/8/4k3/1R6/3K4 w - - 0 1"].

White plays **Ra2**.

**Example — 2.R7: already on the farthest square**

Following **rank instructions**. White king D1, White rook A2, Black king E3.

[FEN "8/8/8/8/8/4k3/R7/3K4 w - - 0 1"].

White plays **Rb2**.

**Example — 2.R7: wait using the whole rank**

Following **rank instructions**. White king D1, White rook H2, Black king E3.

[FEN "8/8/8/8/8/4k3/7R/3K4 w - - 0 1"].

White plays **Ra2**.

</details>

<details>
<summary>Phase two, file play</summary>

**Example — 2.F1: tighten as much as possible**

Following **file instructions**. White king A1, White rook B8, Black king F4.

[FEN "1R6/8/8/8/5k2/8/8/K7 w - - 0 1"].

White plays **Re8**.

**Example — 2.F2: the tightening square is attacked**

Following **file instructions**. White king A1, White rook B2, Black king D3.

[FEN "8/8/8/8/8/3k4/1R6/K7 w - - 0 1"].

White plays **Rb8**.

**Example — 2.F3: evade even when our king guards the rook**

Following **file instructions**. White king A1, White rook B2, Black king C3.

[FEN "8/8/8/8/8/2k5/1R6/K7 w - - 0 1"].

White plays **Rb8**.

**Example — 2.F4: check before the final edge**

Following **file instructions**. White king E4, White rook F1, Black king G4.

[FEN "8/8/8/8/4K1k1/8/8/5R2 w - - 0 1"].

White plays **Rg1+**.

**Example — 2.F4: the final check is mate**

Following **file instructions**. White king F4, White rook G1, Black king H4.

[FEN "8/8/8/8/5K1k/8/8/6R1 w - - 0 1"].

White plays **Rh1#**.

**Example — 2.F5: check with mate trap**

Following **file instructions**. White king C3, White rook D8, Black king E1.

[FEN "3R4/8/8/8/8/2K5/8/4k3 w - - 0 1"].

White plays **1.Re8+**; after **1...Kd1** Black has left the file cage and the trap mate follows: **2.Re7 Kc1 3.Re1#**.

**Example — 2.F6: already on the target file**

Following **file instructions**. White king E2, White rook F1, Black king G3.

[FEN "8/8/8/8/8/6k1/4K3/5R2 w - - 0 1"].

White plays **Ke3**.

**Example — 2.F6: already on the target rank**

Following **file instructions**. White king C4, White rook F1, Black king G3.

[FEN "8/8/8/8/2K5/6k1/8/5R2 w - - 0 1"].

White plays **Kd4**.

**Example — 2.F6: on neither target line**

Following **file instructions**. White king C6, White rook F1, Black king G3.

[FEN "8/8/2K5/8/8/6k1/8/5R2 w - - 0 1"].

White plays **Kd5**.

**Example — 2.F6: the target on the other half of the board**

Following **file instructions**. White king E7, White rook F8, Black king G6.

[FEN "5R2/4K3/6k1/8/8/8/8/8 w - - 0 1"].

White plays **Ke6**.

**Example — 2.F7: wait using the whole file**

Following **file instructions**. White king A4, White rook B8, Black king C5.

[FEN "1R6/8/8/2k5/K7/8/8/8 w - - 0 1"].

White plays **Rb1**.

**Example — 2.F7: wait on our king's side**

Following **file instructions**. White king A4, White rook B2, Black king C5.

[FEN "8/8/8/2k5/K7/8/1R6/8 w - - 0 1"].

White plays **Rb1**.

**Example — 2.F7: already on the farthest square**

Following **file instructions**. White king A4, White rook B1, Black king C5.

[FEN "8/8/8/2k5/K7/8/8/1R6 w - - 0 1"].

White plays **Rb2**.

</details>

### Measurements and source status

All **175,168** legal White-to-move starting positions lead to mate. The
longest permitted game is **37 White moves**. Taking the longest permitted
game from each starting position gives a mean of **18.143610705 White
moves**. The check also excludes threefold repetition.

[More annotated games](examples/README.md#krk-half-board) cover individual rules and continuations.
For another example, give an AI a starting position and the [1.0.0 project](https://github.com/dlbbld/krk-and-kqk/tree/1.0.0).
Ask it to return an annotated PGN and verify each move and its applicable rule against that tag’s implementation.
