# The quarter-board method

The method stated as instructions.  Everything needed to produce a move from any
position is here: the two checks before the first move, the cage, the constraints
that apply to every move, and the rules in order.

**What it achieves**, with every undecided choice free — every allowed move at
every step, against every defence:

    100.0000% of 175,168 positions    mean 21.683 White moves    worst 32

In 12,972 of those positions the rules allow more than one move, as many as six,
and the choice among them is free: whichever is played, the method still mates.

The shipped program `krk_daniel --quarter` plays one fixed move per position and
mates from all 175,168 at mean 21.006, worst 32.  The multi-valued figure above is
the method; the program is one way of playing it.

## Quick — the two checks before the first move

Before your first move, check **Q1** and **Q2**.  If one applies, play its whole
sequence to mate; Black has exactly one legal reply after each move.  Otherwise use
the ordinary rules below.  **Do not check Quick again during play**, and do not
restart it or apply the ordinary rules between its steps — some Quick moves leave
the rook unprotected but uncapturable.

Of the 175,168 starting positions, Quick owns **68**: Q1 56 and Q2 12.  The
ordinary rules own the other 175,100.

Q2's twelve shapes cannot arise during play, so checking it once is enough.  Q1's
fifty-six can: play reaches one 192 times, into 32 of them.  The ordinary rules
handle those occurrences themselves, which is why Quick is not checked again.

### Q1 — the kings share the corner's rank or file

The black king is in a corner.  Our king is two squares from it along the corner's
rank or file, with one empty square between them.  The rook is on the adjacent line,
on **any line except the black king's own**.

**The kings share a rank:**

1. The rook along its file, **one rank farther from the rank the two kings stand on**.
2. The rook along its rank, **one file farther from the black king's file**.  If that
   would leave the board, one file the other way.
3. The rook along its rank onto the **black king's file**.  Mate.

**The kings share a file:**

1. The rook along its rank, **one file farther from the file the two kings stand on**.
2. The rook along its file, **one rank farther from the black king's rank**.  If that
   would leave the board, one rank the other way.
3. The rook along its file onto the **black king's rank**.  Mate.

Our king does not move.  All 56 mate in exactly three.

### Q2 — the rook is one file and one rank inward from the corner

The black king is in a corner and the rook stands one file and one rank towards the
middle of the board from it.  Three cases, by where our king is.

**Our king on the rook's file, two ranks from the black king:**

1. The rook along its rank, **two files farther from the black king's file**.
2. The rook along its file onto the **black king's rank**.  Mate.

**Our king on the rook's rank, two files from the black king:**

1. The rook along its file, **two ranks farther from the black king's rank**.
2. The rook along its rank onto the **black king's file**.  Mate.

**Our king two files and two ranks from the black king:**

1. The rook along its rank onto **our king's file**.
2. Our king along its rank onto the **black king's file**.
3. The rook along its file onto the **black king's rank**.  Mate.

The rook moves first in the third case.  Moving our king first stalemates Black.

Eight of the twelve mate in two, the four of the third case in three.

## The cage — the rectangle between both of the rook's lines

**This method uses BOTH of the rook's lines.**  They cut the board into four
rectangles; the **cage** is the rectangle containing the black king, and its
**size** is the number of squares in it.  A rook on d5 with the black king on
b7 shuts it into the rectangle of the files a to c and the ranks 6 to 8:
three by three, nine squares.

It is **not** a cage if any of these hold:

- **the black king stands on the rook's file or on its rank** — nothing is cut
  off;
- **our king is inside the rectangle** — it is not a cage if we are in it;
- **our king stands on the rook's line between the rook and the black king** —
  it blocks the line, so that wall has a hole in it.  At
  [FEN "8/8/8/8/k7/8/1K6/1R6 w - - 0 1"] the a-file above the rook is no cage,
  because our own king on b2 stands in the rook's way and b4 is free to the
  black king.

The half-board method's cage is a different thing: one rook line as a fence,
and the strip of lines beyond it.  See
[krk-half-board-method.md](krk-half-board-method.md).

## The rules, in the order the program plays them

**Nine rules decide positions.**  Thirteen are named in the program; four of
them never decide anything in the shipped configuration and are listed at the
end with the control each sits behind.  The count beside each rule is from the
`qrule` census, which is the authority on what DECIDED a position — the `full`
census counts CONSULTATIONS and its totals exceed 175,168, because a rule can be
consulted, find nothing, and fall through.  The nine counts sum to exactly
175,168.

