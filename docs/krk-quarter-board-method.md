# The quarter-board method, written out

The quarter-board method stated as instructions rather than code.  The rules and
the constraints that apply to every move are here; everything needed to produce
a move from any position is in them.

**RULED BY DANIEL, 2026-09-30: drop every key that can be dropped.**  Eight keys
went — the tie-break itself, the setup's centre key and its nearest-the-rook key,
the shrink's and cage creation's smallest-cage orderings, the waiting move's cage
term, the closing rule's tie-break, and the L route's side order.  The rules below
are stated without them.

**The method as ruled**, measured multi-valued — every move the rules allow, at
every step, against every defence:

    100.0000% of 175,168 positions    mean 21.687 White moves    worst 32
    12,992 positions offer more than one allowed move, twelve in the widest case,
    and every one of those choices is FREE: whichever allowed move is played, the
    method still mates.
    (krk_multi quarter-free.  QRULED=0 audits the tight reading instead:
     100.0000%, mean 21.006, worst 32, 0 free choices.)

Dropping the eight costs **0.681 moves per game and nothing else** — the same
worst case, 32, and the same 100.0000%.  Every one of them was measured alone and
in combination before the ruling; the tables are below.

**What the shipped binary still plays.**  `krk_daniel --quarter` is unchanged and
plays the tight reading: one fixed move per position, 100.0000%, mean 21.006,
worst 32.  That is the precedent the half-board method set — the ruled method is
the multi-valued audit, and the shipped binary is a separate historical artifact
whose action map, digest and golden files stay untouched.

**The L route's side order joined the ruling later the same day.**  When Daniel
gave the instruction this key could not be dropped, because it had no control that
could express the free reading — `QLSIDE=rev` only REVERSES the two side squares
and frees nothing.  `QLSIDE=free` gives them one ordinal in the route key, which
is what "either side is allowed" means, and read that way the key frees 480
choices at 0.004 moves per game with the same worst case.  It is applied under the
general instruction and is Daniel's to reverse.

**What is not ruled.**  Two of the provenance ledger's seven unestablished claims
are not affected, because dropping is not what they are: the confinement widening
changes a rule's REACH rather than a choice inside it, and Wait's unrestricted
selector is a second way INTO a rule — deleting it leaves 12 roots with no move at
all, the one thing that costs coverage.

**The rules are still numbered here, not named.**  Daniel's convention of
2026-09-26 for the half-board method — four groups, rules named and never a bare
number — has not been applied to this method, and choosing the groups is a
decision about the method, so it is Daniel's.  The labels below are the ones the
program carries.

Current as of 2026-09-30.

## Quick — the two checks before the first move

Before your first move, check **Q1** and **Q2**.  If one applies, play its whole
sequence to mate; Black has exactly one legal reply after each move.  Otherwise use
the ordinary rules below.  **Do not check Quick again during play**, and do not
restart it or apply the ordinary rules between its steps — some Quick moves leave
the rook unprotected but uncapturable.

Of the 175,168 starting positions, Quick owns **68**: Q1 56 and Q2 12.  The
ordinary rules own the other 175,100, and they also handle a Quick shape that
arises later in a game, which Q1's can.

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

On each White turn, **take the first rule that applies and can be executed**,
and play one White move.  After each Black move start again from the first rule.

### The constraints, which apply to every move of every rule

These are not rules in the list; they are the filter every candidate move passes
through, and they are why a rule can be consulted and still decide nothing.

1. **The rook may never be capturable.**  The rook may not move to a square the
   black king attacks unless our own king defends it.  It MAY stand on a square
   the black king attacks when our king defends it: at
   [FEN "8/8/8/7k/R7/5K2/8/8 w - - 0 1"] the square g4 is attacked from h5 and
   defended from f3, so the rook may stand there.  *(Ratified by Daniel,
   2026-08-16: "shipped as 'cannot be taken': that's what I want".)*
2. **Never stalemate.**
3. **While the black king is confined to a single line, our own king never steps
   onto that line.**
4. **A king move never leaves the rook unguarded.**  This applies to the king
   rules only, not to the rook's waiting move: the waiting move needs the rook to
   be safe, not guarded.
5. **Our king never steps onto a square of the rook's cage.**  *(Daniel,
   2026-08-29: "this spot never steps onto a square of the rook cage.")*

