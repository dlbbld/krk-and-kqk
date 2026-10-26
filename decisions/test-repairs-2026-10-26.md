# Test repairs after the pre-release check, 2026-10-26

Requested by Daniel after the full pre-release check found formatting and
tooling failures; see also [Codex's verification record](pre-release-verification-2026-10-26.md).
No playing rule, method text or move changes.

## Repairs

- **Formatting.** `cargo fmt --all` reformatted `src/kqk/knight_approach.rs`,
  `src/krk/quarter.rs` and `tests/quarter_quick.rs`. The runtime source
  identity changes from `228c59ff10688b16` to `e4e7d81c5b593e36`. All five
  complete graphs exported before and after are byte-identical apart from
  the source line.
- **KRK half-board examples.** The cage naming change renamed three example
  headings to "half cage" (`b1-protected`, `fr1-equal`, `ff1-equal`), but the
  generator and the PGN titles still said "cage". Both now match the
  document; only the three PGN `Event` titles change. The published-file
  check now ignores the queen methods' `kqk-*.pgn` games, which it never
  generated, and a new test calls it, so the files, the headings and the
  generator cannot drift apart unnoticed again.
- **KQK quarter-board L1 checker.** Its repetition helper's continuation map
  knew only the historical startup labels (Z2–Z4). The current labels
  (ZA1, ZB1–ZB5, M1, B4) are added; the historical ones stay. The check
  passes: 144,508 mating starts, longest 37, no third occurrence among
  44,640 White-turn and 13,152 Black-turn candidate boards.
- **Knight approach.** The band-era `kqk_current_rule_check.py` and its
  `kqk_model.py` are reclassified as historical and left unchanged in
  logic. The new [`kqk_knight_document_model.py`](../tools/checks/kqk_knight_document_model.py)
  models the current method from its text alone and walks the complete graph
  with its own continuation memory. Over 288,176 paired states from all
  144,508 starts it finds the same rule and move set everywhere, with no
  gaps, and every rule is used. Negative controls detect three readings the
  round-two reviewers considered: a one-square F2 (6,696 mismatches), K1
  without the same corner (57,608) and C2 testing the cage after White's
  move (256).
- **Example games.** The new [`example_games_check.py`](../tools/checks/example_games_check.py)
  replays all 42 published PGNs through the current graphs, method memory
  included. Every White move is permitted, and every game ends in the
  method's own mate.
- **Release procedure.** The new [`tools/live_checks.py`](../tools/live_checks.py)
  runs every current checker on the six complete graphs and is listed with
  the README verification commands. Until now those checkers were run only
  by hand, which is how the stale ones went unnoticed.

## Verification after the repairs

Commit `ae29d4d`, runtime source identity `e4e7d81c5b593e36`, natively on
macOS (rustc 1.97.1, Python 3.12.8, python-chess 1.11.1):

- `cargo check`, release build, `cargo fmt --check`, strict Clippy and
  `cargo test --all-targets` (103 tests) pass;
- the full Python suite (72 tests) and the document gates pass;
- `tests/evidence_harness.py` passes: all six complete graphs and 400
  longest-line replays per variant (2,400 games);
- all six audits mate from every legal start, with the same figures as at
  release 0.4.0: longest lines 47, 31, 36, 33, 47 and 37 White moves;
- `tools/live_checks.py`: **27 of 27 checks pass**, including the three
  document models and pairings, continuations, one-move markers, finishing
  tables, terminal choices, the L1 replay, the corner alignment, the
  optional-optimization replay, all 42 example games, and exit states,
  skipped conditions and board history for every method.

This is implementation verification of a development branch, not a release
and not learner certification.
