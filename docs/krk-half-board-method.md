# The half-board method, written out

The half-board method stated as instructions rather than code.  Everything
needed to produce a move from any position is here: the rules in order and the
constraints that apply to every move.  The quarter-board method is a separate
program and a separate document,
[krk-quarter-board-method.md](krk-quarter-board-method.md).

Current as of 2026-09-24.

## The cage — one line of the rook, and the strip beyond it

**This method uses ONE of the rook's two lines.**  A rook line — a whole rank
or a whole file — with the black king on one side of it and our king on the
other is a **fence**.  The **cage** is the strip of lines beyond the fence, the
side the black king is on, and its **depth** is the number of lines in that
strip: a fence on rank 7 with the black king above it is a cage one rank deep.

It is **not** a cage if either of these holds:

- **the black king stands on the rook's line** — nothing is cut off;
- **our king stands on the rook's line, or beyond it** — on the line it blocks
  the rook, and beyond it our king is inside the cage.

The rook's other line does not enter into it.  A rectangle bounded by both of
the rook's lines is the quarter-board method's cage, a different thing, and
mixing the two is a mistake this document made until 2026-09-24.

Rules 2 and 3 speak of a **smaller** cage: fewer lines in the strip.  A rank
fence and a file fence can both be available; that is the choice rule 3 calls
the switch to the other axis.

## The rules

Mates from all 175,168 positions, and none needs more than 50 White moves.  The
method leaves five choices free — whether to take a mate in one (rule 0), which
cage to build (rule 2), rule 3's switch to the other axis, rule 4's square and
rule 8's equally close steps — so every allowed move is played out and the
longest line counts: **average 21.687 moves,
longest 47** (`krk_multi audit`).

**Forty-seven is close to fifty.**  Rule 2's switch is optional, and the two
hints under that rule are what the worst case turns on: taking the switch to a
two-line cage mates in 20.111 on average, longest 41; taking the switch
whenever it is offered, 16.861 and 31.

## The method in short

The whole method on one screen.  Each rule is stated in full below, with its
examples; take the first one that applies.

0. **Mate in one.**  You may always take one instead of the move the rules
   give.  It never makes the rules' own mate optional: rule 7's check on the
   last line is that mate, and it is required like any other rule-6 move.
1. **Corner mate.**  The black king in a corner, our king two squares from it
   on one of the corner's lines, the rook on the line beside the kings' line
   and not between them: three moves, played in a row, and nothing else is
   consulted — the rook two squares further from the kings' line, then one
   square back, then onto the corner's other line, which is mate.
2. **Cage now.**  No cage yet: the rook to a square it cannot be captured on
   that shuts the black king in — the smallest rank cage or the smallest file
   cage, and which of the two is free.
3. **Tighten.**  A cage already there: on the axis you hold, the **smallest
   cage that axis offers**, required; the other axis only when strictly
   smaller, and then optional.
4. **Entry.**  No cage and none to be made: the rook onto an empty line, any
   square where it is not attacked and that does not stalemate; already on
   one, to a corner where it is not attacked.
5. **Evade.**  The black king attacks the rook: the other end of the fence.
6. **Advance square attacked.**  Again the other end of the fence.
7. **Check.**  The kings in opposition: the rook checks.  On the last rank that
   is the mate.
8. **Approach.**  Our king steps onto the king's rank whenever it can, on the
   right side if it can, nearest the black king's file; otherwise it walks
   towards the black king, diagonally when it shares neither line with it.
9. **Wait.**  On the king's rank our king steps towards the knight square.  On
   it, or when the next step would be the opposition, the rook goes along the
   fence to the square farthest from the black king, keeping to its own side
   when our king stands between the rook and the black king.
10. **The opposition.**  Never, except to cross from the wrong side to the right
   side.

Rules 1, 2 and 4 are played on the board, rules 3 and 5 to 10 in the frame below.

**Rules 0, 1, 2 and 4 are played on the board as it stands.**  They need no
frame: rule 0 takes a mate, rule 1 is the corner mate, rule 2 builds a cage
where there is none, rule 4 walks the rook towards a line it can cage from.  A position need not contain a fence at
all.  At [FEN "8/8/8/8/8/8/6k1/K6R w - - 0 1"] there is none in any rotation —
our king stands on the rook's rank, and both kings stand on the same side of
the rook's file — so there is nothing to normalise yet, and rule 2 makes the
fence: the rook to e1.

**Once a cage exists, state the position in a normalised frame:** rotate and
reflect the board so the rook holds a *horizontal fence*, the black king
*above* it, and our king *below* it.  That is possible exactly when a cage
exists, because that is what a cage is.  **Rules 3 and 5 to 10 are written in
that frame**; play the move it gives, mapped back to the real board.

Three squares the king rules name, all on **the king's rank**, the rank just
below the fence:

- **the right side** is the side of the black king away from the edge it is
  nearer to:

  | Black king on file | a | b | c | d | e | f | g | h |
  |---|---|---|---|---|---|---|---|---|
  | its right side, the file | b | c | d | e | d | e | f | g |

