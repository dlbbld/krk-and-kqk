# The rook mate, written out

The half-board method stated as instructions rather than code.  Everything
needed to produce a move from any position is here: the rules in order and the
constraints that apply to every move.  The quarter-board method is not written out;
the positions at the end are for checking another engine against the shipped
binaries.

Current as of 2026-09-24.

## The cage — the definition the method rests on

The rook's file and its rank cut the board into quarters.  The **cage** is the
rectangle containing the black king, bounded by those two lines.

It is **not** a cage if any of these hold:

- the black king stands on the rook's own file or rank — nothing is cut off;
- **our king is inside the rectangle** — it is not a cage if we are in it;
- **our king stands on one of the two walls** — it blocks the rook's line, so
  the wall is open beyond that square and the black king walks out.

## The half-board method

Mates from all 175,168 positions, and none needs more than 50 White moves.  The
method leaves five choices free — whether to take a mate in one (rule 0), which
cage to build (rule 1), rule 2's switch to the other axis, rule 3's square and
rule 7's equally close steps — so every allowed move is played out and the
longest line counts: **average 21.695 moves,
longest 47** (`krk_multi audit`).

**Forty-seven is close to fifty.**  Rule 2's switch is optional, and the two
hints under that rule are what the worst case turns on: taking the switch to a
two-line cage mates in 20.119 on average, longest 41; taking the switch
whenever it is offered, 16.869 and 31.

State the position in a **normalised frame** first: rotate and reflect the board
so the rook holds a *horizontal fence*, the black king is *above* it, and our
king is *below* it.  All the rules below are written in that frame; play the
move it gives, mapped back to the real board.

Three squares the king rules name, all on **the king's rank**, the rank just
below the fence:

- **the right side** is the side of the black king away from the edge it is
  nearer to:

  | Black king on file | a | b | c | d | e | f | g | h |
  |---|---|---|---|---|---|---|---|---|
  | its right side, the file | b | c | d | e | d | e | f | g |

- **the knight square**, one file from the black king on the right side;
- **the opposition square**, on the black king's own file.

0. **Mate in one is allowed, never required.**  If a move gives mate you may
   play it, and any of several mates will do; otherwise play the rules below.
   Where the rules below give mate themselves, that is the method's own move.

### First, the caging layer

1. **Cage now.**  If a cage is available, build it: the rook to a square where
   it **cannot be captured** and which shuts the black king in.  **Take the
   smallest cage on each axis — the smallest rank cage or the smallest file
   cage; which of the two is free.**  The square need not be one our king
   protects, and the move must not stalemate.

   At [FEN "8/8/k7/8/2K5/8/8/3R4 w - - 0 1"] the rook cages the black king from
   b1, one file deep, and from d5, three ranks deep.  Each is the smallest on
   its own axis, so either may be played.  At
   [FEN "3k4/8/8/1K6/8/8/8/7R w - - 0 1"] the rook cages from h6 and h7 on the
   ranks and from c1 on the files: h7 is the smaller rank cage, so the move is
   h7 or c1, never h6.

2. **Tighten.**  With a cage already there, move the rook to make it smaller.

   - **Tightening within the axis you hold** — a rank cage stays a rank cage, a
     file cage stays a file cage — is **required** whenever it is available.
   - **The other axis is on offer only when it gives a strictly smaller cage**,
     and taking it is then **optional**: switch or stay, as you like.  Equal size
     is not smaller, so there the cage on the axis you hold must be taken.
   - If the axis you hold offers no tightening at all and the other axis does,
     take it or decline it and play on.

   **The two hints below are not rules.  The method allows every choice; these
   say which choice is shorter, and the worst case turns on them.**  The
   method's own figure, where every allowed choice counts, is 21.695 moves on
   average and 47 at worst — close enough to fifty that a single inaccuracy
   can cost the game.

   - **Take the switch to a two-line cage.**  Holding a cage deeper than two
     lines, with a cage of exactly two lines on offer on the other axis — the
     black king one line from the edge — take it: 20.119 on average, longest
     **41**, so six moves of reserve against the fifty
     (`krk_multi axis-narrow`).  At
     [FEN "8/8/8/8/8/6k1/R7/4K3 w - - 0 1"] the rook holds a six-rank cage and
     the black king stands on the g-file, one file from the edge, so the rook
     goes to f2 and the cage is two files deep.
   - **Take the smaller cage on the other axis whenever it is offered.**  That
     is the same hint without the two-line condition: 16.869 on average,
     longest **31** (`krk_multi axis-fast`).

