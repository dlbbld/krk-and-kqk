# The half-board method, written out

The half-board method stated as instructions rather than code.  Everything
needed to produce a move from any position is here: the rules in order and the
constraints that apply to every move.  The quarter-board method is a separate
program and a separate document,
[krk-quarter-board-method.md](krk-quarter-board-method.md).

Current as of 2026-09-26.

## The words

**Fence, cage, depth.**  This method uses **one** of the rook's two lines.  A
rook line — a whole rank or a whole file — with the black king on one side of
it and our king on the other is a **fence**.  The **cage** is the strip of
lines beyond the fence on the black king's side, and its **depth** is the
number of lines in that strip: a fence on rank 7 with the black king above it
is a cage one rank deep.  **Smaller** means fewer lines.  It is **not** a cage
when the black king stands on the rook's line — nothing is cut off — or when
our king stands on that line or beyond it.  A rectangle bounded by *both* rook
lines is the quarter-board method's cage, a different thing.

**An empty edge rank or edge file** is one of the four outer lines — **rank 1,
rank 8, the a-file, the h-file** — with **neither king standing on it**.  No
other line counts: not the b-file, not rank 2, however empty they are.

**The axis you hold.**  A rank cage and a file cage can both be there, and each
gives its own frame, so the axis is settled before any rule is read: a cage on
one axis alone is the axis you hold; with cages on both axes and none held yet
you may take either, and the axis you play that move in is the one you hold
from then on.  Only **Tighten cage**'s switch to a **strictly smaller** cage
changes it.
With no cage you hold nothing, and the next cage starts the hold over.

**The frame.**  With the axis settled, rotate and reflect the board so that
rook line is a *horizontal fence*, the black king *above* it and our king
*below* it — always possible, because that is what a cage is.  The six cage
rules are read in the frame, and the move it gives is played back on the real board.
Everything they name is a line of that one cage: with a **file** cage the
king's rank is a file on the real board, and the black king's file is a rank.

**The king's rank** is the rank just below the fence.  Our king never steps
onto the fence line and never past it, so the king's rank is as far as it goes
— that refuses 6,612 of the 140,976 king steps the king rules look at
(`krk_multi prose-audit`).  Three squares on the king's rank have names:

- **the right side** is the side of the black king away from the edge it is
  nearer to:

  | Black king on file | a | b | c | d | e | f | g | h |
  |---|---|---|---|---|---|---|---|---|
  | its right side, the file | b | c | d | e | d | e | f | g |

- **the knight square**, one file from the black king on the right side;
- **the opposition square**, on the black king's own file.  The kings stand
  **in opposition** when our king is there: the same file, two ranks apart,
  the fence between them.

**The advance square** is the square on the rook's own file, on the rank just
below the black king: the square the rook would push the fence up to.

## The method in short

The whole method on one screen.  It comes in two parts: two rules while there
is **no cage**, six once there is one.

### No cage

**The precondition for both rules is that there is no cage.**  Under it they
split on one question — can a cage be made this move? — so they can never both
apply.  Both move the rook.

1. **Prepare cage.**  No cage can be made: the rook onto an **empty edge rank
   or empty edge file**, any square there where it is not attacked — but with
   the **black king in a corner**, the square it travels **farthest** to reach.
   The rook already on an empty edge rank or edge file: to a corner where it is
   not attacked.
2. **Cage now.**  A cage can be made: the rook to a square it cannot be
   captured on that shuts the black king in — the smallest rank cage or the
   smallest file cage, and which of the two is free.

**From here on there is a cage.**  These two rules need at most **4** White
moves to make one, and 97% of positions need one or none
(`krk_multi cage-time-free`); once it is there the method never loses it — over
the 112,896 states with a cage, no allowed move and reply leaves none
(`krk_multi cage-kept`).

### With a cage

**Every rule below assumes a cage** and is read in the frame of the axis you
hold.  Take the first one that applies.

1. **Tighten cage.**  On the axis you hold, the **smallest cage that axis
   offers**, required; the other axis only when strictly smaller, and then
   optional.  When the axis you hold cannot tighten at all and the other can,
   that move is optional too: take it, or play on with the rules below.
2. **Evade rook.**  The black king attacks the rook: the rook goes to the end
   of the fence **farther from the black king**.
3. **Rook advance square attacked.**  The rook's advance square — its own file,
   the rank just below the black king — is attacked: again the end farther
   from the black king.
4. **Check.**  The kings in opposition: the rook checks.  On the last rank that
   is the mate.
5. **King approach.**  Our king steps onto the king's rank whenever it can, on
   the right side if it can, nearest the black king's file; otherwise it walks
   towards the black king, diagonally when it shares neither line with it.  It
   never steps onto the fence line or past it.
