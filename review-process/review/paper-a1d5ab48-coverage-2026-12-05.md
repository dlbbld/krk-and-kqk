# Paper coverage checks, 5 December 2026

Reviewed commit `a1d5ab48982764c6a06a614065521ca54720cfc5`. Chess runtime source identity `443117dacc17f82e`.
Page references use the fresh 29-page Tectonic build with Daniel's approved wording change on page 2. That local change affects only the description of the Wikibooks rook example.

## Findings

1. **A change to the meaning of a Note can pass the check (medium).** The record says that a reworded Note cannot stay unchecked ([decision, line 18](../../decisions/note-claims-2026-12-05.md#L18)). The [matcher, line 378](../../tools/checks/note_claims_check.py#L378) recognizes only the opening words. In a copy of the [half-board Note, line 82](../../docs/methods/krk-half-board-method.md#L82), replacing “from Black's king” with “from the rook” still returned two Notes and an empty problem list against the fresh graph. With the rook on d4 and Black's king on e5 during rank play, the approach square d3 is a knight's move from e5 and adjacent to d4. Match the complete normalized Note text and add this wording change as a rejection test. The present wording passes the geometric check over 1,536 placements.
2. **A duplicate start can pass the half-board pairing (low).** The [start comparison, line 85](../../tools/checks/krk_half_pairing_check.py#L85) converts the starting boards to a set. I independently counted 175,168 roots and 175,168 distinct boards in the unaltered export. In memory I copied one root and its outgoing edges under a fresh node ID. The complete comparison succeeded and reported 175,169 roots. Require exactly one root per legal starting board and retain the duplicate as a rejection test. The current data and the half-board “yes” on page 9 are supported.

## Table 2 and the checks behind it

- Page 9 shows “yes” in all 27 cells, including instruction-model pairing and claims in the Notes for all three procedures ([table source, lines 597–605](../../paper/paper.tex#L597)).
- Rebuilt the Rust producers in Ubuntu and reran all three model comparisons. Half-board covered 313,984 paired states and 1,405,240 transitions from 175,168 legal starts with zero differences, a longest line of 37 and all five existing rejection tests passing. The quarter-board comparison passed. Knight Follow covered 288,336 paired states from 144,508 legal starts with zero gaps or mismatches.
- Reran the factual checks for all 13 printed Notes on fresh exports. All three result files matched the committed receipts after normalizing line endings. Reran the skipped-condition and mating-rule checks for each method. The six Notes tests and five quarter-board method-book tests passed.
- A fresh Lean 4.36.0 build of the quarter-board witness succeeded. The kernel checked the 36-move example. Lean reported only `propext`, `Classical.choice` and `Quot.sound` for `Quarter.quarter_board_attains_36`.

## Manuscript and build

- Page 2 describes the Wikibooks lesson as illustrating both ideas from the same starting position, White Kb1 and Ra1 against Black Ke4 ([source, lines 149–151](../../paper/paper.tex#L149)).
- The isolated build read the paper's bibliography, 13 figure PDFs and three generated instruction files. All three regenerated excerpts matched the submission inputs after line-ending normalization. The final log contained no unresolved references or citations and no overfull boxes. All 58 internal PDF links resolved. Appendices A, B and C begin on pages 15, 20 and 26. The tracked PDF was preserved.