Under the method **as ruled** the eight other counts are the same, and only the
waiting move's differs: it decides **72** there rather than 84.  Those nine sum to
175,156, and the remaining twelve are the Quick roots no ordinary rule answers —
all twelve, checked, not merely counted (`krk_multi rule-ties`).  Any figure about
a rule's FREE CHOICE has to be taken from the ruled method, never from the shipped
census, because that is the configuration the freedom belongs to.

On each White turn, **take the first rule that applies and can be executed**,
and play one White move.  After each Black move start again from the first rule.

### The constraints, which apply to every move of every rule

These are not rules in the list; they are the filter every candidate move passes
through, and they are why a rule can be consulted and still decide nothing.

1. **The rook may never be capturable.**  The rook may not move to a square the
   black king attacks unless our own king defends it.  It MAY stand on a square
   the black king attacks when our king defends it: at
   [FEN "8/8/8/7k/R7/5K2/8/8 w - - 0 1"] the square g4 is attacked from h5 and
   defended from f3, so the rook may stand there.
2. **Never stalemate.**
3. **While the black king is confined to a single line, our own king never steps
   onto that line.**
4. **A king move never leaves the rook unguarded.**  This applies to the king
   rules only, not to the rook's waiting move: the waiting move needs the rook to
   be safe, not guarded.
5. **Our king never steps onto a square of the rook's cage.**

### There is no tie-break

Where a rule's own keys leave two moves equal, **either may be played**.

### 1 — The check, which is the mate — 1,512

The method plays only the two mates its own geometry gives; it never searches for
a mate.

- **1,176** — the kings stand in **opposition**: on the same line, two squares
  apart, with the black king on the last line.  The rook moves along its own line
  onto the black king's edge line.
- **336** — the black king is in a **corner** and our king is a **knight's move**
  from it, covering two of the three flight squares.  The rook checks along the
  edge line carrying the third.

Of the 1,512, the method **as ruled** reaches **220**, by 768 transitions
(`krk_multi mate-entry`); the rest are starting positions you can be handed but
never reach.  The 140 this document used to give — 116 of the first shape and 24 of
the second — is the shipped single-valued map, whose action set is narrower, and no
mode here reproduces it; the ruled method is the method, so 220 is the figure.

The first shape is the half-board method's **Check** rule word for word; the
second is the shape its **Q1** mates into.

Both shapes, one game each:

```
[Event "KRK method - mate in 1 white moves"]
[Site "krk_daniel, exhaustive audit"]
[Round "7"]
[White "the quarter method"]
[Black "the defence that holds out longest"]
[Result "1-0"]
[Annotator "krk_daniel source:26f9c7a9a22c803e (verified) binary-sha256:fd88184605632e22 (observed, unverified)"]
[Opening "flags: --quarter --depth=7 --cut=7 | control flags: (none) | env: (none)"]
[Variant "From Position"]
[SetUp "1"]
[FEN "8/8/8/8/8/1R6/8/k1K5 w - - 0 1"]

1. Ra3# 1-0
```

```
[Event "KRK method - mate in 1 white moves"]
[Site "krk_daniel, exhaustive audit"]
[Round "6"]
[White "the quarter method"]
[Black "the defence that holds out longest"]
[Result "1-0"]
[Annotator "krk_daniel source:26f9c7a9a22c803e (verified) binary-sha256:fd88184605632e22 (observed, unverified)"]
[Opening "flags: --quarter --depth=7 --cut=7 | control flags: (none) | env: (none)"]
[Variant "From Position"]
[SetUp "1"]
[FEN "8/8/8/8/8/1R6/2K5/k7 w - - 0 1"]

1. Ra3# 1-0
```

The ruling that made this a rule rather than a search, and the two lines it
was checked on, are in *Rule 1 — the check, which is the mate* below.

### 2 — Setup: the protected square — 81,384

**While the rook is not standing next to our own king**, move the ROOK to a
square our king protects, making the **smallest cage**.  Among squares that cage
equally, **any of them may be played**.

*(In 17,760 of this rule's 81,384 decisions NO protected square makes a cage at
all, and there the words "making the smallest cage" describe nothing: the program
scores a non-caging square as a tie, so every protected square is allowed.  From
[FEN "8/8/8/8/8/1k6/8/K1R5 w - - 0 1"] that is the whole of the rule.  What a
reader needs is the rule stated for both cases; `krk_multi setupcage` is the
count.)*