- **the knight square**, one file from the black king on the right side;
- **the opposition square**, on the black king's own file.

0. **A mate in one may always be taken.**  If a move mates at once you may play
   it — whichever one, if there are several — instead of the move the rules
   below give.  You never have to: the rules below mate on their own, and every
   figure in this document is measured with both choices played out.

   **This does not make the method's own mate optional.**  Rule 0 can only add
   a move, never remove one.  Where the rules below give mate themselves — rule
   6's check, when the black king stands on the last line — that move is
   required exactly as any other rule-7 move is, and rule 0 merely permits a
   different mate in its place, if one exists.  At
   [FEN "6k1/R7/6K1/8/8/8/8/8 w - - 0 1"] the kings stand in opposition, rule 7
   plays the rook to a8, and that is both the method's move and the mate: it is
   the only move the method allows.

1. **Corner mate.**  The black king stands in a **corner**; our king stands
   **two squares from it on one of the corner's lines**, so the black king has
   one square left; and the rook stands **on the line beside the kings' line**,
   level with our king or further from the black king — never between the two
   kings.  Then the mate takes three moves, and they are **played in a row**:
   no other rule is consulted until the mate is on the board.

   1. the rook goes **two squares further away** from the kings' line, along
      its own line;
   2. the black king must step out of the corner, and the rook comes **one
      square back**;
   3. the black king must return to the corner, and the rook goes onto the
      **corner's other line**, which is mate.

   At [FEN "5K1k/1R6/8/8/8/8/8/8 w - - 0 1"] our king stands on f8, two squares
   from the black king on h8, and the rook on b7 beside their rank: the rook to
   b5, the black king to h7, the rook to b6, the black king to h8, the rook to
   h6, mate.  At [FEN "k7/8/KR6/8/8/8/8/8 w - - 0 1"] the kings stand on the
   a-file and the rook on b6: the rook to d6, the black king to b8, the rook to
   c6, the black king to a8, the rook to c8, mate.

   **Watch for the cage.**  At [FEN "k7/1R6/K7/8/8/8/8/8 w - - 0 1"] the same
   two kings stand on the a-file, but the rook on b7 is *between* them: that is
   a cage one rank deep, this rule does not apply, and the caging rules take
   over.

   This rule is what makes a **stalemate impossible**.  Without it the rules
   below would allow a stalemating move in 40 positions — these five, in their
   eight rotations and reflections — and the method would convert 99.9772%
   instead of 100.0000%.  The mate it gives is the fastest there is: three
   moves, where the rules below took eleven.

### First, the caging layer — rule 2 and rule 4 on the board, rule 3 in the frame

2. **Cage now.**  If a cage is available, build it: the rook to a square where
   it **cannot be captured** and which shuts the black king in.  **Take the
   smallest cage on each axis — the smallest rank cage or the smallest file
   cage; which of the two is free.**  The square need not be one our king
   protects.

   At [FEN "8/8/k7/8/2K5/8/8/3R4 w - - 0 1"] the rook cages the black king from
   b1, one file deep, and from d5, three ranks deep.  Each is the smallest on
   its own axis, so either may be played.  At
   [FEN "3k4/8/8/1K6/8/8/8/7R w - - 0 1"] the rook cages from h6 and h7 on the
   ranks and from c1 on the files: h7 is the smaller rank cage, so the move is
   h7 or c1, never h6.

3. **Tighten.**  With a cage already there, move the rook to make it smaller.

   - **Tightening within the axis you hold** — a rank cage stays a rank cage, a
     file cage stays a file cage — is **required** whenever it is available,
     and it goes **as far as it will go**: the smallest cage that axis offers,
     not merely a smaller one.  In a game that is one line, or two when the
     tightening square was unsafe a move earlier and the black king gained a
     line for free; never more (`krk_multi tighten-steps-play`).  From a
     position set up out of nothing the rook can start far away, and then a
     single tightening gains up to five lines.
   - **The other axis is on offer only when it gives a strictly smaller cage**,
     and taking it is then **optional**: switch or stay, as you like.  Equal size
     is not smaller, so there the cage on the axis you hold must be taken.
   - If the axis you hold offers no tightening at all and the other axis does,
     take it or decline it and play on.

   **The two hints below are not rules.  The method allows every choice; these
   say which choice is shorter, and the worst case turns on them.**  The
   method's own figure, where every allowed choice counts, is 21.687 moves on
   average and 47 at worst — close enough to fifty that a single inaccuracy
   can cost the game.

   - **Take the switch to a two-line cage.**  Holding a cage deeper than two
     lines, with a cage of exactly two lines on offer on the other axis — the
     black king one line from the edge — take it: 20.111 on average, longest
     **41**, so six moves of reserve against the fifty
     (`krk_multi axis-narrow`).  At
     [FEN "8/8/8/8/8/6k1/R7/4K3 w - - 0 1"] the rook holds a six-rank cage and
     the black king stands on the g-file, one file from the edge, so the rook
     goes to f2 and the cage is two files deep.
   - **Take the smaller cage on the other axis whenever it is offered.**  That
     is the same hint without the two-line condition: 16.861 on average,
     longest **31** (`krk_multi axis-fast`).

