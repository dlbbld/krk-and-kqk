# Frozen methods

On 2026-11-15 Daniel froze the three methods that are not part of the article:
**KQK half-board**, **KQK quarter-board** and **KQK Knight Push**. The article
covers KRK half-board, KRK quarter-board and KQK Knight Follow. Keeping three
further methods at the same level takes time away from it.

Before the freeze each method was brought to a complete state, so that none is
frozen half-finished. This file records that state and holds the tasks that
were set aside.

## What frozen means

- The method stays in the repository as it is: instructions, controller,
  tests, example games and illustrated companion.
- No publication claim is made for it. None of the three has the two
  qualifying independent reviews of its current text that the
  [publication gate](publication-readiness.md) requires, and none is planned.
  Practical usability has not been tested.
- Until the article is submitted, no new task, review or wording work is
  started for a frozen method. Daniel can lift this for a method by saying so.
- Its automated checks keep running while they pass without work. If a change
  made for an article method breaks a frozen method's check, that method is
  dropped from the check and the drop is recorded here; the frozen method is
  not repaired.
- To take a method up again, start from this record.

## State at the freeze

Runtime source identity `ec2f249b4d53e004`. Every figure is for White to
move from every legal start with a zero half-move clock, under every
permitted White choice and every legal Black reply.

| Method | Mating / legal starts | Maximum White moves | Mean | Method states |
| --- | --- | ---: | ---: | ---: |
| [KQK half-board](docs/methods/kqk-half-board-method.md) | 144,508 / 144,508 | 26 | 11.771 | 202,508 |
| [KQK quarter-board](docs/methods/kqk-quarter-board-method.md) | 144,508 / 144,508 | 30 | 13.695 | 279,368 |
| [KQK Knight Push](docs/methods/kqk-knight-push-method.md) | 144,508 / 144,508 | 30 | 13.022 | 293,968 |

Checked on 2026-11-15 at commit `eeee78c`, in a clean checkout: 34 of 34 live
checks over the seven complete graphs, 140 Rust tests and 100 Python tests
pass, and all 41 illustrated games replay through the controllers with
their rule labels.

What each method has:

| | KQK half-board | KQK quarter-board | KQK Knight Push |
| --- | --- | --- | --- |
| Written instructions | yes | yes | yes |
| Controller returning every permitted move | [half.rs](src/kqk/half.rs) | [quarter.rs](src/kqk/quarter.rs) | [knight_push.rs](src/kqk/knight_push.rs) |
| Rust instruction tests | [14](tests/kqk_half_instructions.rs) | [9](tests/kqk_quarter_phases.rs) and [14](tests/kqk_quarter_reduction.rs) | [28](tests/kqk_knight_push_instructions.rs) |
| Document model written from the text, agreeing with the controller in every state | [yes](tools/checks/kqk_half_document_model.py), added 2026-11-15 | [yes](tools/checks/kqk_quarter_document_model.py) | [yes](tools/checks/kqk_knight_push_document_model.py) |
| Complete-graph checks in `tools/live_checks.py` | yes | yes | yes |
| Illustrated companion showing every rule | [yes](docs/methods/illustrated/kqk-half-board.md), added 2026-11-15 | [yes](docs/methods/illustrated/kqk-quarter-board.md), added 2026-11-15 | [yes](docs/methods/illustrated/kqk-knight-push.md) |
| Two qualifying independent reviews of the current text | no | no | no |

Completed on 2026-11-15, before the freeze:

- **KQK half-board:** an illustrated companion with one rank-play game, one
  file-play game and five short entry cases, showing all twenty rules. A
  document model written from the instruction text alone: it agrees with the
  controller on the rule and the complete move set in all 202,508 states,
  with no gap in the text, and it reproduces every worked example the text
  gives. It runs as the live check `kqk-half-document-model`.
- **KQK quarter-board:** an illustrated companion with two main games and
  three short entry cases, showing all sixteen rules and the second step of
  rule 3.3.
- **KQK Knight Push:** the captions of the two main companion games now
  explain each position; before, they restated the rules. The moves and
  diagrams are unchanged.

The companions were worded by the assistant; Daniel left their wording to it
for these unpublished methods. They explain the written instructions and add
no rule. No playing instruction of any method was changed.

## Focused completeness review, 2026-11-16

Daniel explicitly authorized a major-issues-only review and clear repairs.
The review found that the shared evidence harness omitted 72 of the current
117 Python tests, including the new half-board model tests. It now discovers
the complete suite. All 117 Python tests, 65 focused Rust tests, the three
independent full-graph replays, 15 selected live checks and all 41 illustrated
games pass. The mating bounds remain 26, 30 and 30 White moves respectively.

No frozen method instruction, controller, example or companion changed.
The methods remain frozen. The global runtime identity is now
`37070183f472de43` because article-method code changed; the frozen controllers
and shared chess/geometry helpers match the original freeze. The
[review record](decisions/frozen-kqk-review-2026-11-16.md) retains the exact
scope, repaired harness and new verification. This does not reopen the
parked tasks or change the publication status.

## Mid-level verification review, 2026-11-16

Daniel explicitly authorized a deeper check, repairs and return to the frozen
state. Two checker weaknesses were closed: all three document models now reject
graphs for a stale runtime or the wrong method, and the half-board comparison
now checks successor boards and terminal-edge structure. The separate chess
replay already checked those edges; the previous complete-graph results remain
valid.

All 130 Python tests, 66 focused Rust tests and the three full document-model
comparisons pass. Five deliberately broken controller variants were each
detected by their focused tests. No playing instruction, runtime controller,
example, companion or PDF changed. All three methods remain frozen. The
[mid-level review record](decisions/frozen-kqk-midlevel-2026-11-16.md) retains
the findings, boundary controls, mutation experiments and evidence identities.
This does not reopen the parked tasks or change the publication status.

## Runtime identity after the article edits, 2026-11-16

The global runtime identity is `e5b9fdf83240b99e` since the
[article presentation edits](decisions/article-presentation-cage-lock-2026-11-16.md),
which changed rule labels of the article methods only. No frozen controller,
instruction, example or companion changed, and the exported graphs of the
three frozen methods are identical to those of `37070183f472de43`.

## Finishing-table check after the Knight Follow change, 2026-11-23

Daniel adopted one support mating square per corner for Knight Follow, an
article method. KQK quarter-board and Knight Push keep the earlier squares,
so the queen finishing tables are no longer identical. The live check
`finishing-tables` now compares Knight Follow's table with Knight Follow's
finish detector and requires the quarter-board table to share only the lock
squares and mating squares. The quarter-board support mating squares are
dropped from that check. The quarter-board document model still compares
them with the quarter-board controller, and the glossary gate still requires
the quarter-board and Knight Push tables to equal the shared glossary table.
No frozen method's instructions, controller or games changed.

## Parked tasks

These were open in [TASKS.md](TASKS.md) at the freeze. They are parked, not
open: nobody is expected to work on them.

- **KQK Knight Push:** obtain a fresh instruction-only review of the
  five-phase text. Its five phases are written and implemented with
  instruction tests; the complete check mates from all 144,508 legal starts
  within 30 White moves, the one-move markers match, and the document model
  agrees with the controller in every reached state. The inclusive
  rank/file-count definitions were approved and added on 2026-10-30. Do not
  invent additional playing conditions or fallbacks.
- **KQK half-board:** optional wording. 2.R1/2.F1 could say "a knight's move
  from Black's corner" instead of "knight distance from Black".
