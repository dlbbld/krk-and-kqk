# KRK half-board explicit king steps adopted

Reviewed source and instruction commit: `94d00ebbabf7ee74f9c85790c7cfbdb17d184132`.
Runtime source identity: `85c2b8f9c8206ca2`; production controller unchanged.
Reviewer: Codex. Date: 2026-10-18. No patched production build.

- **A1 — Requested wording implemented.** FR5 states target rank, target
  file, otherwise diagonal; FF5 states target file, target rank, otherwise
  diagonal. Remove the glossary movement paragraph and redundant outside-cage
  restriction. Preserve the target definition and FR1/FF1 continuations.
  Daniel explicitly accepted the missing straight-step case, resolving K2/K3
  from the preceding proposal review.
- **A2 — Exhaustive local agreement.** All 13,104 approach positions on
  each axis match the three written cases and stay strictly on the king's
  side of the active rook line. Both axes cover 3,024 parallel, 1,260
  perpendicular and 8,820 diagonal steps. These are placement/axis counts,
  not graph-node or full-game counts. No controller edit was needed.
- **A3 — Validation.** All five KRK instruction tests passed in Ubuntu/WSL;
  all six Python instruction-litmus tests and the documentation gate passed.
  Native Windows Rust execution was not used. Runtime, test and instruction
  files match the cited commit after line-ending normalization. No new
  full-game bound, human-usability result or independent reading is claimed.

Standing adoption is in `PROJECT_DNA.md`; evidence and reproduction are in
`decisions/krk-half-geometric-cage-proposal.md`, with the receipt under
`decisions/evidence/krk-half-explicit-king-steps/`. The resolved task was
removed. The separate cage/B1/tightening proposals remain pending.
