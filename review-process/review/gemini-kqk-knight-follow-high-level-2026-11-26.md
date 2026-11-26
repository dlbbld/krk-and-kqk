# KQK Knight Follow high-level review by Gemini, 2026-11-26

Candidate commit `cd5a4965c298db770d35e1e5af50b940f49f0143`
Runtime source `c2ae5cb5aed561e8`

Gemini 4 Argon High independently implemented the written method using the
high-level packet. All **144,508** legal starts mate under every permitted
choice and legal reply. The maximum is **31 White moves** and the mean of
the longest line from each start is **14.382788496**. The author comparison
matched all **461,728** board–move pairs, their rule labels and the longest
line at every start. Neither turn can reach a third occurrence. The run
found no rule-choice gaps, one-move violations or continuation mismatches.

Gemini replayed 17 PGNs and 18 worked examples and checked 26 SVG diagrams.
The findings concern the illustrated material and wording.

- **CF-01.** Show a Black reply that establishes knight distance after
  2.2, completing the currently unillustrated branch of that rule.
- **CF-02.** Link the existing PGN that shows the 4.1 detour around the
  cage.
- **CF-03.** Link the edge-rank inversion and the three-move preparation
  already shown in the unlinked PGNs.
- **CF-04.** Clarify Black's intervening reply in the overview, the
  position-specific scope of the 0.1 caption, and the phase-four
  table lookup by target-cage corner.
- **CF-05.** Gemini suggested explicitly naming the edge ranks and files.
  Its own reading used the existing definitions and ordinary chess usage.

The separate instruction-only review remains pending. Full findings,
verification and frozen artifacts are in the [permanent review record](../../decisions/gemini-high-level-kqk-knight-follow-2026-11-26.md).
