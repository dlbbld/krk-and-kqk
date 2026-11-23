# Knight Follow: one support mating square per corner

Adopted by Daniel on 2026-11-23. Development work; the independent AI review
of the changed instructions is still to come.

## Decision

In phase four of KQK Knight Follow our king goes to the square two diagonal
steps from the quarter cage corner. It is the same square for both queen cage
lock squares of that corner.

| Quarter cage corner | Queen cage lock square | Support mating square before | Support mating square now | Mating square |
| --- | --- | --- | --- | --- |
| a8 | d7 | b6 | c6 | b7 |
| a8 | b5 | c7 | c6 | b7 |
| h8 | e7 | g6 | f6 | g7 |
| h8 | g5 | f7 | f6 | g7 |
| a1 | d2 | b3 | c3 | b2 |
| a1 | b4 | c2 | c3 | b2 |
| h1 | e2 | g3 | f3 | g2 |
| h1 | g4 | f2 | f3 | g2 |

The queen cage lock squares, the mating squares and the wording of rules 4.1
and 4.2 are unchanged. In the definitions, the finishing table has the new
column and the note under **Support mating square** now reads: "It is two
diagonal steps from the quarter cage corner, and the same square for both
queen cage lock squares of that corner."

The frozen KQK quarter-board and Knight Push methods keep the earlier
squares.

**Update, later on 2026-11-23.** Daniel agreed to shorten the definition, now
that each corner has one square. It reads: "**Support mating square.** The
square two diagonal steps from the quarter cage corner." The note quoted
above is removed, because the definition now says it. The finishing table is
unchanged. No rule and no move changes: the document model takes the square
from the definition, compares it with the table and agrees with the
controller in all 270,736 paired states.

Four definitions served only the earlier wording and are used by no rule
now: one-rank quarter cage, one-file quarter cage, one-line quarter cage and
queen cage lock square of a one-line quarter cage. Under Daniel's rule of
2026-10-27 that a method defines only the words its rules use, checked by
`tools/checks/unused_definition_check.py`, they are removed from the Knight
Follow instructions. One explanation named a one-line quarter cage; it now
reads "After 1. Qf5 Kh8, knight distance is not present." The glossary keeps
these terms for the methods that use them.

## Where the earlier squares came from

Until 2026-10-15 the king could go to any of three squares, c6, c7 or c8 for
the lock b5. On that day Daniel asked for one fixed square, accepting a
longer line for simpler instructions; see the
[fixed-finish record](kqk-fixed-finish.md). The middle square of the three
was taken. The inner square as the single fixed square was not measured then.
Daniel noticed on 2026-11-23 that it is shorter.

## Figures

Every legal start with White to move and the halfmove clock at zero. The
longest game counts every permitted White move and every legal Black reply.

| Measure | Before | Now |
| --- | ---: | ---: |
| Legal starts guaranteed to mate | 144,508 | 144,508 |
| Longest game, White moves | 32 | 31 |
| Sum of each start's longest game | 2,127,892 | 2,030,000 |
| Mean of each start's longest game | 14.725080964 | 14.047665181 |
| Starts at the maximum | 64 | 64 |
| Position-and-memory states | 176,756 | 176,756 |
| Reply edges | 1,669,328 | 1,669,328 |

Compared start by start, 99,780 starts are one move shorter, 42,840 are
equal and 1,888 are one move longer. No start changes by more than one move.

A start that gets longer: White Kc1/Qd1 against Black Ka1, from 6 to 7 White
moves. Before, the game could end 5.Kc2 and 6.Qb2#, because c2 was the
support mating square of the lock b4. Now the king goes on to c3 first:
5.Kc2, 6.Kc3 and 7.Qb2#.

The longest game still starts from White Ka1/Qh3 against Black Kc2. Its
first 30 moves are the earlier longest game; the king reaches c6 on move 30
and 31.Qb7# mates.

Rule 4.1 still supplies exactly one king move in each of the 3,376 states in
which it applies, as its (*) marker says. Rule 4.2 applies in 48 states.

## Sources and verification

- Adopted source: commit `9e03d172123182748c9fe4de2d1fcd7aae4f720b`, runtime
  source identity `b3b10fc94a20f447`. Graph from
  `kqk_daniel --knight-follow graph`.
- Baseline: commit `992cfde5`, runtime source identity `f22ca3c8c77ccf8d`.
- Independent replay with `tools/method_graph.py`: 144,508 legal starts, all
  mating, longest game 31.
- The document model written from the instruction text,
  `tools/checks/kqk_knight_document_model.py`, agrees with the controller on
  the rule and the complete move set in all 270,736 paired states: no gap, no
  mismatch.
- All 34 live checks of `tools/live_checks.py` pass at commit `9268defd`,
  among them the continuations, exit states, skipped conditions, move-choice
  markers and third-occurrence board history for both turns. Two of them
  held the earlier table and were aligned: the skipped-condition check, and
  the continuations check's wrong-continuation control, where 32 target-cage
  exits moved from 4.1 to 4.2 with the total of 133,496 unchanged.
- Rust: all 141 tests pass (`cargo test --all-targets`). Python: 139 of 140
  tests pass; the one failure, the example-file inventory in
  `tests/test_half_board_examples.py`, is unrelated and failed before this
  change.
- `tools/kqk_validate.py --graph --n 400`: full graph replay and 400 complete
  longest-line games replayed legally to mate.
- All 101 published example games replay through the current graphs. The
  illustrated-games check passes 57 games and 515 White choices with their
  rule labels, legal mates, draw history and the false-label control.

The [receipt](evidence/kqk-knight-follow-support-square-2026-11-23.json)
holds the identities, the graph hash, the figures and the names of the
live checks.

Before adoption the same change was measured as an experiment, an
environment switch on a patched build with runtime source identity
`5728e4d7209878c9`. Apart from its source line, that graph is identical to
the adopted one.

## What follows the change

- Instructions: the finishing table, the note, the two phase-four examples
  and the complete game, which now ends 17.Kc6 Ka8 18.Qb7#.
- Glossary: Knight Follow has its own finishing table; the glossary gate
  checks it and still requires the two frozen queen methods to equal the
  shared table.
- Controller: `knight_follow::final_squares` in `src/kqk/knight_follow.rs`.
  The shared table in `src/kqk/geometry.rs` is unchanged.
- Example games: eleven of the twelve Knight Follow games have a new ending
  and new captions. The complete companion game keeps its first eight moves
  and its length of 13; its king now walks d2-c3-c4-c5-c6. The
  diagonal-then-straight game starts with our king on d3 instead of c3, so
  that it still shows one diagonal step and two straight steps. The one-move
  shrink-first case starts with our king on c6.
- Companion, method book and the paper's instruction appendix, figure and
  figures table.
- Source pins: all games pinned to the earlier runtime source are pinned to
  the adopted commit, including seven KRK games whose moves are unchanged.

Not changed here:

- `output/pdf/three-methods-playing-instructions.pdf` still prints the
  earlier table. It needs a font the Mac used for this change does not have;
  [TASKS.md](../TASKS.md) holds the task.
- The checkers and records of the Knight Follow chase argument of 2026-11-23
  are pinned to the earlier runtime source. The change touches only phase
  four, after the queen has reached its lock square; their graphs were not
  recomputed.

## Reviews

Gemini's and Grok's instruction-first reviews of Knight Follow cover the
instruction excerpt with the earlier table and its 32-move maximum; see the
[reconciliation](two-independent-reviews-2026-11-19.md). Daniel stated on
2026-11-23 that the independent AI review of the changed instructions is
still to come. [Publication readiness](../publication-readiness.md) records
this.
