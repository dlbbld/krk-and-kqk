# KQK half-board wording follow-up

Instruction/checker commit: `41273b05d81e290e938f3ed27c1377ff7ed1075f`.
Author runtime source identity: `cb118d80c3a47924`, unchanged.
The independent review remains pinned to its original source commit
`0e95267ccd2de8123fa6f9c0e6c6be798216103b` and retained input bytes.
Codex, 2026-10-21. Editorial follow-up; no new exhaustive measurement.

## WH1 — Requested B2 timing alignment implemented

B2 now says: "Then after Black's move, if there is a cage, proceed to phase
two. Otherwise, continue with B1." The condition and both continuations
already applied after Black's reply. No controller change is required.
The continuation checker expects this approved sentence.

All KQK half-board continuation sentences match the checker. Scoped checks
exercise Qh3 Kb4 from Kb1/Qd7 against Kc3 (cage, phase two, S1->FR6) and
Qh4 Ka3 from Kc4/Qg4 against Ka4 (no cage, resume B1, then B3).
The frozen independent inputs remain untouched. The document/dependency
gate passes.

## WH2 — Two editorial recommendations, not adopted amendments

1. State the king approach square's domain explicitly: Black is on the
   rank next to the queen in rank play, or the file next to it in file play.
   This mirrors KRK half-board and explains why the knight-distance
   construction can otherwise name no square. The full review already
   shows that earlier rules prevent a reached king-approach discrepancy.
2. Say explicitly in FR1/FF1 that the queen may tighten diagonally.
   Grok considered an orthogonal-only interpretation, whereas the current
   explanatory section and both implementations permit diagonals. A
   tightening-means-reducing-depth definition would reinforce the same
   meaning. Preserve existing safety, minimization, ties and exclusions.

B1's separate rank/file minima are already stated clearly. Z6's unused scan
alternatives do not justify adding a new playing condition. Only WH1 is
implemented; recommendations remain for Daniel's decision. Permanent scope,
source identity and the wording delta are recorded in
`decisions/kqk-half-independent-2026-10-20.md`.
