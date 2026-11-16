# Frozen KQK methods: completeness review, 2026-11-16

Reviewed candidate: `28e00fcfba14cf580e6362239dd49d784400f149`.
Runtime source identity: `37070183f472de43`.
Freeze candidate: `eeee78c38ffd8df542abe7d3ae5a4246b5c8e9fa`.
Verification-runner repair: `24ee772` (no runtime change).

Daniel requested a major-issues-only review of KQK half-board, KQK
quarter-board and Knight Push, including Claude Code's completion work and
the earlier review exchanges. He authorized clear repairs and restoration
of the frozen state. This is a code-aware development review, not an
isolated instruction-first review or publication clearance. The existing
article selection is unchanged.

## Finding FQ1: the normal verification command omitted current tests — fixed

`tests/evidence_harness.py` ran four explicitly named Python test files:
45 of the current 117 tests. Thirteen files containing 72 tests were omitted,
including all 11 newly added KQK half-board document-model tests. Other
omissions included continuation-condition, board-history, queen terminal,
quarter-board repetition and skipped-condition controls. Some omitted tests
concern retained experiments; they are not evidence for the adopted rules.

The live model comparison does not replace these tests. In particular,
the new half-board tests compare the model's chess mechanics with python-chess
and exercise the text's worked examples. Leaving them out of the documented
harness made a successful standard run weaker than the available suite.

The harness now discovers every `test_*.py` file. Its Rust checks, seven
independent full-graph replays and sample-game checks are unchanged. The
repair is committed at `24ee772`. The expanded Python command was run
successfully; the complete seven-method wrapper was not rerun in this
focused review.

## Scope checked

- Read the freeze change, the three instruction texts, the new half-board
  model and its tests, and the companion/replay additions. Checked the
  earlier stage-three/closure exchange and Knight Push follow-up against
  their permanent records.
- Compared the three frozen instruction files, their controllers and shared
  chess/geometry helpers with the retained freeze commit: identical.
  The global runtime identity differs because article-method code changed;
  it does not indicate a change to these three methods.
- Checked move-set and rule-priority models, held rank/file direction,
  mandatory queen restoration, phase transitions, boundary restrictions,
  mating permissions, and the companions' complete rule coverage.
- Kept the checks' responsibilities distinct: document models compare the
  written interpretation with the controller; independent graph replay
  validates legal moves, all replies, successor boards and all-successor
  mating lengths. A model comparison alone is not a substitute for replay.

## Verification

| Method | Legal starts, all mating | Maximum White moves | Document/controller comparison |
| --- | ---: | ---: | --- |
| KQK half-board | 144,508 / 144,508 | 26 | 202,508 controller states; 244,992 paired states; no gaps or differences |
| KQK quarter-board | 144,508 / 144,508 | 30 | 279,368 states; independently solved model and controller agree |
| KQK Knight Push | 144,508 / 144,508 | 30 | 302,248 paired states; no gaps or differences |

- All 117 Python tests pass, including the half-board model's 11 tests.
- All 65 focused Rust instruction tests pass (half-board, quarter-board
  phases/reduction, and Knight Push).
- The three independent complete-graph chess replays pass: all permitted
  White choices, all legal Black replies, successor boards, terminal mates
  and longest-line values are checked. One additional complete sample game
  per method was replayed; the exhaustive result does not depend on samples.
- All 15 selected live checks pass: the three document models, Knight Push
  finishing/symmetry, queen terminal permissions, quarter-board final-cage
  replay, and each method's phase exits, skipped conditions and both-turn
  board-history audit. No third board occurrence is possible on a permitted
  path. The queen-terminal check also exercises Knight Follow.
- All 41 illustrated games (286 White choices) pass independent legality,
  current-controller replay, rule labels, complete rule/step coverage and
  the false-label rejection control. 18 belong to these three
  frozen methods. The half-board companion covers all 20 rules; quarter-board
  all 16 rules plus 3.3(2); Knight Push all 20 rules.

No playing defect or further major gap was found within this scope. No
playing instruction, controller, example, companion or frozen-method PDF
was changed. The shared verification-runner omission is closed, and all
three methods remain frozen. Existing independent-review requirements and
practical-usability limitations remain unchanged.

Exact commands, file identities and receipts are retained in the
[evidence manifest](evidence/frozen-kqk-review-2026-11-16/manifest.json).
Runtime and checker sources are retained in real Git commits; no source history was rewritten. Rust execution used Ubuntu/WSL
with `target/wsl-tests`, not native Windows execution. Windows security
settings were preserved.
