# KRK half-board entry convention adoption

Reviewed repository commit: `e9d248e1a4c3a5af7e5bb1d457a0fd5bf79a16d3`.
Runtime source identity: `85c2b8f9c8206ca2`; production source unchanged.
Reviewer: Codex. Date: 2026-10-18. Documentation-only follow-up.

- **E1 — Accepted convention applied.** Daniel explicitly accepted checking
  entry when starting the method or proceeding to a phase, while continuing
  directly at a named rule without rechecking phase entry. The exact accepted
  paragraph is now in the KRK half-board reading instructions. This does not
  introduce a check after every Black reply or change the controller.
- **E2 — King-movement question located.** FR5 and FF5 use the shared
  "Moving our king towards a square" definition. Its "rook's rank or file"
  wording is the outstanding boundary point: rank play uses the rank, file
  play the file. The clarification has not been adopted or applied in this
  follow-up. The cage, B1 and tightening proposals also remain pending.

The adoption is recorded in `PROJECT_DNA.md` and
`decisions/krk-half-geometric-cage-proposal.md`; `TASKS.md` separates it from
the remaining proposals. Original review inputs and measurements are unchanged.

Validation: `python tools/doc_gates.py` passes; all six instruction-litmus
tests pass; `git diff --check` passes. No new measurement or build is claimed.
