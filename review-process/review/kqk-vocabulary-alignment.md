# KQK shared vocabulary alignment

Reviewed documentation and export-test commit:
`1b2258303c1f66bd5090cbe8bc8ccc2804cca6b3`.
Runtime source identity: `5aea58a16fad4193` (unchanged).
Reviewer: Codex. Date: 2026-10-19. Documentation alignment, no runtime change.

- **VW1 — Shared vocabulary.** Quarter-board now has Distances, Cages, and
  Edges and finishing squares subsections. Shared king-distance, queen
  knight-distance, cage and cage-size definitions match cage-knight wording.
  Quarter-board's distinct cage restrictions and shrink-target definitions
  remain; its target-distance definition moves under Distances. The queen
  knight-distance definition replaces the equivalent generic knight-distance
  sentence. The cage definition drops "In a legal position" to match the
  shared geometric wording; the instructions still require a legal start.
- **VW2 — Complete finishing section copied.** Edges and finishing squares
  matches cage-knight exactly, including the empty-edge-line definition, all
  three finishing-square definitions, the table's introduction and eight rows.
  The existing quarter-board table moves from Explanation to The words;
  all coordinates are unchanged and no duplicate table remains.
- **VW3 — Validation.** Exact shared-definition and full finishing-section
  comparisons pass. Playing instructions match the prior commit exactly.
  Both methods pass written-continuation checks. All six instruction-export
  tests pass after updating the existing table-location expectation: the
  quarter-board definition table now belongs in instruction-only exports.
  Documentation links/dependencies and whitespace checks pass. Runtime source
  identity is unchanged; no new game-graph measurement is claimed.

The standing alignment preference is recorded in PROJECT_DNA.md. Existing
frozen instruction-review packets retain their original contents and identities.