**A worked line from the position where this rule decides**, against the
defence that holds out longest:

```
[Event "KRK method - mate in 10 white moves"]
[Site "krk_daniel, exhaustive audit"]
[Round "1"]
[White "the quarter method"]
[Black "the defence that holds out longest"]
[Result "1-0"]
[Annotator "krk_daniel source:26f9c7a9a22c803e (verified) binary-sha256:fd88184605632e22 (observed, unverified)"]
[Opening "flags: --quarter --depth=7 --cut=7 | control flags: (none) | env: (none)"]
[Variant "From Position"]
[SetUp "1"]
[FEN "8/8/8/8/8/8/R7/2K1k3 w - - 0 1"]

1. Rd2 Kf1 2. Kc2 Ke1 3. Kd3 Kf1 4. Re2 Kg1 5. Ke3 Kf1 6. Kf3 Kg1 7. Rf2 Kh1 8. Kg3 Kg1 9. Rf3 Kh1 10. Rf1# 1-0
```

### 2f — Setup fallback: the file-then-rank route — 72,640

When no protected square can be reached in one rook move, take **two**.  The
target squares, in order: the square on our king's file **towards the centre**,
then the **two squares beside our king**.  The rook moves **along the file
first**.  The choice **between the two side squares is FREE** — either may be played.

**A worked line from the position where this rule decides**, against the
defence that holds out longest:

```
[Event "KRK method - mate in 10 white moves"]
[Site "krk_daniel, exhaustive audit"]
[Round "2"]
[White "the quarter method"]
[Black "the defence that holds out longest"]
[Result "1-0"]
[Annotator "krk_daniel source:26f9c7a9a22c803e (verified) binary-sha256:fd88184605632e22 (observed, unverified)"]
[Opening "flags: --quarter --depth=7 --cut=7 | control flags: (none) | env: (none)"]
[Variant "From Position"]
[SetUp "1"]
[FEN "8/8/8/8/8/R7/8/2K1k3 w - - 0 1"]

1. Ra2 Kf1 2. Rd2 Ke1 3. Kc2 Kf1 4. Kd3 Ke1 5. Ke3 Kf1 6. Re2 Kg1 7. Rf2 Kh1 8. Kf3 Kg1 9. Kg3 Kh1 10. Rf1# 1-0
```

### 2s — Same line: the rook steps off it — 472

**The rook, our king and the black king all on one rank — or all on one file —
is not a cage and cannot be shrunk.**  The rook steps **one square sideways off
the shared line, away from the edge the black king is nearer to**, so the black
king is shut between the rook and that edge.  On an edge line there is only one
way to go.

**A worked line from the position where this rule decides**, against the
defence that holds out longest:

```
[Event "KRK method - mate in 10 white moves"]
[Site "krk_daniel, exhaustive audit"]
[Round "3"]
[White "the quarter method"]
[Black "the defence that holds out longest"]
[Result "1-0"]
[Annotator "krk_daniel source:26f9c7a9a22c803e (verified) binary-sha256:fd88184605632e22 (observed, unverified)"]
[Opening "flags: --quarter --depth=7 --cut=7 | control flags: (none) | env: (none)"]
[Variant "From Position"]
[SetUp "1"]
[FEN "8/8/8/8/8/8/8/1RK1k3 w - - 0 1"]

1. Rb2 Kf1 2. Rd2 Ke1 3. Kc2 Kf1 4. Kd3 Ke1 5. Ke3 Kf1 6. Re2 Kg1 7. Rf2 Kh1 8. Kf3 Kg1 9. Kg3 Kh1 10. Rf1# 1-0
```

### 3 — Cage creation — 5,964

**There is no cage, and the rook can reach a square our king protects that makes
one.**  Do it.  **Any** cage it can make may be played.

**A worked line from the position where this rule decides**, against the
defence that holds out longest:

```
[Event "KRK method - mate in 10 white moves"]
[Site "krk_daniel, exhaustive audit"]
[Round "4"]
[White "the quarter method"]
[Black "the defence that holds out longest"]
[Result "1-0"]
[Annotator "krk_daniel source:26f9c7a9a22c803e (verified) binary-sha256:fd88184605632e22 (observed, unverified)"]
[Opening "flags: --quarter --depth=7 --cut=7 | control flags: (none) | env: (none)"]
[Variant "From Position"]
[SetUp "1"]
[FEN "8/8/8/8/8/8/1R6/2K1k3 w - - 0 1"]

1. Rd2 Kf1 2. Kc2 Ke1 3. Kd3 Kf1 4. Re2 Kg1 5. Ke3 Kf1 6. Kf3 Kg1 7. Rf2 Kh1 8. Kg3 Kg1 9. Rf3 Kh1 10. Rf1# 1-0
```

