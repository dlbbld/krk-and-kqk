# The quarter-board method, written out

**The rules are not written out yet.**  This document holds the definition the
quarter-board method rests on; the rules themselves are still only in the
program.  What exists today:

- the program, `krk_daniel --quarter`, which plays one fixed move per position:
  175,168/175,168 (100.0000%), mean 21.006 White moves, worst 32, none over 50;
- its audit, [krk-quarter-method-audit.md](krk-quarter-method-audit.md), whose
  headline figures are current and whose ablation and control tables are
  marked as measured against the method before 2026-08-29;
- seven of its rules recorded as claimed but not established in
  [for-daniel-open-decisions.md](for-daniel-open-decisions.md).

Unlike the half-board method, it has never been measured multi-valued: no
choice of it has been ruled free, and no "every allowed move must mate" audit
exists for it.

Current as of 2026-09-24.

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
[Annotator "krk_daniel source:191cb7a6a6a56804 (verified) binary-sha256:3833e7f1ab2549dc (observed, unverified)"]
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
[Annotator "krk_daniel source:191cb7a6a6a56804 (verified) binary-sha256:3833e7f1ab2549dc (observed, unverified)"]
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

## What else has to be written here

1. the remaining rules in order, as the program plays them;
2. which choices are free, for Daniel to rule;
3. the multi-valued figures once those are ruled.