6. **Wait.**  On the king's rank our king steps towards the knight square.  On
   it, or when the next step would be the opposition, the rook goes along the
   fence to the square farthest from the black king, keeping to its own side
   when our king stands between the rook and the black king.

**Rules are named, not numbered, everywhere else in this document**: the two
groups both count from one, so "rule 4" would name two rules.

## What it is worth

Mates from all 175,168 positions, and none needs more than 50 White moves.  The
method leaves four choices free — which cage **Cage now** builds, **Tighten
cage**'s switch to the other axis, **Prepare cage**'s square and **King
approach**'s equally close steps — so every
allowed move is played out and the longest line counts: **average 22.071 moves, longest 47**
(`krk_multi audit-stateful`, which carries the axis held as part of the state,
over the 190,636 states a game can be in).

**Forty-seven is close to fifty.**  Tighten cage's switch is optional, and the
two hints under that rule are what the worst case turns on: taking the switch to a
two-line cage mates in 20.119 on average, longest 41; taking the switch
whenever it is offered, 16.767 and 31.

## The rules in detail

Notes, examples and measurements behind the eight rules.  This section is not
the method — the short list above is — and it will be rewritten once the method
is settled.

### No cage — Prepare cage and Cage now, played on the board

**Both rules stand under one precondition: there is no cage.**  Under it they
split on a single question — can a cage be made this move?  No: Prepare cage.
Yes: Cage now.  So they can never both apply, and neither needs a frame.

A position need not contain a fence at all.  At
[FEN "8/8/8/8/8/8/6k1/K6R w - - 0 1"] there is none in any rotation — our king
stands on the rook's rank, and both kings stand on the same side of the rook's
file — so there is nothing to normalise yet, and Cage now makes the fence: the
rook to e1.

1. **Prepare cage.**  No cage, and none can be made this move: the rook heads
   for an edge it can cage from.

   An **empty edge rank or edge file** means rank 1, rank 8, the a-file or the
   h-file with **neither king on it** — never an inner line such as the b-file
   or rank 2.

   - **The rook is not yet on an empty edge rank or edge file:** it goes onto
     one — any square it can reach **where the black king does not attack it**.
     Among those the **choice is free**.
   - **The rook is already on an empty edge rank or edge file and no cage can
     be made:** it goes
     to a **corner where the black king does not attack it**, free choice among
     those.  From a corner that means another corner, and one is always there:
     whenever the rook stands on a corner with no cage, at least one of that
     corner's own lines is empty, so this is the same clause, not a separate
     one.

   **With the black king in a corner, the rook goes as far as it can.**  Then
   the choice is not free: of the squares on those four lines, the rook takes
   the one **it travels farthest to reach**, counting the squares it passes.  This is
   what avoids a stalemate, and a cornered black king is the only place in the
   method where one could arise at all.

   At [FEN "8/8/8/8/8/8/2R5/k1K5 w - - 0 1"] the rook can enter on rank 8 at c8,
   six squares away, or on the h-file at h2, five squares away; h2 would take
   the black king's last square, so c8 it is.  The next move builds a cage one
   file deep, and the ordinary rules mate in eleven from the start.

   The condition is the black king in a corner, nothing more: it is the one
   thing a player sees without looking at anything else.  Read narrowly — only
   the five positions where a stalemate is actually possible — the method
   measures 22.084 moves on average instead of 22.071, and the same worst case
   (`ENTRY=shape krk_multi audit-stateful`).

   Without this, the method would allow a stalemating move in 40 positions —
   five up to rotation and reflection — and convert 99.9790% instead of
   100.0000%.  Of the 68 stalemate positions with Black to move, nine up to
   rotation and reflection, the method can produce **none**
   (`krk_multi stalemate-census`).

   Nothing else has to be kept in mind here.  "Not attacked" is the whole of it,
   even though the method elsewhere allows the rook onto an attacked square our
   own king defends: on a **corner** that can never happen, because the three
   squares around a corner are mutually adjacent, so the two kings cannot both
   stand next to it; and on an **empty edge line** the method never uses such a
   square either.  Measured over the 4,956 positions where Prepare cage
   decides:
   "not attacked" and "cannot be captured" choose the same corners in all 2,052
   corner positions, and no allowed square anywhere is attacked-but-defended
   (`krk_multi rule3-constraints`).  **There is no stalemate condition here, or
   anywhere in the method:** the farther square above is what makes one
   unnecessary.

   **Always available**, checked exhaustively (`krk_multi rule3-avail`): in
   each of the 4,956 positions where Prepare cage decides, such a move exists;
   of the
   2,052 among them where the rook already stands on an empty edge line or a
   corner,
   every one offers a safe corner; of the 332 with the rook on a corner, every
   one offers another safe corner.

   At [FEN "8/8/8/8/8/1R6/4k3/2K5 w - - 0 1"] rank 1 is not empty — our own king
   stands on it — so the moves are to the a-file, the h-file or rank 8.  At
   [FEN "2k5/8/8/8/8/3K4/8/3R4 w - - 0 1"] the rook already stands on rank 1,
   which is empty, and no cage can be made, so it goes to a corner: a1 or h1.

   The first cage takes at most **4** White moves, and in 97% of positions at
   most one; a mate on the way counts as done (`krk_multi cage-time-free`).

