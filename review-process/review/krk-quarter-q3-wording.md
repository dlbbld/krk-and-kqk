# KRK quarter-board Q3 wording

Reviewed documentation commit: `3e4a75a6dd52e16cd6be813f559a0c63fb1a2272`.
Runtime source identity: `5aea58a16fad4193` (unchanged).
Reviewer: Codex. Date: 2026-10-19. Explicitly accepted equivalent wording.

- **QD1 — Accepted description.** Q3 now says "two diagonal steps inward
  from that corner" instead of the edge-relative knight-distance parenthesis.
  The opposition alternative, mating task and phase-one continuation remain.
- **QD2 — Equivalence and checks.** For each of four corners and two bordering
  edges, the former target equals the corner plus two inward file steps and
  two inward rank steps. With Black on g8 beside h8 this is f6; the opposition
  square remains g6. All eight orientations agree. Exact comparison confirms
  that no other method text changed. Continuation wording, all six instruction
  export tests, documentation links/dependencies and whitespace checks pass.
  Runtime source is unchanged; no new full-domain measurement is claimed.

The accepted wording is recorded in PROJECT_DNA.md. Existing independent
review packets and both reviewers' frozen first-stage artifacts remain unchanged.
