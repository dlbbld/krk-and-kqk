# Changelog

## 0.3.0 — Method refinements — 2026-10-14

Development release, not yet certified for learners. The three methods are
refined and simplified, and their verification is reorganised. The
[publication-readiness gate](publication-readiness.md) — independent AI reviews
and recorded human practice — remains pending.

### KQK cage method

- A valid cage has a cage size greater than two: the squares inside the queen's
  walls, including Black's square, are counted. This replaces the earlier
  exception pictures.
- Explicit move order. We play White's king and queen, White to move. Phase zero
  Z1 plays the corner-opposition mate in one at the start; phases one to five
  each have an entry condition and a Result, and every rule states its
  continuation after Black's reply.
- Phase two uses queen moves only: K1 reaches knight distance, K2 moves a queen
  wall next to Black, K3 creates the final cage. No cage-area comparison is
  needed, and phase two takes at most three White moves.
- Phase three: F1 Corner finish, F2 Invert, F3 Follow and F4 King march, which
  allows any king step outside the cage without comparing distances.
- Phase four uses target band distance (T1–T3); phase five M1 needs only a mate
  in one.

### KRK quarter-board method

- Phase zero Q1–Q3 call one complete mating task of at most three White moves,
  whose allowance decreases until mate; C1 and B1 follow Q1.
- A cage requires the rook to be guarded by our king. C2 accepts any guarded
  cage without comparing areas, and connection is split into C2–C4.
- Phase three: R1 shrinks to the smallest cage obtainable without crossing
  Black's rank or file; then R2 Restore the cage, R3 Reach a shrink target,
  R4 Move aside and R5 Approach, a guarded orthogonal king step.
- Short "Enter if" phase entries. The non-crossing R1 raises the longest line
  from 33 to 36 White moves in exchange for a simpler shrink.

### KRK half-board method

- Phase zero Q1/Q2 corner mates; phase one "build a cage" (B1–B3); phase two
  "select rank or file" (S1–S3); phase three "build the final cage and mate"
  (FR1–FR6 for rank play, FF1–FF6 for file play).
- Rank/file switches are a separate Optional Optimization (FR0/FF0) that keeps
  the rook safe from capture. With it the longest line is 31 White moves;
  without it, 47 as before.
- Waiting is one rule per direction: move the rook to the edge furthest from
  Black, or one square inward when already there. Opposition is defined once.

### Repository and tooling

- **Breaking Rust API change:** group playing methods by piece set. Replace
  `krk_and_kqk::half`, `::quarter` and `::half_one_strip` imports with
  `krk_and_kqk::krk::{half, quarter, half_one_strip}`. The KQK playing API moves
  from `krk_and_kqk::kqk` to `krk_and_kqk::kqk::cage_knight`; KQK legality
  remains in `kqk::position`. Playing rules and mating bounds are unchanged.
- Extract reusable Python checking utilities into `kqk_model`, `graph_tools`
  and `runtime_tools`; name the current KQK alignment checker
  `tools/checks/kqk_current_rule_check.py`.
- Label and pin the open-cage and five-reduction-rule quarter-board checkers
  to their historical runtime sources instead of applying them to today's rules.
- Method documents live in `docs/methods/`; adoption and research records in
  `decisions/`, with evidence in `decisions/evidence/` and checkers in
  `tools/checks/`. Reviews are exchanged in the throwaway `review-process/`.
- Historical checkers refuse builds they do not model, naming the commit to use
  or stating that the measured snapshot was never committed.
- Measurements now require a recoverable source: a commit for adopted builds, a
  base commit with a permanent patch for experiments, an identity check at
  recording time, and no rewriting of cited commits.
- Labelled development releases are permitted without the readiness evidence;
  the gate still governs papers, archives and readiness announcements.

### Verification

All three methods mate from every legal start under every permitted White
choice and Black reply. The full harness passes 61 Rust tests and 32 Python
tests, independent complete-graph checks of all four variants, and 1,600
complete game replays.

| Method | Mating / legal starts | Longest White moves | Mean longest line |
| --- | --- | --- | --- |
| KRK half-board | 175,168 / 175,168 | 47 | 21.982188528 |
| Half-board with optional optimization | 175,168 / 175,168 | 31 | 16.770574534 |
| KRK quarter-board | 175,168 / 175,168 | 36 | 24.956658750 |
| KQK cage method | 144,508 / 144,508 | 32 | 14.722672793 |

Move-clock draw rules are excluded from theoretical method lengths.
Release verification is recorded in
[release-0.3.0-verification.md](decisions/release-0.3.0-verification.md).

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
