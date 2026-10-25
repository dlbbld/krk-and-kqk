# Cage lock squares at corner level

Decided by Daniel on 2026-10-25, for KQK quarter-board and KQK knight approach.
It resolves the review finding that, once the knight's-move corner block was
no longer a cage, KQK quarter-board ZB1/ZB2 named "the cage lock square"
where no one-line cage existed to define it. Daniel's earlier restriction of
the cage lock square to one-line cages is withdrawn.

## Change

Both methods now share one "Finishing squares" section, with the same table
as KQK half-board:

- **Cage lock squares.** Each corner has two, listed in the table.
- **Cage lock square of a one-line cage.** For a rank cage, the cage lock
  square of its corner on the queen's rank; for a file cage, the one on the
  queen's file.
- **Support mating square.** The square in the table row of the one-line
  cage's cage lock square. It is a knight's move from the corner.
- **Mating square.** One step diagonally inward from the corner.

The two orientation tables are replaced by the single eight-row table. The
"final cage" definition is unchanged: a one-line cage with our queen on its
cage lock square.

Rules:

- Knight approach **F1**: "If Black is in a corner, move the queen to a cage
  lock square of that corner." Note: "In positions reached here, the queen
  can reach exactly one of the two cage lock squares, and this move creates
  the final cage."
- KQK quarter-board **ZB1/ZB2**: "the cage lock square of Black's corner on
  the queen's rank or file". **ZB3**: "the other cage lock square of the
  remembered corner". **L1/L2**: "the cage lock square of the one-line cage".

The knight-approach controller's F1 now selects queen moves to the corner's
two cage lock squares, instead of a one-square step towards the nearest edge.

## Support mating square before the queen reaches its lock

Daniel approved this definition correction on 2026-10-25. The initial wording
selected the row of the cage lock square our queen already occupied. KQK
quarter-board L3 needs the support mating square before that arrival. The
definition now uses the one-line cage's selected lock square, whether or not
the queen occupies it, with identical wording in both methods.

For White Ka1/Qb2 against Kd1, the rank cage's corner is h1 and its lock square
is e2. That row defines the support mating square as g3 while the queen is
still on b2. L3 therefore has its target before the final cage exists.

This changes no table coordinate, playing move, priority, continuation or
controller. Focused checks confirm the two definitions match, their tables
are unchanged, and the existing table reader selects the same rows. Document
links and dependency/whitespace checks pass. No new graph export, move-count
measurement or Rust test run is needed for this definition correction; the
runtime source remains `dbdbac687a2d3632`.

On 2026-10-25 Daniel also approved shortening the mating-section guidance to
"Use the support mating square and mating square of the final cage."
This wording is shared by quarter-board ZB4 and M1 and knight approach M1.
The final cage is present in all three contexts, so its selected lock square
already identifies the same table row. This is a wording tidy-up only.

## Verification

- **Table selection.** For all 44 one-line queen placements, the rule "on
  the queen's rank (rank cage) or file (file cage)" gives the square the
  former rank/file tables gave. The eight rows equal KQK half-board's.
- **F1.** In all 416 reached F1 decisions, exactly one legal queen move goes
  to a cage lock square of Black's corner, and it is the move the former
  wording gave.
- **ZB1/ZB2.** With the queen a knight's move from the corner (c7 or b6
  against a8, and mirrors), exactly one of the corner's lock squares lies on
  the queen's rank or file: d7 for c7, b5 for b6.
- **Graphs.** Before: build `9e0f48f0949b9428`. After: build
  `dbdbac687a2d3632`. `graph_relabel_check.py` with no label mapping finds
  every position, move, reply, successor and label identical:
  KQK quarter-board (293,848 positions, 2,119,880 moves), knight approach
  (193,772 / 1,764,832), and KQK half-board as a control (202,852 /
  1,141,176). Receipts are in
  [`evidence/kqk-corner-lock-squares/`](evidence/kqk-corner-lock-squares/).
- `kqk_final_cage_table_check.py` now reads the single table and selects
  each one-line cage's row by the written rule.

A 2×2 block (queen b7 against a8, and mirrors) is both a rank cage and a
file cage, so both lock squares lie on the queen's lines. With White to move
it never occurs, because the queen would be giving check, and no rule looks
it up. It needs no rule or explanation.
