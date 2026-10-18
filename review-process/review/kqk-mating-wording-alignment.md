# KQK mating-phase wording alignment

Reviewed documentation commit: `4e0463a03926576cb2c60af7168513826c0808b1`.
Runtime source identity: `5aea58a16fad4193` (unchanged).
Reviewer: Codex. Date: 2026-10-19. Documentation-only change.

- **MW1 — Exact alignment.** Cage-knight phase four and quarter-board phase
  five now have identical entry conditions, results and M1/M2 text, including
  whitespace. Only their phase numbers differ. Both say "Result: checkmate",
  use the quarter-board's existing conditional M1 king approach and finish
  with "M2 Mate. Move the queen to the mating square. This is mate."
- **MW2 — Meaning preserved.** Removing cage-knight's separate reminder to
  keep the queen on the cage lock square does not change M1: it instructs
  only a king move. Moves, continuations, finishing coordinates and controller
  source are unchanged. No new graph measurement is claimed.
- **MW3 — Checks.** An exact comparison of both mating-phase bodies passes.
  Both documents pass the existing written-continuation checks. Documentation
  links/dependencies and whitespace checks pass; the runtime source identity
  remains unchanged. The standing alignment preference is in PROJECT_DNA.md.
