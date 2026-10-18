# KRK half-board B1: explicit rank/file cases

Reviewed repository commit: `364076bce5d37764ea7ef14540bac0776332c62e`.
Runtime source identity: `85c2b8f9c8206ca2`; production source unchanged.
Reviewer: Codex. Date: 2026-10-18. Documentation-only follow-up.

- **B1 — Explicit cases restored.** Among eligible rook moves, state rank
  only, file only, or both types available. Choose the smallest cage on
  the available axis, with either axis's minimum permitted in the third case.
  Preserve safety, all ties and the continuation to phase two.
- **B2 — Coexistence distinguished from availability.** Rank and file cages
  can coexist on a board. B1 starts without either; one rook move cannot
  create both because the other coordinate is unchanged. The two available
  cage types therefore correspond to different moves in B1. Black's reply
  can leave both cages, and phase two then permits either direction.
  Codex corrected its initial suggestion about creating both with one B1
  move before applying the wording.
- **B3 — Checks.** The three cases preserve the existing union of independent
  axis minima. The controller and existing exhaustive evidence are unchanged.
  Documentation gate, six instruction-litmus tests and whitespace checks pass.

The explanation is in the method document; lasting reasoning is in
`decisions/krk-half-geometric-cage-proposal.md`, with standing presentation
direction in `PROJECT_DNA.md`. No new full-game measurement is claimed.
