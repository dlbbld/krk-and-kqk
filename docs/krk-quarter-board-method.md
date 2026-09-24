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

## What has to be written here

1. the rules in order, as the program plays them;
2. which choices are free, for Daniel to rule;
3. the multi-valued figures once those are ruled.
