# KQK half-board phase zero B: forward continuations only

Development change, 2026-10-27, on `further-ai-review`, requested by Daniel.
This is a rewrite of the instructions. Play is unchanged.

## Change

Previously ZB4 (king step) continued back to ZB3. Now every continuation in
phase zero B names a later rule:

| Rule | Title | Continues with |
| --- | --- | --- |
| ZB1 | Create the final cage at once | ZB6 |
| ZB2 | Prepare the queen | ZB3 |
| ZB3 | Create the final cage after the queen step | ZB6 |
| ZB4 | Prepare with the king | ZB5 |
| ZB5 | Create the final cage after the king step (new, no condition, *) | ZB6 |
| ZB6 | Reach the support mating square (formerly ZB5) | ZB6 |
| ZB7 | Mate (formerly ZB6) | — |

Preparing the final cage now follows one of three straight paths of at most
three White moves: ZB1; ZB2 → ZB3; or ZB2 → ZB4 → ZB5. ZB1, ZB3 and ZB5 play
the same queen move. ZB5 is never reached by reading down the list, because
ZB4 always supplies a move; it is reached only through ZB4's continuation.

## Controller

`kqk::half::Rule` gains `ZB7` and the new titles. After ZB4 the controller
remembers `AfterKingStep { corner }`, which supplies ZB5's move. The
corner-finish test expects ZB5 after the king step, and the rule count is 24.

## Verification

The exported graphs before and after were compared:

- The same 144,508 starts, each with the same longest line. The audit still
  reports a maximum of 47 White moves and a mean of 19.258089518.
- The same set of (position, White move, Black reply, next position).
- Only labels change: 440 ZB1 titles, 16 ZB3 → ZB5 after the king step,
  ZB5 → ZB6 and ZB6 → ZB7.
- 202,860 states instead of 202,852. Four positions × two orientations are
  reachable after ZB2 and after ZB4, and now keep separate memories.

Checkers updated to the new labels: continuations
(`explicit_continuations_check.py`), corner-finish alignment
(`kqk_half_external_corner_finish_check.py`, which now also requires ZB5's
move to exist and be unique), skipped conditions and terminal choices. The
example games carry the new labels.
`kqk_startup_phases_check.py` is historical and keeps the old labels.

These are implementation checks, not independent reviews or human practice.
