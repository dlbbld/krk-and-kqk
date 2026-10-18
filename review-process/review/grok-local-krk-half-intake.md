# Local Grok KRK half-board intake

Reviewed commit: `5d966404f62d59c011c8a98dfc83821b24d8c27e`.
Repository runtime source identity: `85c2b8f9c8206ca2`, derived from committed
source; no new production build. Submitted Python raw SHA-256:
`0f22265a231f98a4bf81bfa320d15e921f8d97ff9014bf7e98de66c31874f0a7`.
Reviewer: Codex coordinator. Date: 2026-10-18.

This is a bounded intake of Grok's independent first-stage submission, not an
independent derivation by Codex or a complete defence-graph measurement.

- **G1 — Reported bounded checks reproduced.** The unchanged selector supplies
  an initial move for all 175,168 legal starts. Every branch from its 28 Q1 and
  28 Q2 roots mates on the prescribed third White move. The supplied example
  legally replays as Ra6 Kh7 Rb6 Kh8 Rh6#. Selected probes retain unequal-depth
  B1 and S3 choices and FR4's FR3 continuation.
- **G2 — Continuation interpretation recorded.** Grok rechecks phase one's
  entry condition when resuming at B1 and skips to phase two if a cage exists.
  The written B2–B4 continuations instead name B1. The bounded probe is a
  manually supplied state, not evidence of a reachable failure. Preserve the
  distinction for later assessment; do not adopt an added player check.
- **G3 — Full measurement pending.** No full multi-turn all-choice search or
  draw-history check is supplied. All-start maximum and mean are undefined.
  Access scope and model identity remain self-reported. Give Grok the existing
  measurement request, with its selector frozen, before revealing coordinator
  findings or author code.

The permanent record is `decisions/instruction-litmus-grok-local-krk-half.md`.
Exact artifacts and inputs were frozen in `1dfed8a`; the bounded checker and
its raw results are retained. No adopted instructions or production source
were changed.