4. **Entry.**  With no cage, the rook heads for a line it can cage from.

   An **empty line** means rank 1, rank 8, the a-file or the h-file with
   **neither king on it**.

   - **The rook is not yet on an empty line:** it goes onto one — any square it
     can reach **where the black king does not attack it**.  Among those the
     **choice is free**.
   - **The rook is already on an empty line and no cage can be made:** it goes
     to a **corner where the black king does not attack it**, free choice among
     those.  From a corner that means another corner, and one is always there:
     whenever the rook stands on a corner with no cage, at least one of that
     corner's own lines is empty, so this is the same clause, not a separate
     one.

   Nothing else has to be kept in mind here.  "Not attacked" is the whole of it,
   even though the method elsewhere allows the rook onto an attacked square our
   own king defends: on a **corner** that can never happen, because the three
   squares around a corner are mutually adjacent, so the two kings cannot both
   stand next to it; and on an **empty line** the method never uses such a
   square either.  Measured over the 4,956 positions where rule 4 decides:
   "not attacked" and "cannot be captured" choose the same corners in all 2,052
   corner positions, and no allowed square anywhere is attacked-but-defended
   (`krk_multi rule3-constraints`).

   **There is no stalemate condition here, or anywhere in the method.**  Rule 1
   takes the only positions where one would be needed.  Measured: of the 68
   stalemate positions with Black to move — nine of them up to rotation and
   reflection — the method can produce **none**
   (`krk_multi stalemate-census`).

   **Always available**, checked exhaustively (`krk_multi rule3-avail`): in
   each of the 4,956 positions where rule 4 decides, such a move exists; of the
   2,052 among them where the rook already stands on an empty line or a corner,
   every one offers a safe corner; of the 332 with the rook on a corner, every
   one offers another safe corner.

   At [FEN "8/8/8/8/8/1R6/4k3/2K5 w - - 0 1"] rank 1 is not empty — our own king
   stands on it — so the moves are to the a-file, the h-file or rank 8.  At
   [FEN "2k5/8/8/8/8/3K4/8/3R4 w - - 0 1"] the rook already stands on rank 1,
   which is empty, and no cage can be made, so it goes to a corner: a1 or h1.

   The first cage takes at most **4** White moves, and in 97% of positions at
   most one; a mate on the way counts as done (`krk_multi cage-time-free`).

### Then, the fence layer — all in the frame

5. **Evade.**  The black king attacks the rook: the rook goes to the **other
   end of the fence**.

6. **Advance square attacked.**  The square the rook wants to advance to is
   attacked: again the rook goes to the other end of the fence.

7. **Check.**  The kings stand in opposition: the rook moves up its file onto
   the black king's rank.  On the last rank that is mate — the method's own
   mate, required like any other move of this rule, and the only rule that ever
   ends the game (rule 10 carries the measurement), apart from rule 1's corner
   mate.

8. **Approach.**  Our king is below the king's rank.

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
   - The opposition square counts only under rule 10.

   The walk needs no counting: closing both gaps at once beats closing one,
   and on a shared line a diagonal step opens a gap that a straight step does
   not.  Checked over all 4,096 king-and-target pairs on the board, that is
   exactly the shortest walk in files plus ranks.

   Required, not optional: left free when another step is equally close, our
   king can walk level with the black king on the rank below and never step
   up, and the method then converts 13.5185%.

   At [FEN "8/7k/1R6/8/6K1/8/8/8 w - - 0 1"] our king is already on the right
   side of the black king on the h-file, so it steps to g5, the knight square.
   At [FEN "8/3k4/1R6/8/5K2/8/8/8 w - - 0 1"] it steps to e5, the knight
   square on the right side of the black king on the d-file.

9. **Wait.**  On the king's rank our king steps along it towards the knight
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

10. **The opposition.**  Our king never steps into the opposition, with one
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

   Rule 7's check is what ends the game: on the last rank it is the mate.  With
   our king stepping aside instead of the rook checking, the method converts
   0.0822%, and the little that is left is rule 1's corner mate, which ends
   those games on its own.

## How to verify another engine against this

Give the other system the instructions above and these positions.  Then check
its answers against the reference implementation rather than against this
description of it.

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
./target/release/krk_daniel --daniel --depth=7 --cut=7 qrule < positions.txt
```

The reference binary plays one fixed move per position and predates rules 0 to
2 and 8 to 10 as they now stand, so it is not the method.  What the method allows
comes from `krk_multi`: every move it allows at a position, every line up to
the first cage, and the whole multi-valued audit:

```bash
printf '8/8/8/8/8/4k3/R7/3K4 w - - 0 1\n' | ./target/release/krk_multi moves
./target/release/krk_multi cage-tree '8/8/k7/8/2K5/8/8/3R4 w - - 0 1'
./target/release/krk_multi audit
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
