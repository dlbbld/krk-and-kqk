# KRK quarter-board geometric cage adoption

Reviewed instruction, source and checker commit:
`6c2ffe5bc91a5919be76df8c366d382f86bff10d`.
Runtime source identity: `ba105d44de275add`.
Baseline: `bd240733d09d41a1a3815a3d1798e8e0364b8b2c`, runtime `85c2b8f9c8206ca2`.
Reviewer: Codex. Date: 2026-10-18. Adopted committed source, not a patched build.

- **QG1 — Requested wording applied.** Remove guarding from the geometric
  cage definition and remove its persistence note. State guarded destinations
  in C2, B2, B3, R1, FR1 and FF1; retain minima, non-crossing conditions,
  targets and continuations.
- **QG2 — Additional R2 condition accepted and implemented.** Daniel explicitly
  agreed to "the only rook move to a guarded square that re-establishes it".
  The helper becomes geometric; R1 and the remembered R2 restoration now
  filter guarding locally. Other affected rules already had local filters.
  The all-symmetry regression accepts both geometric Rc1/Rd1 restorations
  after R3 Kb2 Ke2, while R2 permits only guarded Rc1.
- **QG3 — Complete play preserved.** Graph payloads are identical except for
  their runtime identity headers: 180,048 states, 2,603,496 reply edges,
  identical moves, labels, memories, continuations and values. Independent
  python-chess replay and universal fixpoint verification pass for all
  175,168 legal starts; the maximum remains 36 White moves.
- **QG4 — Validation and reproducibility.** All 18 quarter-board Rust tests
  pass in Ubuntu/WSL, together with six instruction-litmus tests, the
  documentation gate and whitespace checks. Source identities were
  reconstructed from both retained commits. Checker, verifier dependencies,
  tests and instructions match the adoption commit after line-ending
  normalization. Native Windows Rust execution was not used.

Standing adoption is in `PROJECT_DNA.md`; the completed task is removed.
Lasting evidence and reproduction are in
`decisions/krk-quarter-geometric-cage-proposal.md`, with results and receipt
under `decisions/evidence/krk-quarter-geometric-cage/`. No new isolated
instruction-only review or human-practice evidence is claimed.