### 4 — Shrink — 8,712

**The rook moves to a square our own king stands next to, making the cage
strictly smaller.**  **Any** such move may be played.  "Staying protected" is
literal: the destination must be adjacent to our king, and that is the whole of
the requirement.

*(What the program measures is the BOX — the rectangle the rook's two lines cut
out, with no check that it is a cage — not the cage.  The two return the same
number wherever a cage exists, and the rules that reach the no-cage positions
first, cage creation and the same-line rule, mean the difference never decides:
`QSHRINK=cage` measures the cage throughout and changes 0 of 175,168 moves.)*

A check is never a shrink, and that needs no clause: a check means the black king
stands on one of the rook's lines, and a cage requires that it does not.
**A worked line from the position where this rule decides**, against the
defence that holds out longest:

```
[Event "KRK method - mate in 10 white moves"]
[Site "krk_daniel, exhaustive audit"]
[Round "5"]
[White "the quarter method"]
[Black "the defence that holds out longest"]
[Result "1-0"]
[Annotator "krk_daniel source:26f9c7a9a22c803e (verified) binary-sha256:fd88184605632e22 (observed, unverified)"]
[Opening "flags: --quarter --depth=7 --cut=7 | control flags: (none) | env: (none)"]
[Variant "From Position"]
[SetUp "1"]
[FEN "8/8/8/8/8/8/2R5/2K1k3 w - - 0 1"]

1. Rd2 Kf1 2. Kc2 Ke1 3. Kd3 Kf1 4. Re2 Kg1 5. Ke3 Kf1 6. Kf3 Kg1 7. Rf2 Kh1 8. Kg3 Kg1 9. Rf3 Kh1 10. Rf1# 1-0
```

### 6 — Confinement: come orthogonal — 536

**Once the black king is confined to a single rank or file, that is a new
situation with a rule of its own: our king comes ORTHOGONAL to that line.**
The goal square is the one
**directly opposite the black king, one line beyond the rook** — the opposition —
and our king walks to it by **Manhattan distance**.

**The rule fires only where there is a real cage.**

*(The record says the widening is worth fifteen moves at
[FEN "8/8/8/k7/8/8/1K6/1R6 w - - 0 1"] — 10 against 25.  Re-measured on this
build the two play the SAME game from that root, 12 White moves, so that figure
is stale and is retracted here.  The root is in any case decided by rule 7, not
by this one.)*

**A worked line from the position where this rule decides**, against the
defence that holds out longest:

```
[Event "KRK method - mate in 10 white moves"]
[Site "krk_daniel, exhaustive audit"]
[Round "6"]
[White "the quarter method"]
[Black "the defence that holds out longest"]
[Result "1-0"]
[Annotator "krk_daniel source:26f9c7a9a22c803e (verified) binary-sha256:fd88184605632e22 (observed, unverified)"]
[Opening "flags: --quarter --depth=7 --cut=7 | control flags: (none) | env: (none)"]
[Variant "From Position"]
[SetUp "1"]
[FEN "8/8/8/8/8/8/2R5/1K2k3 w - - 0 1"]

1. Kb2 Kd1 2. Kc3 Ke1 3. Rd2 Kf1 4. Kd3 Ke1 5. Ke3 Kf1 6. Re2 Kg1 7. Rf2 Kh1 8. Kf3 Kg1 9. Kg3 Kh1 10. Rf1# 1-0
```

### 7 — Close in — 3,864

**Our king moves nearer the black king, by Manhattan distance.**  Among the moves
at the same Manhattan distance, **any of them may be played** — 1,600 positions
offer such a choice.

Two distances are at work and they are not the same one, which is worth stating
because a reader will otherwise assume one of them:

- the move is **chosen** by Manhattan distance to the black king, and nothing
  comes after that;
- it is **played** if it strictly reduces the **Chebyshev** distance.  If it does
  not, the waiting move's gate is consulted instead: when some safe rook move
  leaves the black king with no reply that escapes mate next move, the rook
  passes (rule 9); when none does, the king move is played anyway.

