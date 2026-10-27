# KQK quarter-board L3 split; M1 "even if it is not closer than now"

Development change, 2026-10-27, on `further-ai-review`, requested by Daniel
for the review finding that "smallest king distance" is not always a strict
reduction (Codex and Grok, KQK quarter-board M1/L3; the named ZB4/ZB5 rules no
longer exist).

## Change

KQK quarter-board L3 is split:

- **L3 Approach the support mating square.** If our king is not on the
  support mating square, move it to an available square outside the queen
  quarter cage with the smallest king distance to the support mating square,
  even if it is not closer than now - Then after any Black move, continue with
  L1.
- **L4 Temporarily leave the support mating square.** Move our king from the
  support mating square to an available square outside the queen quarter cage
  at king distance one from it - Then after any Black move, continue with L1.
  As the last rule of phase four, L4 does not start with "If" (instruction
  structure, 2026-10-27); L3 has already handled every other case.

M1 in KQK quarter-board and in the knight approach now ends "…with the
smallest king distance to the support mating square, even if it is not closer
than now". Daniel considered "reducing the king distance" first; it was not
adopted because the closest available square is sometimes no closer, as the
knight approach's own example (Ke7 from e8) shows.

Knight approach phase four and KQK quarter-board phase five are now
identical apart from the phase number.

## Checks

Moves are unchanged; the controller labels the support-square case L4. KQK
quarter-board: 144,508 starts mate, 293,464 states, mean 15.555208016,
longest line 37, as before. The document model, continuation, skipped-condition
and full-check helpers know L4.

These are implementation checks, not independent reviews or human practice.
