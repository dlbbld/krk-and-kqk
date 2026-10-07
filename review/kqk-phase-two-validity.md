# Phase two still needs valid L cages

Read-only verification, 2026-10-08. No playing-rule or implementation change.

Phase two enters with a valid cage that is neither an L cage nor the final
cage. That starting validity does not guarantee that every later geometric
knight-distance queen placement remains valid.

Example: White Kh1, Qe2; Black Ka1, White to move.

`8/8/8/8/8/8/4Q3/k6K w - - 0 1`

The starting cage has three unattacked squares: a1, b1 and c1. It is valid,
not an L cage and not the final cage. The existing Q1 does not apply.

If L1's destination need only have knight-distance geometry, Qc2 would be
allowed: it does not cross Black's rank or file and keeps White's king outside
the rectangle. However, only a1 remains unattacked, so the move stalemates Black.
The current definition correctly rejects this move. The current implementation
instead selects Qd2 under L2, creating the final cage.

The complete analysis checked all 57,984 graph states where phase-two rules
apply against the independent interpretation in `review07_check.py`. Removing
only the minimum-two-unattacked-square test from L1's destination cages changes
4,336 states and introduces 4,752 stalemating moves. All affected states have
Black in a corner. Starting validity and L2's validity condition were retained.
Every original move set and rule label matched before applying the experimental
relaxation. Graph source identity: `4b2d91e16e14f91e`; KQK rule source unchanged.

Keep validity in the definition of an L cage. L1 already uses that definition,
so no extra validity clause is needed in its wording. Moving between L cages
belongs to phase three and has its own previously identified corner-stalemate
cases. The retained all-corners quick-task idea is not adopted and therefore
does not bypass these positions in the current method.
