# Changelog

## 0.2.0 — Three mating methods — 2026-10-06

Development release of three human-playable mating methods: KRK half-board,
KRK quarter-board and KQK cage. Further chess work and polishing will
continue.

- Separate instructions, practical explanations and examples for each method.
- Rust library implementations organised around the named instructions,
  with chess legality and measurement kept in supporting modules.
- Every permitted White move and every legal Black reply included in
  measurements; the longest continuation determines each starting position's
  length.
- Quarter-board phase progress, quick mating checks and the rook follow-up
  in the shrink manoeuvre represented explicitly in the implementation.
- Five KQK phases, an initial corner mate in one and a smallest-cage L2
  shrink retaining all tied moves. Phase two completes within two White moves.
- Independent graph verification, complete-game replay and tests of
  instructed move sets and remembered phase progress.

All three methods mate from every legal start under every permitted
continuation. The full harness passes 46 Rust tests and 11 Python tests,
independent complete-graph checks, and 1,200 complete game replays.

| Method | Mating / legal starts | Longest White moves |
| --- | --- | --- |
| KRK half-board | 175,168 / 175,168 | 47 |
| KRK quarter-board | 175,168 / 175,168 | 33 |
| KQK cage method | 144,508 / 144,508 | 32 |

Move-clock draw rules are excluded from theoretical method lengths.
Release verification is recorded in
[release-0.2.0-verification.md](decisions/release-0.2.0-verification.md).
