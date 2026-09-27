# The half-board method, written out

The half-board method stated as instructions rather than code.  Everything
needed to produce a move from any position is here: the rules in order and the
constraints that apply to every move.

## The words

**Fence, cage, depth.**  This method uses **one** of the rook's two lines.  A
rook line — a whole rank or a whole file — with the black king on one side of
it and our king on the other is a **fence**.  The **cage** is the strip of
lines beyond the fence on the black king's side, and its **depth** is the
number of lines in that strip: a fence on rank 7 with the black king above it
is a cage one rank deep.  **Smaller** means fewer lines.  It is **not** a cage
when the black king stands on the rook's line — nothing is cut off — or when
our king stands on that line or beyond it.

**An empty edge rank or edge file** is one of the four outer lines — **rank 1,
rank 8, the a-file, the h-file** — with **neither king standing on it**.  No
other line counts: not the b-file, not rank 2, however empty they are.

## The method in short

The method comes in three parts: **one check before you start**, then three
rules while there is **no cage**, then six rank instructions or six file
instructions once there is one.

### Quick — the one check at the start

**Look at the starting position once, before anything else.**  If it is of this
kind, play **Q1** and the game is over in three moves; if it is not, Q1 never
becomes relevant again.

The position: the **black king in a corner**; **our king two squares from it
along the corner's own line** — its rank or its file, with one empty square
between the kings; and the **rook on the line beside that one**, level with our
king or further from the corner.  There are 48 such positions, six up to
rotation and reflection.

- **Q1 The corner mate.**  The kings share a line — the corner's rank or its
  file.  Move the rook **two lines further from that line**, along the line it
  stands on: if the kings share a **file**, the rook moves along its **rank**; if
  they share a **rank**, along its **file**.  The black king now has exactly
  **one** legal move, out of the corner along the edge.  Bring the rook **one
  line back** the same way.  Again the black king has exactly **one** legal move,
  back into the corner.  Now move the rook onto the black king's **other** edge
  line, the one the kings do **not** share: if the kings share a file, onto the
  black king's **rank**; if they share a rank, onto the black king's **file**.
  That is mate.

At [FEN "k7/8/K7/8/8/1R6/8/8 w - - 0 1"] the kings stand on the a-file with a7
between them and the rook on the b-file: the rook goes to the d-file, the black
king must go to b8, the rook comes back to the c-file, the black king must return
to a8, and the rook mates on the 8th rank — the black king's rank, because the
kings share a file.  **The other edge line is not mate.**  Taking the rook to the
a-file instead is legal in 40 of the 48 positions and mates in none of them, which
is why the last step names the line the kings do not share
(review01 finding 2).  Without Q1 the instructions below have
no good move here at all: their words build the one-line cage that **stalemates**,
and that is the whole reason Q1 exists.

**Then forget it.**  These instructions can never produce such a position: over
every move they allow, from every position, against every reply, it arises **0**
times.  So Q1 is checked once, at the start, and never again — and if a position
that looks like a stage of the mate turns up later, treat it with the ordinary
instructions like any other.

**And with Q1 done, stalemate is not your problem again.**  Over every position
left to P and C there is not one where these rules allow a move that stalemates.
That is why nothing below mentions stalemate, and why **P3** may shut the black
king into a one-line cage without a second thought.

### How to perform the instructions

Check **Q1** once, before the first move.  After that, on each White turn, use
**P1–P3** if there is no cage.  Once there is a cage, use **CR1–CR6** for rank
play or **CF1–CF6** for file play, as chosen in C.

In each set, **start at the first rule and take the first rule that applies
and can be executed**.  Follow any explicit instruction to continue to another
rule, and play one White move.  After each Black move, start again from the
beginning of the set that now applies, rather than continuing where you left
off.  The rules are designed always to offer at least one move.

### P — no cage yet

**The precondition for all three rules is that there is no cage.**  P1 and P2
apply when no cage can be made; P3 applies when a cage can be made.  P1 and P2
are separated by whether the rook is already on an empty edge rank or file.

- **P1 Enter an edge line.**  No cage can be made, and the rook is not on an
  empty edge rank or file: move it to any square on one where the black king
  does not attack it.  Among those the choice is free.
