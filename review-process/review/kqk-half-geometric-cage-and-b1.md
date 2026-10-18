# KQK half-board geometric cages and explicit B1 cases

Reviewed instruction and runtime commit:
`42551ce16150b8cd7b4011b242f74a05338f2e65`.
Runtime source identity: `8f1acaab1c065cbe`; production source unchanged.
Reviewer: Codex. Date: 2026-10-19. Documentation-only adoption.

- **HG1 — Requested wording applied.** Remove the turn-dependent cage
  paragraph. B1 explicitly filters guarded or not-attacked queen destinations,
  then retains both existing corner exclusions before minimizing. Copy the
  three KRK half-board cases: rank only, file only, or either available axis's
  own minimum. Preserve ties and the phase-two continuation.
- **HG2 — Scope and controller agreement.** The controller already uses
  geometric cages and the same local B1 filters. No code change is needed.
  FR1 and FF1 match their prior committed text exactly. The three case bullets
  match KRK half-board exactly; the explanation distinguishes available moves
  from coexisting cages without importing a rook-only movement claim.
- **HG3 — Validation.** All 13 KQK half-board instruction tests pass in
  Ubuntu/WSL; six instruction-litmus tests and documentation checks pass.
  All five complete continuation audits and their negative controls pass.
  KQK half-board has 1,139,752 nonterminal reply edges checked with no gaps.
  Measured runtime files, instruction text, tests and checker match the
  retained adoption commit after line-ending normalization. No native
  Windows Rust execution or new full-game legality measurement is claimed.

Standing adoption is recorded in `PROJECT_DNA.md`; lasting validation and
reproduction are in `decisions/kqk-half-geometric-cage-and-b1.md`, with the
data under `decisions/evidence/kqk-half-geometric-cage-and-b1/`. Frozen review
packets and earlier measurements remain unchanged.
