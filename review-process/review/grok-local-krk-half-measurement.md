# Grok KRK half-board measurement follow-up

Reviewed repository commit: `0957dbef712bd42e8bc4f446081280fa151a147e`.
Runtime source identity: `85c2b8f9c8206ca2` (committed repository source;
no new production build measured). Frozen independent selector: `1dfed8a`,
raw SHA-256 `0f22265a231f98a4bf81bfa320d15e921f8d97ff9014bf7e98de66c31874f0a7`.
Measurement artifacts and coordinator checker: `d073dd4`.
Reviewer: Codex coordinator. Date: 2026-10-18.

- **G4 — Full measurement reproduced.** All 175,168 legal starts mate under
  every permitted choice and reply. Maximum 47 White moves; sum of per-start
  longest lines 3,850,576; mean 21.982188527584945. The unchanged submitted
  harness yields 314,640 nodes and 1,408,728 edges, with no failure or cycle.
- **G5 — Draw and witness checks pass.** Separate graph code reproduces every
  state length. Independent SCC/path-count checks exclude actual-history
  repetition on both turns; the 47-move bound excludes the fifty-move draw
  from starting clock zero. The submitted PGN legally replays through the
  unmodified selector, with all White rule labels verified, to 47. Rh8#.
- **G2 — Reachability question closed.** None of the 18,416 reachable phase-one
  resume nodes has a cage. Grok's extra entry recheck at B1 therefore never
  changes reachable play. No additional playing instruction is adopted.
- **G3 — Measurement stage complete for this frozen reading.** The selector,
  reading and inputs retain their first-stage hashes. Other interpretations
  remain unmeasured. Model/access provenance remains self-reported, with no
  full transcript or original raw console log supplied. The coordinator's
  reproduced raw output is retained separately.

Lasting results, exact identities and reproduction commands are recorded in
`decisions/instruction-litmus-grok-local-krk-half.md`; the comparison is in
`decisions/instruction-litmus-comparison.md`. The two completed Grok tasks
have been removed from `TASKS.md`. This is a successful formal first test
of the frozen reading; human practice and the publication gate remain separate.
