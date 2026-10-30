# KQK quarter-board 1.1: a one-line cage proceeds to phase four

Development change, 2026-10-30, on `codex/knight-push`, requested by Daniel.

## Change

Rule 1.1's continuation now reads: "Then if this move produces mate, we are
finished. Otherwise, after any Black move, proceed to phase four if there is
a queen one-line quarter cage; otherwise proceed to phase two."

The one-line cage is the goal of the earlier phases. When 1.1 already reaches
it, play switches to the specific one-line instructions instead of first
checking phase two's maximum shrink. "Proceed to phase four" uses the usual
entry rule, so a final cage continues in phase five. Other phase-one
continuations are unchanged.

Example: Kb2/Qa1 against Kd8. 1.Qa7 (1.1) makes a one-rank cage with corner
h8; after 1...Kc8 the player no longer compares cage sizes (Qb6 would give
21 squares against 16). Phase four's 4.3 moves our king towards g6.

## Checks

All 144,508 starts mate under every permitted choice and Black reply.

| | Before | After |
| --- | --- | --- |
| Reachable position-and-method states | 293,464 | 293,544 |
| Mean longest line (White moves) | 15.555208016 | 15.555540178 |
| Longest line (White moves) | 37 | 37 |

The controller, the document model and the continuation checker implement
the new continuation; the live checks pass (see the commit). These are
implementation checks, not independent reviews.

Daniel asked for this as the first step before considering the same idea
(a phase four taken from KQK quarter-board) for KQK Knight Push.
