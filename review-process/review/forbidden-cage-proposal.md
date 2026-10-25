# Forbidden cages: one definition — proposal

Reviewed commit: `7c669d7` (method text as at `55bb4d3`).
Runtime source identity: `041c1462a97adcf7`.
Claude Code, 2026-10-25, at Daniel's request, as preparation before the cage
naming rewrite. Nothing is adopted. The experiment builds below are throwaway
copies of `src/`, labelled as experiments; production is unchanged.

## FC0 — Daniel's direction

Settle forbidden cages first, with one definition and no second concept. Talk
of the queen being a knight's move from a corner rather than of six-square
cages, because that is the picture a player sees.

## FC1 — The two descriptions are the same set

A quarter-type block runs from the queen's square to a board corner, both
included. It has six squares exactly when it is 2×3 or 3×2, which puts the
queen a knight's move from the block's corner (c7 or b6 for a8, and the same
at the other corners). Checked over all 196 queen-corner blocks: no
difference. A six-square cage therefore never stands in the middle of the
board. "Six squares" and "the queen is a knight's move from the cage's
corner" name the same blocks.

The phrase "a knight's move from a corner" is used deliberately. "Queen knight
distance" is already defined relative to Black's king; the corner phrase is
the one KQK half-board's B1 already uses.

## FC2 — Proposed text (KQK quarter-board and knight approach)

Fold the exclusion into the cage definition and delete the separate term:

> **Cage.** Consider the rectangular blocks of board squares whose opposite
> corners are the queen's square and a board corner, including both.
>
> We call such a block a **cage** when Black's king occupies a square of the
> block that is not on the queen's rank or file, our king is outside the
> whole block, and the queen is not a knight's move from the block's corner.

Then:

- Delete the **Forbidden cage** definition.
- Delete "excluding the forbidden cages" from KQK quarter B1, the phase-two
  entry, A1, R1, R2 and L2, and from knight approach C1, K1, K2 and F3. The
  new definition already excludes those blocks wherever a rule makes, keeps
  or compares a cage.
- Knight approach phase one: "**Enter if:** there is no cage." and
  "**Exit state:** a cage."
- Explanations: the "Forbidden cages" and "Forbidden cage sizes" sections
  keep the stalemate reasoning and the list of corner pictures, under a
  heading such as "Why the queen may not stand a knight's move from the
  cage's corner". Each sentence that calls a cage "forbidden" or "not
  forbidden" (31 occurrences in the two methods) says instead that the
  block is not a cage, or simply "a cage".

## FC3 — Measured: no move changes

**KQK quarter-board.** Its controller counts six-square blocks as cages and
lets the rules exclude them. Experiment V1 (build `408a72e99c9ca011`) changes
only the cage test to exclude them. Its complete graph is identical to
production in every position, move, reply, successor and label (293,848
positions, 2,119,880 moves; `graph_relabel_check.py` with no mapping).

**Knight approach.** Its controller already uses a single predicate,
`cage_excluding_forbidden`, for every entry test, continuation and rule. The
proposed text describes what the code already does, so no code changes.

**Where six-square blocks occur at all.** In both methods, only in starting
positions (464 of 144,508). In KQK quarter-board, phase zero handles all of
them (ZB1 440, ZA1 8, ZB2 16). In knight approach: C1 440, ZA1 8, ZB1 16.
They never arise later in play. This is why the entry and continuation tests
("there is no cage", B2's and C2's "if there is a cage") cannot read
differently.

## FC4 — KQK half-board keeps its own rule, worded with the same picture

KQK half-board excludes "queen destinations a knight's move from a corner if
Black's king is in that corner or at king distance one from it" (B1). FR1/FF1
say "without moving to knight distance from Black when Black is in a corner".

Experiment V3 (build `5b38947fe41e3d69`) replaced both with "the move must not
leave Black in a six-square quarter cage". It fails: 152 of 144,508 starts no
longer mate. The half-board exclusion is genuinely wider, because it also
covers Black next to the corner, so it cannot be merged with the quarter-board
definition. It already speaks of a knight's move from a corner.

Optional wording alignment, with no move change: FR1/FF1 could say "without
moving the queen a knight's move from Black's corner when Black is in a
corner". When Black stands in the corner, knight distance from Black and a
knight's move from that corner are the same squares. All three queen methods
would then describe the trap by one picture.

## FC5 — Order and checks

1. Daniel decides FC2 (and the optional FC4 wording).
2. Edit the two documents. Change the KQK quarter controller's cage test as
   in V1, so code and text say the same thing. Rename
   `cage_excluding_forbidden`, a label-free source change.
3. Export the graphs and require identity with the current ones
   (`graph_relabel_check.py`, no mapping). Run the continuation, exit-state,
   condition, choice-count and document checks, and the Python and Rust
   tests.
4. Record the decision in PROJECT_DNA.md and close the "six-square blocks are
   not cages" task in TASKS.md. Then continue with the cage naming proposal,
   whose CN6 "forbidden cage" item disappears.

Codex's assessment (D4) recommended doing the naming first and treating this
as a separate adoption. This proposal keeps it separate, as Daniel asked, and
FC3 supplies the check Codex required: the entry and branch predicates were
compared on the complete graphs, not assumed.
