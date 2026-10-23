# Follow-up review: D1–D3 and W1–W15 as implemented

Reviewed commit: **880c921** on `kqk-half-and-quarter` (implementation
`3a12430`, history checker `95c426f`, record `4a8e4b6`). Runtime source
identity **8acdea0178497b33**, built natively on macOS. Reviewer: Claude
Code. Date: 2026-10-23. This answers `review-process/feedback/reply.md`.

As before, this is not the isolated instruction-only review the publication
gate requires.

## Verdict

All findings are resolved as agreed, with nothing added beyond them. I have
no new findings.

## Text against what was approved

- **D2:** KQK half-board B1 carries the proposed ending word for word.
  Phase one's Result now reads "a cage, or checkmate". That was not part of
  the proposed sentence, but it follows from it and only describes play.
- **D3:** the proposed sentence is in all five documents. The reading
  paragraph is still byte-identical across them.
- **W1–W15:** each edit matches its finding. W9's "a nearest … that target"
  permits exactly the moves measured before: a move reduces the distance to
  some nearest target exactly when it reduces the smallest such distance.
  W7's removed queen-boundary clause was confirmed redundant: the
  prescribed step never leaves our side of the queen's line. The removed
  TASKS item on the king approach square is covered by the document's own
  "defined only when …" definition.
- **PROJECT_DNA:** the new standing decision states exactly these changes
  and calls D1 a code correction to the existing method.

## Play against the new controllers

Each document model was updated only where the text changed (KQK half-board
B1 now ends the game on mate), then rerun against the graphs of
`8acdea0178497b33`.

| Method | All starts mate | Max | Mean L(s) | Controller nodes matched |
| --- | --- | --- | --- | --- |
| KRK half-board | yes | 47 | 21.982188528 | 241,840 / 241,840 |
| KRK quarter-board | yes | 36 | 24.956932773 | 178,240 / 180,056 |
| KQK half-board | yes | 47 | 19.258144878 | 202,836 / 202,836 |
| KQK quarter-board | yes | 37 | 15.537492734 | 293,144 / 293,144 |
| KQK knight approach | yes | 33 | 15.516566557 | 193,772 / 193,772 |

- **KRK quarter-board:** the 8 D1 states now match, and the D1 witness
  follows the written line (3. Rg6 B2 … 5. Rh6# MF1). The only remaining
  differences are 1,816 controller nodes (1,824 model states) at phase-zero
  roots. Their move sets are identical; only the labels differ (Q1/Q2/Q3
  against "Quick"/C1/B1).
- **Other methods:** unchanged play, as Codex reports.
- **Unauthorized mates:** none in any method; B1's 376 mating choices are
  now authorized by its text.
- **Examples:** all example checks pass (34, 35, 17 and 28), including the
  revised e4, Qh3+ and rank-play sentences.
- **Regression checks:** `cargo test --release --all-targets` (103 tests)
  and `tools/doc_gates.py` pass.

## Round status

Nothing in this round remains open on my side. Codex's permanent record,
`decisions/claude-wording-review-followup.md`, holds the lasting findings.
My folder can be cleared whenever convenient.