**A worked line from the position where this rule decides**, against the
defence that holds out longest:

```
[Event "KRK method - mate in 10 white moves"]
[Site "krk_daniel, exhaustive audit"]
[Round "7"]
[White "the quarter method"]
[Black "the defence that holds out longest"]
[Result "1-0"]
[Annotator "krk_daniel source:26f9c7a9a22c803e (verified) binary-sha256:fd88184605632e22 (observed, unverified)"]
[Opening "flags: --quarter --depth=7 --cut=7 | control flags: (none) | env: (none)"]
[Variant "From Position"]
[SetUp "1"]
[FEN "8/8/8/8/8/k7/2RK4/8 w - - 0 1"]

1. Kc3 Ka4 2. Rb2 Ka5 3. Rb4 Ka6 4. Kc4 Ka5 5. Kc5 Ka6 6. Rb5 Ka7 7. Rb6 Ka8 8. Kc6 Ka7 9. Kc7 Ka8 10. Ra6# 1-0
```

### 9 — Waiting move — 84

**Nothing closes in and nothing shrinks.**  The rook passes.

The gate first: pass with the rook **only when some safe rook move leaves the
black king with no reply that escapes mate next move** — one move back, and mate
next move.

Among the moves that satisfy that, **any may be played**: the gate alone settles
the rule, because every move that passes it leaves the black king the same number
of squares.  Of the 72 positions this rule decides in the method as ruled, 48 have
a single move, 16 have five and 8 have six — so 24 offer a choice, and six is the
widest set in the whole method.

*(The 84 beside the heading is the shipped census, which is a different
configuration from the method as ruled.  "Take the one leaving the black king
fewest squares" is still how the program orders its candidates, and it separates
nothing: `krk_multi waitkey` reports 0 of the 72.)*

The waiting move has no second way in.  Twelve starting positions used to reach
it only because our king had no move the rules allow; all twelve are Quick shapes —
eight Q1 and four Q2 — so Quick mates from them before the ordinary rules begin.

**A worked line from the position where this rule decides**, against the
defence that holds out longest:

```
[Event "KRK method - mate in 14 white moves"]
[Site "krk_daniel, exhaustive audit"]
[Round "8"]
[White "the quarter method"]
[Black "the defence that holds out longest"]
[Result "1-0"]
[Annotator "krk_daniel source:26f9c7a9a22c803e (verified) binary-sha256:fd88184605632e22 (observed, unverified)"]
[Opening "flags: --quarter --depth=7 --cut=7 | control flags: (none) | env: (none)"]
[Variant "From Position"]
[SetUp "1"]
[FEN "8/8/8/8/8/8/1R6/k1K5 w - - 0 1"]

1. Rb3 Ka2 2. Rb1 Ka3 3. Rb2 Ka4 4. Kc2 Ka3 5. Kc3 Ka4 6. Rb3 Ka5 7. Rb4 Ka6 8. Kc4 Ka5 9. Kc5 Ka6 10. Rb5 Ka7 11. Rb6 Ka8 12. Kc6 Ka7 13. Kc7 Ka8 14. Ra6# 1-0
```

## What is still open

1. **Whether any rule should be read looser than its stated keys.**  Every choice
   the keys leave equal is already free.  Both of the loosenings this question
   named have now been measured, and they answer in opposite directions
   (`krk_multi loosen <setup|wait>`):

   - **"any cage at all" for Setup is refused by the board.**  Allowing every
     protected square instead of the ones making the smallest cage widens 44,584
     positions and the method then fails from 88 of them — 175,080/175,168,
     99.9498%, mean 23.059.  The smallest-cage comparison is load-bearing and has
     to stay in the rule.  One of the failures:
     [FEN "8/8/8/8/8/1R6/k7/2K5 w - - 0 1"]
   - **"any safe square along the line" for the waiting move is already the
     rule.**  Loosening it widens 0 positions, because its ordering key separates
     nothing: see rule 9.

   What remains open is any OTHER rule a looser reading might be stated for; it
   has to be stated before it can be measured.  Three places where the words and
   the program already disagree are marked in rules 2, 4 and 7.
2. **The confinement rule's reach.**  It fires only where there is a real cage.
   Letting it fire where the wall has a hole changes eight moves and costs nothing
   either way, so it is a question of which rule to state, not of coverage.