### There is no tie-break

**Dropped by Daniel, 2026-09-30.**  Until then every rule appended "on a tie, the
move along the rank rather than along the file" — ratified 2026-08-16 as the
half-board entry rule's tie-break and carried over here.  It is out: where a
rule's own keys leave two moves equal, **either may be played**.  That is 1,824
positions on its own and 12,992 with the other seven keys gone, and the method
still mates from all 175,168.  `QRANK=1` restores it; `QCENTRETB=1` restores the centre
key that went on 2026-08-29.

### 1 — The check, which is the mate — 1,512

**Ruled by Daniel, 2026-09-28: the method must not depend on a mate in one.**  It
plays only the two mates its own geometry gives.

- **1,176** — the kings stand in **opposition**: on the same line, two squares
  apart, with the black king on the last line.  The rook moves along its own line
  onto the black king's edge line.
- **336** — the black king is in a **corner** and our king is a **knight's move**
  from it, covering two of the three flight squares.  The rook checks along the
  edge line carrying the third.

Of the 1,512, play reaches 140 — 116 of the first shape and 24 of the second.
The other 1,372 are starting positions you can be handed but never reach.

The first shape is the half-board method's **Check** rule word for word; the
second is the shape its **Q1** mates into.

**A position where this rule decides:** [FEN "8/8/8/8/8/1R6/8/k1K5 w - - 0 1"]

The ruling that made this a rule rather than a search, and the two lines it
was checked on, are in *Rule 1 — the check, which is the mate* below.

### 2 — Setup: the protected square — 81,384

**While the rook is not standing next to our own king**, move the ROOK to a
square our king protects, making the **smallest cage**.  Among squares that cage
equally, **any of them may be played**.

*(The smallest-cage reading is Daniel's correction of 2026-08-15: at
[FEN "8/8/8/8/8/8/3R4/K1k5 w - - 0 1"] the older reading sent the rook to a cage
of 7 where a protected square caging in 6 was available.  Two further keys stood
here until 2026-09-30 and both are DROPPED: the centre key — the rank and file
distance from the centre added, Daniel's of 2026-08-16 — and
`SETUP-NEAR-ROOK-TIEBREAK`, "nearest to where the rook stands", which the ledger
records as claimed but not established.  With both gone the setup's key is the
cage size and nothing else.  `QCENTRE`/`QSETUPNEAR` restore them; the near key
alone frees 1,760 choices at 0.012 moves per game.)*

**A position where this rule decides:** [FEN "8/8/8/8/8/8/R7/2K1k3 w - - 0 1"]

### 2f — Setup fallback: the L route — 72,640