3. **Entry.**  With no cage, the rook heads for a line it can cage from.

   An **empty line** means rank 1, rank 8, the a-file or the h-file with
   **neither king on it**.

   - **The rook is not yet on an empty line:** it goes onto one.  Any square on
     such a line will do — **the choice is free**.
   - **The rook is already on an empty line and no cage can be made:** it goes
     to a **corner**, free choice among those available.  From a corner that
     means another corner, and one is always there: whenever the rook stands on
     a corner with no cage, at least one of that corner's own lines is empty, so
     this is the same clause, not a separate one.

   A square counts only if the rook can reach it, cannot be captured there, and
   the move does not stalemate.

   **Always available**, checked exhaustively (`krk_multi rule3-avail`): in
   each of the 4,956 positions where rule 3 decides, such a move exists; of the
   2,052 among them where the rook already stands on an empty line or a corner,
   every one offers a safe corner; of the 332 with the rook on a corner, every
   one offers another safe corner.

   At [FEN "8/8/8/8/8/1R6/4k3/2K5 w - - 0 1"] rank 1 is not empty — our own king
   stands on it — so the moves are to the a-file, the h-file or rank 8.  At
   [FEN "2k5/8/8/8/8/3K4/8/3R4 w - - 0 1"] the rook already stands on rank 1,
   which is empty, and no cage can be made, so it goes to a corner: a1 or h1.

   The first cage takes at most **4** White moves, and in 97% of positions at
   most one; a mate on the way counts as done (`krk_multi cage-time-free`).

### Then, the fence layer

4. **Evade.**  The black king attacks the rook: the rook goes to the **other
   end of the fence**.

5. **Advance square attacked.**  The square the rook wants to advance to is
   attacked: again the rook goes to the other end of the fence.

6. **Check.**  The kings stand in opposition: the rook moves up its file onto
   the black king's rank.  On the last rank that is mate.

7. **Approach.**  Our king is below the king's rank.

   - It **must step onto the king's rank whenever it can**: onto the right side
     if it can, otherwise onto either side.  Of those steps it takes the one
     **nearest the black king's file** — they all stand on one rank, so that is
     the only difference between them.
   - If it cannot reach the king's rank, it **walks towards the black king**:
     **diagonally** when the black king is off both our king's file and our
     king's rank, **straight** along the line they share.  Where that square is
     not available, the step that leaves the fewest squares to walk, counting
     files plus ranks.
   - Equally near steps: either.
   - The opposition square counts only under rule 9.

   The walk needs no counting: closing both gaps at once beats closing one,
   and on a shared line a diagonal step opens a gap that a straight step does
   not.  Checked over all 4,096 king-and-target pairs on the board, that is
   exactly the shortest walk in files plus ranks.

   Required, not optional: left free when another step is equally close, our
   king can walk level with the black king on the rank below and never step
   up, and the method then converts 13.5139%.

   At [FEN "8/7k/1R6/8/6K1/8/8/8 w - - 0 1"] our king is already on the right
   side of the black king on the h-file, so it steps to g5, the knight square.
   At [FEN "8/3k4/1R6/8/5K2/8/8/8 w - - 0 1"] it steps to e5, the knight
   square on the right side of the black king on the d-file.

8. **Wait.**  On the king's rank our king steps along it towards the knight
   square.  When it stands on the knight square, or when its next step would
   be the opposition square, the rook makes the **waiting move**: along the
   fence to the square **farthest from the black king**; if two squares are
   equally far, either will do.

   **The rook stays on its own side** when our king stands between the rook and
   the black king along the fence: the waiting move then goes to the farthest
   square on the rook's own side of the black king, never across.

   The waiting square is never nearer than three files to the black king, so
   the black king can never attack it on its next move, and with the own-side
   clause the two squares are never equally far: the rule always names one
   square (`krk_multi wait8-check`).  At
   [FEN "8/8/8/8/8/4k3/7R/3K4 w - - 0 1"] the rook goes to a2.  At
   [FEN "8/8/8/8/8/4k3/R7/3K4 w - - 0 1"] our king stands between the rook and
   the black king, so the rook keeps to its own side and goes to b2 rather than
   across to h2.  At
   [FEN "8/8/8/2k5/K7/8/8/1R6 w - - 0 1"] the fence is the b-file and our king
   stands between the rook and the black king, so the rook waits on its own
   side: b2, not b8.

