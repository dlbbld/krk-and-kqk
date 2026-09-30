# The quarter-board method, written out

The quarter-board method stated as instructions rather than code.  The rules and
the constraints that apply to every move are here; everything needed to produce
a move from any position is in them.

**What is proved.**  The program, `krk_daniel --quarter`, plays one fixed move per
position and mates from all 175,168 legal positions (100.0000%), mean 21.006
White moves, worst 32, none over fifty.

**And since 2026-09-30 it is also measured MULTI-VALUED**, which no figure for
this method ever was before: `krk_multi quarter-free` takes, at every step, every
move the deciding rule's own keys leave equal, and requires all of them to mate
against every defence.  In the shipped configuration the rules leave nothing
equal anywhere — 0 of 175,168 positions have more than one allowed move — so the
multi-valued figure is the single-valued one, and the instructions below are the
whole method and not one path through it.

Where the rules DO leave choices equal, they are free.  See *The closing rule's
ordering, measured multi-valued* under rule 7: Daniel's stated ordering leaves 800
choices open and mates from all 175,168 whichever of them a person plays.

What is still open is **which choices Daniel wants free**, which is a ruling and
not a measurement: the audit above removes only the order this program happens to
generate moves in.

Seven of its keys are recorded as claimed but not established in
[for-daniel-open-decisions.md](for-daniel-open-decisions.md), and each is named
below where it is used.

**The rules are still numbered here, not named.**  Daniel's convention of
2026-09-26 for the half-board method — four groups, rules named and never a bare
number — has not been applied to this method, and choosing the groups is a
decision about the method, so it is Daniel's.  The labels below are the ones the
program carries.

Current as of 2026-09-30.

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

### The tie-break, which every rule appends to its own keys

On a tie, **the move along the rank rather than along the file**.  *(Ratified by
Daniel 2026-08-16 as the half-board entry rule's tie-break and carried over
here.  A second key — nearest the centre — was ruled OUT on 2026-08-29:
`QCENTRETB=1` restores it.)*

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
square our king protects.

Among those squares take the one that makes the **smallest cage**; then the one
**nearer the centre of the board** — the rank distance from the centre and the
file distance added.

*(The smallest-cage reading is Daniel's correction of 2026-08-15: at
[FEN "8/8/8/8/8/8/3R4/K1k5 w - - 0 1"] the older reading sent the rook to a cage
of 7 where a protected square caging in 6 was available.  The centre key is
Daniel's of 2026-08-16, and the wording he gave is narrower than the program:
he stated it for the case where **no** protected square makes a cage, and the
program also
uses it to separate two squares that cage equally.  That difference has not been
ruled and it is not smoothed over here.)*

A further key then applies, **nearest to where the rook stands**, and it is
`SETUP-NEAR-ROOK-TIEBREAK`, **claimed but not established** as anyone's.  It
takes part in 1,760 of the 81,384 decisions and changes **0** actions, because
another of Daniel's keys picks the same square in every one of them
(`QSETUPNEAR=0`).

**A position where this rule decides:** [FEN "8/8/8/8/8/8/R7/2K1k3 w - - 0 1"]

### 2f — Setup fallback: the L route — 72,640