2. **Cage now.**  No cage, and one can be made: build it — the rook to a
   square where it **cannot be captured** and which shuts the black king in.  **Take the
   smallest cage on each axis — the smallest rank cage or the smallest file
   cage; which of the two is free.**  The square need not be one our king
   protects.

   At [FEN "8/8/k7/8/2K5/8/8/3R4 w - - 0 1"] the rook cages the black king from
   b1, one file deep, and from d5, three ranks deep.  Each is the smallest on
   its own axis, so either may be played.  At
   [FEN "3k4/8/8/1K6/8/8/8/7R w - - 0 1"] the rook cages from h6 and h7 on the
   ranks and from c1 on the files: h7 is the smaller rank cage, so the move is
   h7 or c1, never h6.

### With a cage — read in the frame of the axis you hold

1. **Tighten cage.**  With a cage already there, move the rook to make it smaller.

   **Which axis you hold** is settled in the frame section above, before any
   rule is read: one cage, and you hold that axis; two cages and nothing held,
   and you take either, but you hold it afterwards.  The switch below is the
   only way to change it, and it needs a **strictly smaller** cage.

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
   method's own figure, where every allowed choice counts, is 22.071 moves on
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
     is the same hint without the two-line condition: 16.767 on average,
     longest **31** (`AXIS=fast krk_multi audit-stateful`).


2. **Evade rook.**  The black king stands next to the rook: the rook goes to the
   end of the fence **farther from the black king** — the end, not merely a
   square along the way, and the farther of the two when the rook stands
   between them.  The rule asks nothing else: the rook moves away whether or
   not our own king defends it.

   The rook stands between the two ends in 10,024 of the 11,704 positions these
   two rules decide, so "the other end" would name two squares; it never stands
   on the farther end already, and the move is that end in every one of the
   11,704 (`krk_multi prose-audit2`).  At
   [FEN "8/8/8/8/8/8/1R6/K1k5 w - - 0 1"] the fence is the b-file and the black
   king on c1 attacks the rook: the rook goes to b8, not b1, though both are
   ends and both are safe.

3. **Rook advance square attacked.**  The **advance square** is the square on
   the rook's **own file**, on the rank **just below the black king**: the
   square the rook would push the fence up to.  It exists only while the black
   king is more than one rank above the fence; standing on the rank just above
   it, there is nothing to advance to and this rule cannot apply.

   When the advance square is attacked, the rook goes to the end of the fence
   **farther from the black king**, exactly as in Evade rook.

   This rule decides 4,420 positions, and in every one the advance square is
   attacked; a square merely blocked by a king rather than attacked occurs 0
   times (`krk_multi prose-audit`).

   At [FEN "8/8/8/8/8/8/1R6/K2k4 w - - 0 1"] the fence is the b-file, so in the
   frame the rook's own file is rank 2 and the advance square is **c2**, the
   square beside the black king on d1.  The black king attacks it, so the rook
   goes to the far end of the fence: b8.

4. **Check.**  The kings stand in opposition — the same file, two ranks
   apart, the fence between them, which in the frame can only mean our king
   on the king's rank and the black king on the rank just above the fence:
   the rook moves up its own file onto the black king's rank.  On the last rank that is mate — the only mate the
   method plays, and the only rule that ever ends the game: with our king stepping aside instead of the rook checking,
   the method converts 0.0000%.

5. **King approach.**  Our king is below the king's rank — the rank of the
   frame, so a file on the real board when the cage you hold is a file cage.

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
   - The fence line is closed to our king, here and in Wait: the king's rank
     is as far as it goes.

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

6. **Wait.**  On the king's rank our king steps along it towards the knight
   square — through the opposition square when that is the way across, which
   happens when our king starts on the wrong side of the black king.  When it stands on the knight square, or when its next step would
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

The reference binary plays one fixed move per position and predates Cage now,
Tighten cage, King approach and Wait as they now stand, so it is not the method.  What the method allows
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