- **P2 Go to a corner.**  No cage can be made, and the rook is already on an
  empty edge rank or file—or is already on a corner: move it to a corner where
  the black king does not attack it.
- **P3 Cage now.**  A cage can be made: the rook to a square it cannot be
  captured on that shuts the black king in — the smallest rank cage or the
  smallest file cage, and which of the two is free.

**From here on there is a cage.**  These three rules need at most **4** White
moves to make one, and 97% of positions need one or no moves to accomplish the
cage.

### C — the cage is there

**Every rule below assumes a cage.  First settle which axis you play.**  A
rank cage exists only when the kings are on opposite sides of the rook's
rank; a file cage exists only when they are on opposite sides of its file.
A cage you could make with a rook move is not yet an existing cage.

With a rank-only cage, choose rank play; with a file-only cage, choose file
play.  With both cages and no axis chosen yet, choose either, even if one
cage can still be tightened.  **P3 does not commit you to an axis:** apply
this choice at the start of your next turn after P3 and Black's reply.
Once you have chosen, keep that choice unless you take the optional switch
in CR1 or CF1.  That switch is available on your first turn after P3 too.

**If you have chosen rank play, follow CR1–CR6 below.  If you have chosen file
play, follow CF1–CF6.**

#### Rank instructions — CR1–CR6

- **CR1 Tighten cage.**  If you can tighten the rank cage by moving the rook to
  a square the black king does not attack, do so — **as far as possible**.
  Instead, you may move the rook to make the smallest available file cage,
  provided it is **strictly smaller than the smallest rank cage you could
  reach this move**.  If the rank cage cannot be tightened, compare with its
  current depth.  **If there is already a file cage, the move must also make it
  strictly smaller than it is now**: moving the rook along a fence that is
  already in place is not a switch.  This switch is optional; the rook must not
  be capturable on its new square.  If you switch, follow the **file
  instructions**, starting at **CF1 on your next turn**.  If you cannot tighten
  and decline the switch, continue with CR2 below.
- **CR2 Tighten cage square attacked.**  The rook could move one square to
  tighten the cage, but it would then be attacked.  In this case, again move
  the rook to the end of the rank farther from the black king.
- **CR3 Evade rook.**  The black king attacks the rook (it does not matter
  whether our own king guards it or not): the rook goes to the end of the rank
  **farther from the black king**.
- **CR4 Check.**  The kings stand on the same file, two ranks apart, with the
  fence between them: the rook moves along its file onto the black king's
  rank to check.  If that is rank 1 or rank 8, it is mate.
- **CR5 King approach.**  Determine the target square: on the rank immediately
  next to the fence **on our king's side**, a knight's move from the black
  king, towards file h if Black is on files a–d, or towards file a if Black
  is on files e–h.

  If our king is not already on the target square, move it towards
  that square: along the target's file when our king is on that file, along
  the target's rank when our king is on that rank, and diagonally otherwise.

  **Note — a consequence, not an instruction:** By following the instructions,
  our king never steps onto the fence line or past it.
- **CR6 Wait.**  Our king stands on the target square **defined in CR5**, and the
  rook makes a waiting move along its rank.

  **If our king's file is between the rook's file and the black king's file**,
  the rook moves to the square farthest from the black king that it can reach on
  **our king's side** of the black king's file.  **Otherwise** it moves to the
  square farthest from the black king that it can reach along the rank, either
  side.  The square it stands on does not count: if the rook is already the
  farthest, it moves to the next square in.

#### File instructions — CF1–CF6

- **CF1 Tighten cage.**  If you can tighten the file cage by moving the rook to
  a square the black king does not attack, do so — **as far as possible**.
  Instead, you may move the rook to make the smallest available rank cage,
  provided it is **strictly smaller than the smallest file cage you could
  reach this move**.  If the file cage cannot be tightened, compare with its
  current depth.  **If there is already a rank cage, the move must also make it
  strictly smaller than it is now**: moving the rook along a fence that is
  already in place is not a switch.  This switch is optional; the rook must not
  be capturable on its new square.  If you switch, follow the **rank
  instructions**, starting at **CR1 on your next turn**.  If you cannot tighten
  and decline the switch, continue with CF2 below.
