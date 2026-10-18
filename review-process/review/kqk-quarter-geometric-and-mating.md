# KQK quarter-board geometric cages and aligned mating rules

Reviewed instruction, controller, test and checker commit:
`85961a016306e1829f74cee1a95285488c54b587`.
Runtime source identity: `5aea58a16fad4193`.
Before-change commit: `43fa510523979a2a0052727522b3646a1e87161d`,
runtime source identity `8f1acaab1c065cbe`.
Reviewer: Codex. Date: 2026-10-19. Committed build, not a patched experiment.

- **QG1 — Requested geometric definition and explicit safety.** Remove the
  turn-dependent protection paragraphs and persistence note. B1, phase-two
  entry and A1, R1 and R2 state guarded-or-not-attacked queen destinations.
  Preserve existing forbidden-cage exclusions, minima, ties and continuations.
  B1 still permits any eligible cage. L2 now checks its unchanged written
  safety condition locally, since the cage helper no longer supplies it.
- **QG2 — R2 clarifications adopted explicitly.** Daniel confirmed continuing
  with R1, not phase one. He also approved "without reaching or crossing
  Black's rank or file": Ka1/Qb1 against Kd2 otherwise permits guarded Qb2+,
  which lands on Black's rank and loses the cage. With this strict boundary,
  the smaller rectangle preserves the geometric cage as a consequence; remove
  the redundant filter from both instruction and controller. Tests cover the
  example's eight orientations and all selected R2 moves over legal phase-three
  placements. L1/L2 keep their existing permitted line-landing moves.
- **QG3 — Finish aligned.** M1 conditionally approaches the support mating
  square and continues with M1 after Black replies. M2 moves the queen to
  the fixed mating square. Phase five and all finishing squares are unchanged.
- **QG4 — Complete verification.** All 293,128 states and 2,118,256 reply
  edges match the prior graph after only the requested M1/M2 label mapping.
  Independent python-chess replay and universal-value computation confirm
  all 144,508 legal starts mate, with maximum 37 White moves. All 21 relevant
  Rust tests pass in Ubuntu/WSL. The six instruction-litmus tests, one
  continuation-condition test, documentation gate and whitespace check pass.
  All five complete continuation audits and their negative controls pass;
  this method has 2,117,144 checked nonterminal reply edges with no current
  continuation gaps. No native Windows Rust execution is claimed.

Lasting adoption, reproduction and evidence are recorded in
`decisions/kqk-quarter-geometric-and-mating.md` and
`decisions/evidence/kqk-quarter-geometric-and-mating/`. Runtime identities were
reconstructed from the exact retained commits, and measured artifacts matched
the adoption commit after line-ending normalization. These checks are not
isolated instruction-only reviews or evidence about human practice. Existing
frozen review packets and earlier measurements retain their original identities.
