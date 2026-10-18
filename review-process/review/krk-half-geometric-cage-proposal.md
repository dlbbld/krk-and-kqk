# KRK half-board geometric cage and B1 proposal check

Reviewed repository commit: `61c8a53a3c7d520a6eaa2b0949fcd57b666ef8d0`.
Runtime source identity: `85c2b8f9c8206ca2`; no new production build.
Literal comparison source: `330e202`, raw SHA-256
`95da72f8a3c725738c9e581d0db88df9f24eeb5b9cffb1c86dc7d8c99a94d263`.
Proposal checker: `51eaf9b`. Reviewer: Codex. Date: 2026-10-18.

- **P1 — Guarded B1 included and candidate sets preserved.** Kb3/Ra3 against
  Kb5 supplies B1 Ra4. Explicit local safety before the independent axis
  minima produces zero differences on all 87,360 uncaged legal White boards.
  All 2,856 attacked-and-guarded B1 choices remain.
- **P2 — No guarded same-axis tightening.** All 62,720 geometric tightening
  moves on each axis leave the rook beyond our king's guard. In a rank cage,
  our king is at least one rank behind the old rook line and a tightening
  destination at least one rank ahead. Retain FR1/FF1's unattacked condition;
  no guarded alternative is needed there. This result does not concern B1
  creation or cross-axis optional switches.
- **P3 — Pure geometry matches the controller structure.** The production
  cage helper is already turn-independent; B1 supplies its own capture-safety
  filter and FR1/FF1 require unattacked destinations. Ka1/Ra4 against Kb5 is
  geometrically caged with Black to move even though Kxa4 is legal.
- **P4 — Entry and resumption distinction is consistent.** A phase reference
  tests entry; a named rule resumes directly without the phase entry test.
  This retains existing control flow and does not add a global playing check.
- **P5 — Wording details.** In B1, cage-type availability means what eligible
  rook moves can create, after the safety filter. Keep phase two's later
  direction choice. The earlier active-rank/active-file king-boundary wording
  is still an outstanding diagnostic point.

This is a checked proposal for discussion. No adopted method text or production
controller has changed. Lasting evidence, the geometric argument and draft
entry wording are in `decisions/krk-half-geometric-cage-proposal.md`.