- **CF2 Tighten cage square attacked.**  The rook could move one square to
  tighten the cage, but it would then be attacked.  In this case, again move
  the rook to the end of the file farther from the black king.
- **CF3 Evade rook.**  The black king attacks the rook (it does not matter
  whether our own king guards it or not): the rook goes to the end of the file
  **farther from the black king**.
- **CF4 Check.**  The kings stand on the same rank, two files apart, with the
  fence between them: the rook moves along its rank onto the black king's
  file to check.  If that is the a-file or the h-file, it is mate.
- **CF5 King approach.**  Determine the target square: on the file immediately
  next to the fence **on our king's side**, a knight's move from the black
  king, towards rank 8 if Black is on ranks 1–4, or towards rank 1 if Black
  is on ranks 5–8.

  If our king is not already on the target square, move it towards
  that square: along the target's rank when our king is on that rank, along
  the target's file when our king is on that file, and diagonally otherwise.

  **Note — a consequence, not an instruction:** By following the instructions,
  our king never steps onto the fence line or past it.
- **CF6 Wait.**  Our king stands on the target square **defined in CF5**, and the
  rook makes a waiting move along its file.

  **If our king's rank is between the rook's rank and the black king's rank**,
  the rook moves to the square farthest from the black king that it can reach on
  **our king's side** of the black king's rank.  **Otherwise** it moves to the
  square farthest from the black king that it can reach along the file, either
  side.  The square it stands on does not count: if the rook is already the
  farthest, it moves to the next square in.

**The labels are how the rules are referred to**: **Q** for the one check at the
start, **P** for the three prepare rules, **CR** for the six rank instructions,
and **CF** for the six file instructions.  Each group counts from one; always
include its letters.

## What it is worth

**Verification status:** the figures below measure **these instructions**.
Daniel ruled on 2026-09-27 that the written method is the method: the program's
king approach was changed to follow CR5/CF5 (`KING=side3f` restores the old
reading), **Q1** was added as the one check at the start, and **P1**'s
farthest-travel proviso was withdrawn (`ENTRY=proviso` restores it).  Every figure
published before that date was measured on the older readings.

The method mates from **every** position and none needs more than 50 White moves,
and it comes in two pieces that are proved separately.

**Q1** owns the 48 positions of its shape.  From each of them it mates in exactly
**three** moves, and Black has exactly one legal reply after the first move, one
after the second and none after the third — so the series needs nothing from the
rest of the method (`krk_multi corner-series`).  Play can never produce one of
those positions: **0** over every move the instructions allow, every position and
every reply (`krk_multi stale-entry`).

**P and C** own the other 175,120.  They leave choices free — which cage **P3**
builds, **CR1/CF1**'s switch to the other axis, **P1**'s edge square and **P2**'s
corner — so every allowed move is played out against every defence and the longest
line counts: **average 21.817 moves, longest 47**
(`krk_multi audit-stateful`, which carries the axis held as part of the state, over
the 190,520 states a game can be in; `krk_multi audit` is the stateless
cross-check, 175,120 positions, mean 21.409, worst 47).

**And the words and the program now agree everywhere.**  These instructions were
transcribed into code once more, from the words alone, and over all 275,472 states
the two allow **exactly the same moves — 0 differences** (`krk_multi prose-cmp`).
That was not true this morning, and what closed it was Daniel's ruling on what
"make the smallest available cage" means.

**The instructions carry no stalemate condition, and need none.**  Of the 68
stalemate positions with Black to move, nine up to rotation and reflection, these
rules can produce **0** (`krk_multi stalemate-census`).  That was the reason P1
once had a corner proviso; Q1 replaced it.

The preparation instructions do not guarantee a rank cage.  A file cage can be
the cage they produce, so anyone learning the method must also be comfortable
playing the file instructions CF1–CF6; there is no way to avoid that
version of the method.  Rank play may feel more natural geometrically because
it runs up and down the board, whereas file play runs to the left or right.