When no protected square can be reached in one rook move, take **two**.  The
target squares, in order: the square on our king's file **towards the centre**,
then the **two squares beside our king**.  The rook moves **along the file
first**.  *(Both the order of the three targets and the vertical-first leg are
Daniel's, dictated in commit `977683cc`.)*

The choice **between the two side squares** is ordered by distance from the
rook, and that key alone is `L-ROUTE-SIDE-ORDER`, **claimed but not
established**.  It changes 980 actions (`QLSIDE=rev`).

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
one.**  Do it, and take the **smallest cage on offer**.  *(Daniel, 2026-08-16:
the method could shrink a cage and could send the rook home, but had no rule to
MAKE one.)*

**A position where this rule decides:** [FEN "8/8/8/8/8/8/1R6/2K1k3 w - - 0 1"]

### 4 — Shrink — 8,712

**The rook moves to a square our own king stands next to, making the cage
strictly smaller.**  Smallest first.  "Staying protected" is literal: the
destination must be adjacent to our king, and that is the whole of the
requirement in the shipped configuration.

*(What the program measures is the BOX — the rectangle the rook's two lines cut
out, with no check that it is a cage — not the cage.  The two return the same
number wherever a cage exists, and the rules that reach the no-cage positions
first, cage creation and the same-line rule, mean the difference never decides:
`QSHRINK=cage` measures the cage throughout and changes 0 of 175,168 moves.)*

The smallest-cage ordering is `SHRINK-SMALLEST-CAGE-ORDER`, **claimed but not
established**: it separates candidates in 2,512 of the 8,712 decisions, and
dropping it changes **2,512** actions and costs 0.121 moves per game, still at
100.0000% (`QSHRINKTIE=0`, mean 21.127).  *(Published as 1,000 actions with the
explanation that the ratified tie-break independently picks the same move in the
rest.  Re-measured on this build: the two numbers are now equal, which is what
happens once the tie-break's centre key is gone — every separation the size key
makes is now an action it decides.)*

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

**Our king moves nearer the black king, by Manhattan distance.**

Two distances are at work and they are not the same one, which is worth stating
because a reader will otherwise assume one of them:

- the move is **chosen** by Manhattan distance to the black king, then the
  tie-break;
- it is **played** if it strictly reduces the **Chebyshev** distance.  If it does
  not, the waiting move's gate is consulted instead: when some safe rook move
  leaves the black king with no reply that escapes mate next move, the rook
  passes (rule 9); when none does, the king move is played anyway.

*(Ruled by Daniel, 2026-08-29.  Manhattan ALONE was the first ruling that day and
was withdrawn the same day once it was priced: it leaves 1,600 of 3,800 close-in
choices undetermined, settled by nothing a person could read.  The rank
tie-break above is what makes the choice total.)*

This key is `MANHATTAN-CLOSING-KEY`, **claimed but not established**, and what it
is load-bearing FOR has changed.

**It is no longer load-bearing for conversion.**  The record says replacing it
with the earlier Chebyshev-and-opposition ordering drops conversion to 40.8693%,
and [for-daniel-open-decisions.md](for-daniel-open-decisions.md) marks it the one
item on its list that is not optional.  Re-measured on this build, **every
ordering the program offers mates from all 175,168 positions**:

| ordering | conversion | mean | close-in choices left undetermined |
| --- | ---: | ---: | ---: |
| Manhattan, then the rank tie-break — **as shipped** | 100.0000% | 21.006 | **0** of 3,928 |
| `QORD=danielonly` — Chebyshev, then opposition | 100.0000% | 21.409 | 800 |
| `QORD=danielraw` — the same with no tie-break | 100.0000% | 21.359 | 1,120 |
| `QORD=manhpure` — Manhattan with no tie-break | 100.0000% | 21.020 | 1,600 |
| `QORD=manh` | 100.0000% | 21.211 | — |
| `QORD=opp` | 100.0000% | 21.592 | — |

**It is load-bearing for executability, which is the standard that matters here.**
The shipped ordering leaves **0** of the 3,928 close-in choices undetermined:
every one is settled by a key a person can read.  Daniel's stated
Chebyshev-and-opposition ordering leaves **800** to whatever order the program
happens to generate moves in, and that is not a rule a person can execute.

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
squares**, then the **smaller cage**.  The cage term is
`WAITING-BOX-CAGE-TIEBREAK`, **claimed but not established**; dropping it changes
**4** actions and costs nothing at all — still 100.0000%, mean 21.006 unchanged
(`QWTIE=box`).  *(Published as 20 actions; re-measured on this build.)*

There is a **second way into this rule**: when our king has no admissible move
at all.  Twelve roots reach it that way — they have 52 legal king moves between
them, but 16 stalemate and 36 expose the rook, so none survives the
constraints.  The fallthrough itself is Daniel's (dictated in `977683cc`); the
unrestricted selector is `WAIT-UNRESTRICTED-SELECTOR`, **claimed but not
established** (`QWAITSEL=strict` leaves those 12 roots with no move at all).

**A position where this rule decides:** [FEN "8/8/8/8/8/8/1R6/k1K5 w - - 0 1"]

## Every key read loosely — all six can go

Measured 2026-09-30 with `krk_multi quarter-free`.  Each row drops one key and
takes every move the remaining keys leave equal as **free**: all of them must mate
against every defence.  The keys dropped are exactly the six recorded as *claimed
but not established* in
[for-daniel-open-decisions.md](for-daniel-open-decisions.md), plus the ratified
rank tie-break.

| the rule read loosely | control | free choices | widest | conversion | mean | worst |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| **the rules as they stand** | — | 0 | — | 100.0000% | 21.006 | 32 |
| any move the other keys leave equal, not the one along the rank | `QRANK=0` | 1,824 | 2 | 100.0000% | 21.251 | 32 |
| shrink: **any** shrinking move, not the smallest cage | `QSHRINKTIE=0` | 2,512 | 2 | 100.0000% | 21.127 | 32 |
| cage creation: **any** cage, not the smallest | `QCREATETIE=0` | 832 | 2 | 100.0000% | 21.063 | 32 |
| setup: drop "nearest to where the rook stands" | `QSETUPNEAR=0` | 1,760 | 2 | 100.0000% | 21.018 | 32 |
| waiting move: drop the cage term | `QWTIE=box` | 36 | **7** | 100.0000% | 21.006 | 32 |
| closing rule: Chebyshev and opposition | `QORD=danielonly` | 800 | 2 | 100.0000% | 21.607 | 34 |
| closing rule: Manhattan, no tie-break | `QORD=manhpure` | 1,600 | 2 | 100.0000% | 21.251 | 32 |
| **all six at once** | the five above together | **12,512** | **12** | **100.0000%** | **21.678** | **32** |

**Every one of them can go.**  With all six dropped the method offers more than
one move in 12,512 positions — twelve of them in the widest case — and mates from
all 175,168 whichever allowed move is played, at 0.672 moves per game over the
tightest reading and **the same worst case, 32**.

That is the project's objective in one line: six keys nobody established as
Daniel's, and the method does not need any of them.  Whether they go is Daniel's
ruling, not this measurement's.

Two of the rows are **substitutions, not loosenings**, and must not be read as
free choices:

- `QCENTRE=0` replaces the setup's centre key with the near key rather than
  dropping it: 0 free choices, mean 21.017.
- `QWAITSEL=strict` deletes the waiting move's second way in and leaves 12 roots
  with **no move at all**: 99.9931%.  That one is not free, and it is the only
  row on this page that is not.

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
[Annotator "krk_daniel source:d70b3b0bc34fe5e2 (verified) binary-sha256:f9f46670fd1d85d5 (observed, unverified)"]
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
[Annotator "krk_daniel source:d70b3b0bc34fe5e2 (verified) binary-sha256:f9f46670fd1d85d5 (observed, unverified)"]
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

1. **Which choices Daniel wants free.**  The audit exists now, but it removes only
   generator order.  Every rule above is still stated with all of its keys, and a
   rule Daniel wants read loosely — "any of the smallest cages", "either side" —
   has to be stated by Daniel before it can be measured.  Three places where the words
   and the program already disagree are marked in rules 2, 4 and 7.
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
