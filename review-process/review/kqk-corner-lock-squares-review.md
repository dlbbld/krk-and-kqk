# Review: corner-level cage lock squares

Reviewed commit: `5dce3834580382902168493bb73a70ca9ee5114d`.
Runtime source identity: `dbdbac687a2d3632` (recomputed from committed source).
Codex, 2026-10-25. Review only; no method, controller or checker modified.

## CL1 - P1: support mating square is undefined when quarter-board L3 needs it

The new definition in `docs/methods/kqk-quarter-board-method.md:60` selects
the support mating square from "the table row of the cage lock square our
queen stands on". However, L3 (line 237) needs this target while the queen
has not yet reached its cage lock square. No table row then satisfies the
new definition. The identical definition in the knight approach does not
cause this particular failure: its king approach follows final confinement.

Concrete legal start: White Ka1/Qb2 against Kd1, White to move
(`8/8/8/8/8/8/1Q6/K2k4 w - - 0 1`). This is a rank cage towards h1.
Phase zero does not apply, phase one skips, phase two has no eligible
shrink, phase three skips the existing one-line cage, and phase four needs
L3. The one-line cage's lock is e2 and its support mating square is g3.
The queen stands on b2, not on either lock of h1 (e2 or g4). The new
occupied-lock definition therefore supplies no target for L3's king-distance
comparison. The controller still correctly plays Ka2, as the existing test
`line_following_king_can_take_a_step_with_unchanged_distance` confirms.

**Method correction proposed!!!!!!** Define the support mating square from
the one-line cage's selected lock square, without requiring the queen to
occupy it. Suggested shared wording:

> **Support mating square.** The square in the table row of the one-line
> cage's cage lock square. It is a knight's move from the corner.

This gives g3 before Qe2 in the example and the same target after arrival.
It preserves the corner-level lock-square definition and all controller
moves. Daniel's agreement is required before adopting this repair; nothing
is changed by this review. The table checker validates final cages but does
not check this pre-final lookup, so its passing result cannot resolve CL1.

## Previous findings

- **KC1 resolved:** quarter-board ZB1/ZB2 now explicitly select the corner's
  lock square on the queen's rank or file, independently of a current cage.
  ZB3 explicitly uses the remembered corner's other lock square.
- **KC2 resolved:** the earlier record correctly attributes the baseline
  identity to `7c669d7` and explains the unchanged KQK sources at `18be36b`.
- **KC3 resolved:** the queen negative control now expects `FR4/FF4` and
  retains the real injected wording error; the earlier diagnosis and task
  are corrected.

## Focused validation

- Read every changed source/document/checker and the new graph receipts.
  The current source identity matches the new decision record.
- All three eight-row finishing tables are identical, including coordinates
  and row ordering.
- All five methods pass continuation-text matching, continuation symmetry
  and whole-rule rank/file symmetry. The corrected queen body-symmetry
  negative control detects its injected error.
- Five focused existing Rust tests pass under Ubuntu/WSL: the L3 example,
  three quarter-board startup tests, and the knight corner-finish test.
- Document dependency/link gates and whitespace checks pass.
- No full graph comparison or complete verification suite was rerun.
  Graph identity is reported by the retained receipts, not independently
  remeasured by this review.

No new controller defect found. CL1 is a new written-target gap in the
pre-final part of the quarter-board method.