**Forty-seven is close to fifty.**  CR1/CF1's switch is optional, and the two hints
under that rule are what the worst case turns on: taking an offered switch to a
two-line cage mates in **19.249** on average, longest **39**
(`AXIS=narrow krk_multi audit-stateful`, 189,968 states); taking the switch
whenever it is offered, **16.648** and **31** (`AXIS=fast`, 188,776 states).

The two-line figures published before 2026-09-28 — 19.804 and 41 — measured
something else: a stateless solver that keeps no axis memory, and a switch that
fired even where the method offers none.  Review01 finding 1 caught it; both hints
are now measured on the stateful policy, and the two-line hint only ever takes a
switch the rules themselves offer.

## The rules in detail

Notes, examples and measurements behind the preparation and cage rules.  This
section is not the method — the short list above is — and it will be rewritten
once the method is settled.

### P — Enter an edge line, Go to a corner, and Cage now

**All three rules stand under one precondition: there is no cage.**  P1 and P2
apply when no cage can be made; P1 applies when the rook is not on an empty edge
rank or file, and P2 when it is already there or on a corner.  P3 applies when
a cage can be made.  The three rules are therefore mutually exclusive.

A position need not contain a fence at all.  At
[FEN "8/8/8/8/8/8/6k1/K6R w - - 0 1"] there is none in any rotation — our king
stands on the rook's rank, and both kings stand on the same side of the rook's
file — so there is nothing to normalise yet, and Cage now makes the fence: the
rook to e1.

- **P1 Enter an edge line.**  No cage, none can be made this move, and the rook
  is not on an empty edge rank or file: it heads for an edge it can cage from.

  An **empty edge rank or edge file** means rank 1, rank 8, the a-file or the
  h-file with **neither king on it** — never an inner line such as the b-file
  or rank 2.

  - **The rook is not yet on an empty edge rank or edge file:** it goes onto
    one — any square it can reach **where the black king does not attack it**.
    Among those the **choice is free**.
  **P1 has no corner case any more** (Daniel, 2026-09-27).  It used to take the
  edge-line square the rook travelled farthest to reach whenever the black king
  stood in a corner, which kept it out of a stalemate in 40 positions.  **Q1**
  now owns all 48 positions where that could happen, and play cannot reach one of
  them, so the proviso has nothing left to do and P1's choice is simply free.
  `ENTRY=proviso` restores it, which is what every figure published before that
  date was measured on.

- **P2 Go to a corner.**  No cage can be made, and the rook is already on an
  empty edge rank or file—or is already on a corner: move it to a **corner
  where the black king does not attack it**, free choice among those.  From a
  corner that means another corner, and one is always there.

  **Always available**, checked exhaustively (`krk_multi rule3-avail`): every
  P2 position offers a safe corner; every position with the rook on a corner
  offers another safe corner.  The P1/P2 preparation scope is **4,908**
  positions — 4,956 before **Q1** took its 48 (review01 finding 5).  On corners, "not attacked" and "cannot be captured" choose the
  same squares, and no allowed square is attacked-but-defended
  (`krk_multi rule3-constraints`).

  At [FEN "8/8/8/8/8/1R6/4k3/2K5 w - - 0 1"] rank 1 is not empty — our own
  king stands on it — so P1 uses the a-file, h-file or rank 8.  At
  [FEN "2k5/8/8/8/8/3K4/8/3R4 w - - 0 1"] the rook is already on empty rank
  1, so P2 sends it to a1 or h1.

  The first cage takes at most **4** White moves, and in 97% of positions at
  most one; a mate on the way counts as done (`krk_multi cage-time-free`).

- **P3 Cage now.**  No cage, and one can be made: build it — the rook to a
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

### C — notes on rank and file play

