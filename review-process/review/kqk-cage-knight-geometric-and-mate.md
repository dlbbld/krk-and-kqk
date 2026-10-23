# KQK cage-knight geometric cages and merged mating phase

Reviewed source, instruction, test and checker commit:
`a223dadf1f6d12508858c93ea9bbac1e244d3d5b`.
Runtime source identity: `8f1acaab1c065cbe`.
Baseline commit: `6f84f7a908cb99947e4afa616c5ff37cde7ade40`, runtime `ba105d44de275add`.
Reviewer: Codex. Date: 2026-10-19. Adopted committed build, not a patched experiment.

- **CG1 — Geometric definition and local safety applied.** Remove the
  legal-position qualifier, turn-dependent safety paragraphs and persistence
  note. C1 and K2 explicitly choose guarded or not-attacked destinations.
  C1 retains validity. C2's continuation tests for a cage: an edge-queen
  cage necessarily has at least 16 squares. Shared geometry and the other
  method controllers are unchanged.
- **CG2 — One mating phase.** Phase four is "mate", entered with a final
  cage. M1 is the conditional king approach formerly T1, continuing at M1;
  M2 is the former M1 fixed mating move. Update examples, tests and controller
  memory. Initial occupancy of the support mating square goes directly to
  M2; arrival under M1 selects M2 on the next turn.
- **CG3 — Complete play preserved.** After mapping old T1 to M1, old M1 to
  M2 and ReachSupport to Mate, every graph row agrees: 193,772 states and
  1,764,896 edges. Independent python-chess replay and universal fixpoint
  verification confirm all 144,508 legal starts mate, maximum 33 White moves.
- **CG4 — Checks and identities.** All 33 cage-knight Rust tests pass in
  Ubuntu/WSL; all five complete continuation audits and negative controls
  pass. Six instruction-litmus tests, the continuation-condition unit test,
  documentation gate and whitespace checks pass. Both runtime identities
  were reconstructed from retained commits. Measured source, tests,
  instructions, checkers and verifier dependencies match the adoption commit
  after line-ending normalization. Native Windows Rust execution was not used.

Standing adoption is recorded in `PROJECT_DNA.md`. Lasting evidence and
reproduction are in `decisions/kqk-cage-knight-geometric-and-mate.md` and its
data under `decisions/evidence/kqk-cage-knight-geometric-and-mate/`. No new
independent instruction-only review or human practice is claimed.