When no protected square can be reached in one rook move, take **two**.  The
target squares, in order: the square on our king's file **towards the centre**,
then the **two squares beside our king**.  The rook moves **along the file
first**.  *(Both the order of the three targets and the vertical-first leg are
Daniel's, dictated in commit `977683cc`.)*

The choice **between the two side squares is FREE** — either may be played.

*(That key is `L-ROUTE-SIDE-ORDER`, which the ledger records as claimed but not
established, and until 2026-09-30 it had no control that could price it read
loosely: `QLSIDE=rev` only REVERSES the two squares, changing 980 actions and
freeing nothing.  `QLSIDE=free` gives them one ordinal in the route key, and read
that way the key frees 480 choices at 0.004 moves per game with the same worst
case, so it is DROPPED under Daniel's general instruction.  `QLSIDE=rev` and the
unset value both restore an order.)*

**A position where this rule decides:** [FEN "8/8/8/8/8/R7/8/2K1k3 w - - 0 1"]

### 2s — Same line: the rook steps off it — 472

**The rook, our king and the black king all on one rank — or all on one file —
is not a cage and cannot be shrunk.**  The rook steps **one square sideways off
the shared line, away from the edge the black king is nearer to**, so the black
king is shut between the rook and that edge.  On an edge line there is only one
way to go.  *(Daniel, 2026-08-16.)*

**A position where this rule decides:** [FEN "8/8/8/8/8/8/8/1RK1k3 w - - 0 1"]

### 3 — Cage creation — 5,964

**There is no cage, and the rook can reach a square our king protects that makes
one.**  Do it.  **Any** cage it can make may be played.

*(Daniel, 2026-08-16: the method could shrink a cage and could send the rook home,
but had no rule to MAKE one.  "Take the smallest cage on offer" stood here until
2026-09-30 and is DROPPED — it frees 832 choices at 0.057 moves per game.
`QCREATETIE=1` restores it.)*

**A position where this rule decides:** [FEN "8/8/8/8/8/8/1R6/2K1k3 w - - 0 1"]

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

*(`SHRINK-SMALLEST-CAGE-ORDER` — "smallest first" — stood here until 2026-09-30
and is DROPPED.  The ledger records it as claimed but not established; it frees
2,512 choices at 0.121 moves per game.  `QSHRINKTIE=1` restores it.)*

A check is never a shrink, and that needs no clause: a check means the black king
stands on one of the rook's lines, and a cage requires that it does not.
*(Daniel's line from [FEN "8/8/8/8/K7/8/3R4/k7 w - - 0 1"] is where he said "a
check is not a shrink", 2026-08-16.  That is the LINE's starting position, not a
position where this rule fires: the method decides the root itself with 2f.)*

**A position where this rule decides:** [FEN "8/8/8/8/8/8/2R5/2K1k3 w - - 0 1"]

### 6 — Confinement: come orthogonal — 536

**Once the black king is confined to a single rank or file, that is a new
situation with a rule of its own: our king comes ORTHOGONAL to that line.**
Daniel's words: *"if the opponent king is on the first rank, our rook on the
second rank, our king must go to the third rank."*  The goal square is the one
**directly opposite the black king, one line beyond the rook** — the opposition —
and our king walks to it by **Manhattan distance**.  *(Daniel, 2026-08-17.)*

**The rule fires only where there is a real cage.**  Daniel ruled the widening
OUT on 2026-08-29: it no longer fires where the wall has a hole or where our king
is inside the strip.  `QCONFINE=widened` restores the old reach and changes **8**
actions, at no cost in mean or conversion.

*(The record says the widening is worth fifteen moves at
[FEN "8/8/8/k7/8/8/1K6/1R6 w - - 0 1"] — 10 against 25.  Re-measured on this
build the two play the SAME game from that root, 12 White moves, so that figure
is stale and is retracted here.  The root is in any case decided by rule 7, not
by this one.)*

**A position where this rule decides:** [FEN "8/8/8/8/8/8/2R5/1K2k3 w - - 0 1"]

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

*(Ruled by Daniel, 2026-08-29: the closing key is Manhattan.  Manhattan ALONE was
the first ruling that day and was withdrawn the same day once it was priced: it
left 1,600 of the 3,928 close-in choices undetermined.  **That withdrawal is
reversed by the ruling of 2026-09-30**: under the multi-valued reading those 1,600
are not undetermined, they are free, and the method mates from all 175,168
whichever is played.  `MANHATTAN-CLOSING-KEY` is the ledger's claim for this rule
and it stands; what is dropped is the tie-break after it.  `QRANK=1` restores
that.)*

**A position where this rule decides:** [FEN "8/8/8/8/8/k7/2RK4/8 w - - 0 1"]

#### The closing rule's ordering, measured multi-valued

**They are free choices, not undetermined ones.**  Measured 2026-09-30 with
`krk_multi quarter-free`: at every step every move the deciding rule's keys leave
equal is allowed, and all of them must mate against every defence.

| ordering | free choices | conversion | mean | worst |
| --- | ---: | ---: | ---: | ---: |
| Manhattan, then the rank tie-break — **as shipped** | 0 | 100.0000% | 21.006 | 32 |
| `QORD=danielonly` — Chebyshev, then opposition | 800 | 100.0000% | 21.607 | 34 |
| `QORD=danielraw` — the same with no tie-break | 1,120 | 100.0000% | 21.612 | 34 |
| `QORD=manhpure` — Manhattan with no tie-break | 1,600 | 100.0000% | 21.251 | 32 |
| `QORD=manh` — Chebyshev, then Manhattan | 0 | 100.0000% | 21.211 | 32 |
| `QORD=opp` — Chebyshev, squeeze, box, opposition | 0 | 100.0000% | 21.592 | 34 |

So Daniel's stated ordering is **complete**: whichever of the two tied moves a
person plays in each of those 800 positions, the method mates from all 175,168.
It costs 0.601 moves per game and two moves in the worst case.

**And the ruling withdrawn on 2026-08-29 was sound.**  "The closing key is
Manhattan" alone was withdrawn the same day because it left 1,600 close-in choices
undetermined.  Under this standard those 1,600 need no settling at all:
100.0000%, mean 21.251, **worst 32 — the same as shipped** — for 0.245 moves per
game, and the closing rule loses its tie-break entirely.  That is a smaller
method, which is the objective.

The control, run before any of those figures were believed: `QFREEALL=1` declares
every legal move allowed and reads 0/175,168, so the fixpoint can report failure.

*(The 40.8693% figure could not be reproduced by any configuration tried:
`QORD=danielonly` alone, with `QCENTRETB=1`, with `QCONFINE=widened`, with both,
and with `QKINGCAGE=0` all convert 100.0000%.  Taken as stale — measured against
the method before the rulings of 2026-08-29 — and retracted, not explained.)*

**A position where this rule decides:** [FEN "8/8/8/8/8/k7/2RK4/8 w - - 0 1"]

### 9 — Waiting move — 84

**Nothing closes in and nothing shrinks.**  The rook passes.

The gate first: pass with the rook **only when some safe rook move leaves the
black king with no reply that escapes mate next move**.  *(Daniel, 2026-08-17:
"as few squares as possible, so one move back, and then next move is mate.")*

Among the moves that satisfy that, take the one leaving the black king **fewest
squares**.  Among those, **any may be played** — and this is the widest free
choice in the method: 36 positions, with as many as **seven** allowed squares.

*(`WAITING-BOX-CAGE-TIEBREAK` — the smaller cage after the fewest-squares key —
stood here until 2026-09-30 and is DROPPED.  The ledger records it as claimed but
not established; it frees 36 choices and costs NOTHING, mean 21.006 unchanged.
`QWTIE=cage` restores it.)*

There is a **second way into this rule**: when our king has no admissible move
at all.  Twelve roots reach it that way — they have 52 legal king moves between
them, but 16 stalemate and 36 expose the rook, so none survives the
constraints.  The fallthrough itself is Daniel's (dictated in `977683cc`); the
unrestricted selector is `WAIT-UNRESTRICTED-SELECTOR`, **claimed but not
established**, and it is NOT dropped: `QWAITSEL=strict` deletes it and leaves
those 12 roots with no move at all, which is the one thing on this page that
costs coverage.

**A position where this rule decides:** [FEN "8/8/8/8/8/8/1R6/k1K5 w - - 0 1"]

## What each dropped key was worth — the measurements behind the ruling

Measured 2026-09-30 with `krk_multi quarter-free`, before the ruling.  Each row
drops one key and takes every move the remaining keys leave equal as **free**: all
of them must mate against every defence.  The last row is the method as ruled.

**CORRECTION, same day.**  An earlier version of this section called these "the
six recorded as claimed but not established" and that was wrong — the entry set
does not contain what the name said.  The ledger's unestablished claims are
SEVEN, only three of them appear below, and three keys below are not on the
ledger at all: the rank tie-break and the setup's centre key are Daniel's, and
cage creation's smallest-cage key has no ledger row.  The measurements are
unchanged; the label was false and is withdrawn.  The ledger's own seven are
measured in the next section.

| the rule read loosely | control | free choices | widest | conversion | mean | worst |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| **the rules as they stand** | — | 0 | — | 100.0000% | 21.006 | 32 |
| any move the other keys leave equal, not the one along the rank *(Daniel's, 2026-08-16)* | `QRANK=0` | 1,824 | 2 | 100.0000% | 21.251 | 32 |
| shrink: **any** shrinking move, not the smallest cage | `QSHRINKTIE=0` | 2,512 | 2 | 100.0000% | 21.127 | 32 |
| cage creation: **any** cage, not the smallest *(on no ledger row)* | `QCREATETIE=0` | 832 | 2 | 100.0000% | 21.063 | 32 |
| setup: drop "nearest to where the rook stands" | `QSETUPNEAR=0` | 1,760 | 2 | 100.0000% | 21.018 | 32 |
| waiting move: drop the cage term | `QWTIE=box` | 36 | **7** | 100.0000% | 21.006 | 32 |
| closing rule: Chebyshev and opposition | `QORD=danielonly` | 800 | 2 | 100.0000% | 21.607 | 34 |
| closing rule: Manhattan, no tie-break | `QORD=manhpure` | 1,600 | 2 | 100.0000% | 21.251 | 32 |
| L route: **either** side square, not the one nearer the rook | `QLSIDE=free` | 480 | 2 | 100.0000% | 21.010 | 32 |
| **THE METHOD AS RULED — all eight dropped** | | **12,992** | **12** | **100.0000%** | **21.687** | **32** |

**Every key that could be dropped is dropped** (Daniel, 2026-09-30).  The method
offers more than one move in 12,992 positions — twelve of them in the widest case
— and mates from all 175,168 whichever allowed move is played, at 0.681 moves per
game over the tightest reading and **the same worst case, 32**.

`QCENTRE=0` is a **substitution**, not a loosening: it replaces the setup's centre
key with the near key rather than dropping it, and on its own it frees nothing
(0 choices, mean 21.017).  It is in the combined row because it is one of the six
keys, not because it frees anything.

## The ledger's seven unestablished claims, measured

These are the seven the provenance ledger records as *claimed but not
established*, each with the control that prices it.

| ledger claim | control | free choices | conversion | mean | worst |
| --- | --- | ---: | ---: | ---: | ---: |
| `MANHATTAN-CLOSING-KEY` | `QORD=manhpure` | 1,600 | 100.0000% | 21.251 | 32 |
| `SETUP-NEAR-ROOK-TIEBREAK` | `QSETUPNEAR=0` | 1,760 | 100.0000% | 21.018 | 32 |
| `SHRINK-SMALLEST-CAGE-ORDER` | `QSHRINKTIE=0` | 2,512 | 100.0000% | 21.127 | 32 |
| `WAITING-BOX-CAGE-TIEBREAK` | `QWTIE=box` | 36 | 100.0000% | 21.006 | 32 |
| **those five together** | | see the ruled method below | | | |
| `CONFINEMENT-ENTRY-WIDENING` | `QCONFINE=widened` | 0 | 100.0000% | 21.006 | 32 |
| `WAIT-UNRESTRICTED-SELECTOR` | `QWAITSEL=strict` | 0 | **99.9931%** | — | 12 roots, no move |
| `L-ROUTE-SIDE-ORDER` | `QLSIDE=free` | 480 | 100.0000% | 21.010 | 32 |

**Five of the seven can be dropped**, and all five are.  The sixth and seventh
cannot, and not by choice.

**Two are not tie-breaks, so "read loosely" does not apply.**  The confinement
widening changes the rule's REACH, not a choice within it; restoring it frees
nothing and costs nothing.  Wait's unrestricted selector is a second way INTO the
rule, and deleting it leaves 12 roots with no move at all — the only item on
either table that costs coverage, and the only one that needs a rule to cover it.

**The seventh had no control until 2026-09-30, and now it has one.**
`QLSIDE=rev` only REVERSES the L route's two side squares, and a control that
reorders cannot price a rule read loosely — quoting its 0 free choices as if it
answered the question would have been wrong.  `QLSIDE=free` gives the two squares
one ordinal in the route key, which is what "either side is allowed" means, and
the key is dropped on that measurement.

The control, run before any of these figures were believed: `QFREEALL=1` declares
every legal move allowed and reads 0/175,168, so the fixpoint can report failure.

## The four named rules that never decide anything

| named in the program | why it never fires | control that restores it |
| --- | --- | --- |
| 5 corner finish | dropped 2026-08-17: since the confinement rule arrived the same day it plays the same moves, picking up these 184 positions itself | `QCORNER=1` |
| 8 opposition: which post | dropped 2026-08-16: the post was computed 28 times and no step toward it was ever both legal and non-retreating | `QOPP=1` |
| 8b opposition: the step toward it | as above | `QOPP=1` |
| 2o setup: one move, Daniel's three squares | Daniel's 2026-08-15 correction already scans every square beside our king before this is reached | `QSETUPCAGE=0` |

## Rule 1 — the check, which is the mate

**Ruled by Daniel on 2026-09-28: the method must not depend on a mate in one.**  It
plays only the two mates its own geometry gives, and rule 1 states them.

He asked first whether the mate-in-one rule could simply be thrown out, as it was
for the half-board method.  Measured before anything was changed, it could not:

    QCHECK=0 krk_daniel --quarter full
    175,168 positions, mated 0 (0.0000%), failed 175,168

Nothing else in the quarter method ever plays the mating move, so with no mating
rule it never mates at all — not in one position of 175,168.  That is why rule 1
exists rather than being deleted.

**The mate has a shape, and that shape is the rule.**  All 1,512 positions where it
fires are rook moves onto one of the black king's edge lines, in exactly two
shapes:

| Shape | Positions |
| --- | ---: |
| the kings in **opposition** — the same line, two squares apart — with the black king on the last line; the rook moves along its own line onto the black king's edge line | 1,176 |
| the black king in a **corner** and our king a **knight's move** from it; our king covers two of the three flight squares and the rook checks along the edge line carrying the third | 336 |

Of the 1,512, play reaches **140** — 116 of the first shape and 24 of the second.
The other 1,372 are starting positions you can be handed but never reach.

The first shape is the half-board method's **Check** rule word for word.  The
second is the shape its **Q1** mates into.

**As a rule it plays the same method.**  `quarter_check` in
`src/bin/krk_daniel.rs` computes those two shapes geometrically — it never searches
for a mate:

    krk_daniel --quarter full
    175,168 positions, mated 175,168 (100.0000%), failed 0
    mean 21.006 White moves, worst 32, unchanged

    and over all 175,168 positions it plays the SAME move the mate-in-one
    search played in every one: 0 differences, and 0 rule-label changes

So the mate is now a rule of the method rather than a search, at no cost in moves at
all.  `QCHECK=0` removes it and the method converts 0.0000%, which is what makes it
load-bearing; `QMATE1=1` puts the old search back, so figures published before the
ruling stay reproducible.  Both shapes, from the two positions the rule was checked
on:

```
[Event "KRK method - mate in 1 white moves"]
[Site "krk_daniel, exhaustive audit"]
[Round "7"]
[White "the quarter method"]
[Black "the defence that holds out longest"]
[Result "1-0"]
[Annotator "krk_daniel source:fcff092b751d212e (verified) binary-sha256:a041103166e0b113 (observed, unverified)"]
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
[Annotator "krk_daniel source:fcff092b751d212e (verified) binary-sha256:a041103166e0b113 (observed, unverified)"]
[Opening "flags: --quarter --depth=7 --cut=7 | control flags: (none) | env: (none)"]
[Variant "From Position"]
[SetUp "1"]
[FEN "8/8/8/8/8/1R6/2K5/k7 w - - 0 1"]

1. Ra3# 1-0
```

**What the ruling cost elsewhere.**  No move, and no figure that does not name the
rule.  It changed `krk_daniel.rs`, so the 54 published games were re-stamped with
the new source id, and the rule's own name changed from "mate in one" to the check —
which touched `QNAMES`, the validator's label list, its census and rule-row
constants, and the headings of
[krk-quarter-method-audit.md](krk-quarter-method-audit.md).

## What is still missing

1. **Whether any rule should be read looser still.**  The ruling dropped every key
   that COULD be dropped; it did not widen a rule beyond its stated keys.  A rule
   Daniel wants read more loosely than its keys allow — "any cage at all", "any
   safe square along the line" — has to be stated by Daniel before it can be
   measured.  Three places where the words and the program already disagree are
   marked in rules 2, 4 and 7.
2. **The naming convention.**  The half-board method's rules are named and grouped;
   these are still numbered, and the grouping is Daniel's to choose.
3. **Worked lines per rule.**  Each rule above names a position where it decides;
   none carries a game.  Adding one is adding a published game, with an inventory
   row and a re-stamp, so they go in deliberately rather than in bulk.
4. **No state, and this one is now checked rather than observed.**  `quarter-free`
   keys on the position alone.  The half-board method DID carry memory — the axis
   held — the program kept none, and it took a Codex finding to notice, so the
   assumption is not one to make quietly.  `krk_multi quarter-pure` builds the
   whole action map twice, once in index order and once in reverse, and the two
   agree in all **175,168** positions; no static in `src/quarter.rs` is ever read,
   only written.  So the key is the position.  If a rule here is ever read as
   carrying memory, that changes and the check will say so.