- **CR1 / CF1 Tighten cage.**  In rank play, if you can tighten the rank cage
  by moving the rook to a square the black king does not attack, do so — as
  far as possible.
  Switching instead to a strictly smaller file cage is optional.

  **Which axis you hold** is settled at the start of section C, before any
  rule is read: one cage, and you hold that axis; two cages and nothing held,
  and you choose whether to play the ranks or the files.  Keep that choice.
  The switch below is the only way to change it, and it needs a **strictly
  smaller** cage.

  - **Tightening the rank cage by moving the rook to a square the black king
    does not attack** is **required** whenever it is available, unless you
    take the optional switch below.  It goes **as far as it will go**: the
    smallest rank cage available, not merely a smaller one.
    In a game that is one line, or two when the
    tightening square was unsafe a move earlier and the black king gained a
    line for free; never more (`krk_multi tighten-steps-play`).  From a
    position set up out of nothing the rook can start far away, and then a
    single tightening gains up to five lines.
  - **Switching to a file cage is optional**, and is on offer only when that
    cage is **strictly smaller than the smallest rank cage available this
    move**.  Equal size is not smaller: keep playing the rank cage.  After
    switching, start with CF1 on your next turn.  In file play the reverse
    switch takes you to CR1 on your next turn.
  - If the rank cage cannot be tightened, you may still switch to a file cage
    strictly smaller than the current rank cage, or decline it and play on.
  - **Smaller than what, exactly** (Daniel, 2026-09-27).  Than the smallest cage
    the axis you hold can reach this move — and, when the other axis already has
    a cage, than **that cage as it stands**.  A rook move along a fence already
    in place changes no depth, so it is not a switch: at
    [FEN "8/8/8/8/8/3k4/2R5/K7 w - - 0 1"] the rook is attacked and both cages
    are already as tight as they can be, so Evade decides and the only moves are
    the far ends, the rook to h2 in rank play and to c8 in file play.  At
    [FEN "8/8/8/8/8/4k3/1R6/K7 w - - 0 1"] holding the ranks, the rook to c2
    turns a six-file cage into a five-file one and **is** a valid optional
    switch.  `SWITCH=loose` restores the reading that confused the two, which the
    program carried until that day - `SWITCH=loose` differs from the rules as
    they now read in **9,144** states (review01 finding 3).

  **The two hints below are not rules.  The method allows every choice; a
  smaller cage does not always mean fewer moves to mate from an individual
  position.**  The
  method's own figure, where every allowed choice counts, is 21.817 moves on
  average and 47 at worst — close enough to fifty that a single inaccuracy
  can cost the game.

  - **Take the switch to a two-line cage.**  Holding a cage deeper than two
    lines, with a cage of exactly two lines **offered by CR1/CF1's switch** on the
    other axis — the black king one line from the edge — take it: **19.249** on
    average, longest **39**, so eleven moves of reserve against the fifty
    (`AXIS=narrow krk_multi audit-stateful`, 189,968 states).  The hint is
    restricted to switches the rules themselves offer; measured without that
    restriction, and on a solver with no axis memory, it read 19.804 and 41 until
    review01 finding 1 caught both mistakes on 2026-09-28.  At
    [FEN "8/8/8/8/8/6k1/R7/4K3 w - - 0 1"] the rook holds a six-rank cage and
    the black king stands on the g-file, one file from the edge, so the rook
    goes to f2 and the cage is two files deep.
  - **Take the smaller cage on the other axis whenever it is offered.**  That
    is the same hint without the two-line condition: 16.648 on average,
    longest **31** (`AXIS=fast krk_multi audit-stateful`).


- **CR2 / CF2 Tighten cage square attacked.**  In rank play, the rook could
  move one square to tighten the cage, but it would then be attacked.  In this
  case, again move the rook to the end of the rank farther from the black king.

  The **advance square** is the square on
  the rook's **own file**, on the rank **just below the black king**: the
  square the rook would push the fence up to.  It exists only while the black
  king is more than one rank above the fence; standing on the rank just above
  it, there is nothing to advance to and this rule cannot apply.

  This rule decides 4,420 positions, and in every one the advance square is
  attacked; a square merely blocked by a king rather than attacked occurs 0
  times (`krk_multi prose-audit`).

  At [FEN "8/8/8/8/8/8/1R6/K2k4 w - - 0 1"] the fence is the b-file.  The
  rook's own line is rank 2, and the tightening square is **c2**, beside the
  black king on d1.  The black king attacks it, so the rook goes to the far
  end of the file: b8 (CF2).