9. **The opposition.**  Our king never steps into the opposition, with one
   exception: **to cross**.  Standing on the wrong side of the black king — the
   side of the edge it is nearer to — our king steps through the opposition
   square to reach the right side.  That holds both when stepping onto the
   king's rank and when walking along it.  Once our king is on the right side,
   it never enters the opposition again.

   At [FEN "8/5k2/1R6/8/6K1/8/8/8 w - - 0 1"] our king stands on the wrong side
   of the black king on the f-file, so it crosses: f5, the opposition square,
   on its way to e5.  At [FEN "8/4k3/1R6/8/4K3/8/8/8 w - - 0 1"] our king is on
   the black king's own file, which is neither side, so there is nothing to
   cross: it steps to d5, the knight square.

   Rule 6's check is what ends the game: on the last rank it is the mate.  With
   our king stepping aside instead of the rook checking, the method converts
   0.0000%.

## How to verify another engine against this

Give the other system the instructions above and these positions.  Then check
its answers against the reference implementation rather than against this
description of it.

Quarter-board method:

    8/8/8/8/2k5/8/3K4/R7 w - - 0 1
    8/3RK3/7k/8/8/8/8/8 w - - 0 1
    8/8/8/8/8/8/3KR3/1k6 w - - 0 1
    8/8/8/8/8/8/6k1/KR6 w - - 0 1
    8/8/8/1k6/8/8/2R5/2K5 w - - 0 1
    8/8/8/8/8/2R5/8/K2k4 w - - 0 1
    5R2/5K2/8/8/8/8/8/6k1 w - - 0 1
    8/8/8/8/8/k7/3R4/2K5 w - - 0 1

Half-board method:

    8/8/8/8/8/8/6k1/K6R w - - 0 1
    8/8/8/8/8/1k6/8/K1R5 w - - 0 1
    7R/6k1/8/8/8/8/8/K7 w - - 0 1
    8/8/8/8/8/8/2RK4/k7 w - - 0 1
    8/8/8/8/8/8/k1KR4/8 w - - 0 1
    8/8/8/8/2R5/8/1k1K4/8 w - - 0 1
    8/8/8/8/3K4/8/1k6/R7 w - - 0 1
    8/8/8/8/8/8/3R4/K1k5 w - - 0 1

Put the positions in a file, one per line, and ask the reference for the move
and the rule that produced it:

```bash
./target/release/krk_daniel --quarter --depth=7 --cut=7 qrule < positions.txt
./target/release/krk_daniel --daniel  --depth=7 --cut=7 qrule < positions.txt
```

The reference binary plays one fixed move per position and predates rules 0, 1
and 7 to 9 as they now stand, so it is not the method.  What the method allows
comes from `krk_multi`: every move it allows at a position, every line up to
the first cage, and the whole multi-valued audit:

```bash
printf '8/8/8/8/8/4k3/R7/3K4 w - - 0 1\n' | ./target/release/krk_multi moves
./target/release/krk_multi cage-tree '8/8/k7/8/2K5/8/8/3R4 w - - 0 1'
./target/release/krk_multi audit
```

For a whole game from any position, with every move checked for legality and
the mate confirmed:

```bash
printf '8/8/8/8/2k5/8/3K4/R7 w - - 0 1\n' | .venv/bin/python tools/krk_pgn.py --quarter
```

## What this document cannot promise

**These instructions are a description of the method, not the method itself.**
The proof that all 175,168 positions mate is a proof about the program.  Prose
can be read more than one way, and several of these rules took three attempts
to state correctly — the confinement rule was published for weeks under a
heading that described something different from what actually fired.

So expect a second engine reading this to *diverge somewhere*, and treat each
divergence as a question about which of the two is wrong.  That is the useful
outcome: every place the wording is loose enough for a careful reader to go
elsewhere is a place the method is not yet properly stated.
