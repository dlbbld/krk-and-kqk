# Local Gemini KRK half-board measurement follow-up

Reviewed repository commit: `03b3d1c820a8435c0d69867028f898a6a27ca86b`.
Repository runtime source identity: `85c2b8f9c8206ca2` (committed source;
no new production build). Frozen independent selector: `330e202`, raw SHA-256
`95da72f8a3c725738c9e581d0db88df9f24eeb5b9cffb1c86dc7d8c99a94d263`.
Measurement artifacts and coordinator wrapper: `6a8b6d5`.
Reviewer: Codex coordinator. Date: 2026-10-18.

- **A1 — Initial witness corrected by the reviewer.** The new report correctly
  recognizes that Kc7 blocks Re7-b7. The initial reading and source remain
  frozen, and no method correction follows from that invalid witness.
- **A3 — Four separate numerical results reproduced.** The entire generated
  JSON is byte-for-byte identical to the supplied JSON. Each reading mates
  from 175,168 starts with maximum 47. Means are 22.018679 (unattacked,
  either-axis minima), 20.702959 (unattacked, global minimum), 21.982189
  (legal capture, either-axis minima) and 20.667154 (legal capture, global
  minimum). The third reading matches Grok's exact sum of 3,850,576.
- **A4 — Original draw-verification claim unsupported by its harness.** The
  actual-board-repetition function returns false for every resolved start
  and is never called. The harness counts overlaps but does not test their
  reachability. Its unused repetition failure flag cannot certify history.
  The original report and code are retained unchanged.
- **A5 — Separate coordinator history checks pass for all readings.** Extra
  graph code reproduces every state length and checks real paths on both
  turns. The 16 cyclic White projections never repeat on a real line; Black
  projections are acyclic. The 47-move bound excludes the fifty-move draw
  from clock zero. All four 47-move JSON witnesses replay legally against
  the frozen selector, including every rule label and stored state.
- **A2 — Interpretation scope resolved by measurement.** The predicates do
  change choices and mean length. The current written capture-safety/free-
  axis reading is the matching headline result; default and global-minimum
  variants remain experiments. No instruction or production code changed.

Permanent findings, exact identities and reproduction commands are in
`decisions/instruction-litmus-gemini-agy-krk-half.md`, with the comparison in
`decisions/instruction-litmus-comparison.md`. The coordinator's supplemental
checks must not be attributed to the independent submitted harness. Full
second-stage access provenance and actual human practice remain unprovided.