- **CR3 / CF3 Evade rook.**  In rank play, the black king stands next to the
  rook: the rook goes to the end of the rank **farther from the black king** — the end, not merely a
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

- **CR4 / CF4 Check.**  In rank play, the kings stand in opposition: the same
  file, two ranks apart, with the fence between them.  With Black above the
  fence, our king is on the rank
  just below the fence and the black king is just above it; the rook moves up
  its own file onto the black king's rank.  On the last rank that is mate — the only
  mate the **ordinary** rules play, and the only one of them that ever ends the
  game: with our king stepping aside instead of the rook checking, they convert
  0.0000%.  **Q1** also ends in mate, by its own third move
  (review01 finding 5).

- **CR5 / CF5 King approach.**  In rank play, determine the **target square**:
  on the rank immediately next to the fence on our king's side, a knight's
  move from the black king, towards file h if Black is on files a–d, or
  towards file a if Black is on files e–h.

  If our king is not already on the target square, move it towards
  that square:

  - on the target's file, move along that file;
  - on the target's rank, move along that rank;
  - otherwise, move diagonally towards the target.

  When our king stands on the target square, CR5 ends and CR6 applies.

  **Note — a consequence, not an instruction:** By following the instructions,
  our king never steps onto the fence line or past it.

  For example, at [FEN "8/2k5/R7/1K6/8/8/8/8 w - - 0 1"] the fence is rank 6, so
  the target is **d5**; our king already stands on the target's rank and steps
  along it towards the target.

- **CR6 / CF6 Wait.**  The target square is defined in CR5 for rank play and
  CF5 for file play.  On that square, the rook makes the **waiting move** along
  the fence, and the condition comes first:

  **When our king stands between the rook and the black king** — its file
  between theirs in rank play, its rank between theirs in file play — the rook
  keeps to **our king's side** and goes to the square farthest from the black
  king on that side, never across.  **Otherwise** it goes to the square farthest
  from the black king along the whole line.

  **The square the rook stands on does not count.**  It has to move, so if it is
  already the farthest, it goes to the next square in — that is the second
  example below.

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

The reference binary plays one fixed move per position and predates the current
P1–P3 preparation split and the current tightening, waiting and checking rules,
so it is not the method.  What the method allows
comes from `krk_multi`: every move it allows at a position, every line up to
the first cage, and the whole multi-valued audit:

```bash
printf '8/8/8/8/8/4k3/R7/3K4 w - - 0 1\n' | ./target/release/krk_multi stateful-acts 0
./target/release/krk_multi cage-tree '8/8/k7/8/2K5/8/8/3R4 w - - 0 1'
./target/release/krk_multi audit-stateful
```

For `stateful-acts`, use `0` when no axis has yet been chosen, `1` when already
playing ranks, and `2` when already playing files.  The older `audit` command
does not carry the player's axis choice and is not the audit quoted above.

## What this document cannot promise

**Prose can be read more than one way**, and several of these rules took three
attempts to state correctly — the confinement rule was published for weeks under a
heading that described something different from what actually fired.

That is no longer only a worry, because two independent readings now exist.  These
words were transcribed into code once from the project's own helpers, and once more
by a reviewer working from coordinates alone, without this repository's frame
transforms, cage recognition or move generation.  Between them they found one hole —
**P3** allowing a cage that stalemates, which is what **Q1** was added for — and
one place where the program was looser than the words, CR1/CF1's switch, now fixed.

**As things stand, all three agree.**  Over the 275,472 states of position plus
axis held, the program, the in-repository transcription and the reviewer's
coordinate reading allow **exactly the same moves — 0 differences**.  The
measurements, the places where a reading had to be chosen, and the claims of mine
that these checks killed are in
[krk-half-board-prose-vs-program.md](krk-half-board-prose-vs-program.md); the
reviewer's own report and artifacts are in [../review](../review).

So expect a *fourth* reader to diverge somewhere still, and treat each divergence as
a question about which side is wrong.  That is the useful outcome: every place the
wording is loose enough for a careful reader to go elsewhere is a place the method
is not yet properly stated.
