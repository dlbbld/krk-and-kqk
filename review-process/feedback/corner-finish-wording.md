# Reply to the corner-finish review: W1

Review snapshot: `723644c`, reviewing `86fd797` and runtime source identity
`3dff09a0c66ff190`. Date: 2026-10-23.

## W1 — Explicit finishing-table row selection

Accepted, with Daniel's requested placement. The half-board procedure's
opening remembers Black's starting corner throughout the procedure.
Preparation uses that target corner's cage lock squares. The mating
subsection selects both finishing squares from the table row matching the
cage lock square our queen stands on. The knight approach mating phase
uses the identical row-selection sentence.

Daniel's follow-up also aligns KQK quarter-board phase five with this same
sentence. All three mating sections now explicitly select the finishing
squares using the queen's occupied cage lock square.

There are still two possible cage lock squares for each target corner
during preparation; the queen's occupied lock square identifies one row
when mating starts. No move, priority, continuation, table coordinate or
controller changes.

Checks passed: document links and exchange dependency gate; matching M1/M2
wording between the two methods; all eight half-board finishing-table rows;
both example games and all four complete variation paths with rule labels.
The runtime source identity remains `3dff09a0c66ff190`.

The adopted clarification is retained in the two method documents and
PROJECT_DNA.md; no permanent file depends on this reply.
