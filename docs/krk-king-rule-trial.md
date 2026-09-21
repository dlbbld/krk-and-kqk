# The king rule under trial

**Not part of the method.**  This is the king rule being tried as a
replacement for rule 7 (March) of the half-board method in
[krk-methods-written-out.md](krk-methods-written-out.md), and for the moment
rule 8's waiting move comes into play.  Rules 0 to 6 stay as they are, and they
come first: in particular, when the black king steps into the opposition, the
rook checks (rule 6).

Current as of 2026-09-22.

## The frame

As in the method: rotate and reflect the board so the rook holds a
*horizontal fence*, the black king is *above* it, and our king is *below* it.
With the fence on a file, read every "rank" below as "file".

- **The king's rank** is the rank just below the fence.
- **The opposition square** is the square on the king's rank on the black
  king's file.
- **The right side** is the side of the black king away from the edge it is
  nearer to:

  | Black king on file | a | b | c | d | e | f | g | h |
  |---|---|---|---|---|---|---|---|---|
  | Right side, the knight square on file | b | c | d | e | d | e | f | g |

- **The knight square** is the square on the king's rank one file from the
  black king, on the right side.

A king step counts only if it is legal, does not leave the rook to be
captured, and does not stalemate.  Our king never steps onto the fence rank or
beyond it.

## The rule

7. **Approach.**  Our king is below the king's rank.

   - It **must step onto the king's rank whenever it can**, never onto the
     opposition square: onto the right side if it can, otherwise onto either
     side.  Of those steps, it takes the one closest to the black king by
     **Manhattan** distance.
   - If it cannot step onto the king's rank, it takes the step closest to the
     black king by Manhattan distance, never onto the opposition square.
   - Equally close steps: either.

8. **On the king's rank.**  Our king steps along the king's rank towards the
   knight square, never into the opposition.  When it stands on the knight
   square, or when its next step would be the opposition square, the rook
   makes the **waiting move**: along the fence to the square farthest from the
   black king; if two squares are equally far, either.

## Examples

- At [FEN "8/5k2/7R/8/5K2/8/8/8 w - - 0 1"] our king steps onto the king's
  rank at e5, the right side of the black king on the f-file.
- At [FEN "8/4k3/7R/8/4K3/8/8/8 w - - 0 1"] our king steps onto the king's
  rank at d5, the right side of the black king on the e-file.
- At [FEN "8/3k4/7R/8/3K4/8/8/8 w - - 0 1"] our king steps onto the king's
  rank at e5, the right side of the black king on the d-file.

In each, that step is the only one the rule allows
(`krk_multi king-follow-acts side3 farthest`).

## What it measures

Every choice the rule leaves open is played out, and the longest line counts
(`krk_multi king-follow side3 farthest`):

| | Converts | Mean | Worst | Over 50 White moves |
|---|---|---|---|---|
| the method with this king rule | 100.0000% of 175,168 | 33.691 | 70 | 33,184 positions |
| the method as ruled (rule 7 today) | 100.0000% of 175,168 | 23.971 | 49 | none |

Our king always has a move under this rule: no position is left without an
approach step, a step along the king's rank, or a waiting move.

Two things this rule must keep, measured:

- **The check stays.**  The check of rule 6 is the only rule that ever gives
  mate; on the last rank the check is the mate.  Stepping aside instead of
  checking converts 0.0000%.
- **The step onto the king's rank is required.**  Left free when another step
  is equally close, our king can walk level with the black king on the rank
  below and never step up: 5.5672%.
