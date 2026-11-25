# Knight Follow: a corner mate first, and knight distance instead of the shrink

Adopted by Daniel on 2026-11-25. Development work; the independent AI review
of the changed instructions is still to come.

## Decision

KQK Knight Follow changes in its phases before phase three.

**Phase zero: corner mate** is new.

- Enter if: Black's king is in a corner, our king guards the square
  diagonally next to that corner, and the queen can move to that square.
- **0.1 Corner mate.** Move the queen to the square diagonally next to the
  corner of Black's king. This is mate.

**Valid quarter cage.** A quarter cage in which the queen is neither
diagonally next to its corner nor a knight's move from its corner. Before,
only the knight's move was excluded. The definitions of the invalid quarter
cage and of the quarter cage size are dropped; no rule uses them.

**Phase one: build a valid quarter cage.** It is entered if there is no valid
quarter cage, and its exit state is a valid quarter cage. Rule 1.1 is named
"Build a valid quarter cage" and no longer mentions mate. Rules 1.2 and 1.3
are unchanged.

**Phase two: establish knight distance** replaces "shrink the quarter cage as
much as possible".

- Enter if: there is a valid quarter cage, there is no target cage, and the
  queen is not at knight distance.
- **2.1 Move to knight distance.** If you can move the queen to a square at
  knight distance, keeping a valid quarter cage with the same quarter cage
  corner, play it - Then after any Black move, proceed to phase three.
- **2.2 Move to an adjacent rank or file.** Move the queen to a rank or file
  next to that of Black's king, to a square guarded by our king or a square
  not attacked by Black's king, keeping a valid quarter cage with the same
  quarter cage corner - Then after any Black move, if the queen is at knight
  distance, proceed to phase three. Otherwise, continue with 2.1.

**Phase three** is named "follow at knight distance until the target cage is
reached". Its rules and phase four are unchanged.

The frozen KQK quarter-board and Knight Push methods keep their one shrink
and their definitions.

## Why

Daniel's reasons, given in the discussion of 2026-11-24 and 2026-11-25:

- The largest shrink asked the player to compare the sizes of cages. In fast
  play that is an estimate, and an estimate can be wrong.
- The purpose of phase two was to let the queen reach knight distance. A move
  to knight distance should therefore be played when there is one.
- A mate should not appear as an accident inside a building rule, and the
  player should have to look for it at most once.
- Playing instructions carry no playing tips, such as a remark that a case is
  rare.

Phase zero as a phase of its own, checked once before phase selection, was
proposed by Codex. The rule names 0.1 Corner mate, 2.1 Move to knight distance
and 2.2 Move to an adjacent rank or file were proposed by Claude. Daniel
approved the wording on 2026-11-25.

## Figures

Every legal start with White to move and the halfmove clock at zero. The
longest game counts every permitted White move and every legal Black reply.

| | Before | Now |
| --- | ---: | ---: |
| Legal starts | 144,508 | 144,508 |
| Starts that mate under every permitted choice and reply | 144,508 | 144,508 |
| Longest game, White moves | 31 | 31 |
| Starts with a longest game of 31 | 64 | 64 |
| Sum of each start's longest game | 2,030,000 | 2,078,428 |
| Mean of each start's longest game | 14.047665181 | 14.382788496 |
| Position-and-memory states | 176,756 | 195,172 |

The longest game is shorter for 10,152 starts, longer for 32,464 and the
same for 101,892. The largest changes are ten moves shorter and twelve moves
longer.

| Start | Longest game before | Now |
| --- | ---: | ---: |
| White Kc1, Qb1, Black Ka3 | 15 | 5 |
| White Kh8, Qa6, Black Kd1 | 10 | 22 |

Starts by the rule of their first move:

| First rule | Starts |
| --- | ---: |
| 0.1 Corner mate | 192 |
| 1.1 Build a valid quarter cage | 73,940 |
| 1.2 Reach a king-free edge line | 176 |
| 1.3 Reach a corner | 336 |
| 2.1 Move to knight distance | 47,048 |
| 2.2 Move to an adjacent rank or file | 10,592 |
| 3.2 or 3.3, an inversion | 2,304 |
| 3.4 Follow | 8,128 |
| 3.5 King waiting move | 920 |
| 4.1 or 4.2 | 872 |

Phase two takes at most three White moves in a game: 2.2 at most twice, then
2.1. Rule 2.2 offers between two and five moves. Rules 0.1, 3.1, 3.2, 3.3,
4.1 and 4.2 supply exactly one move wherever they apply.

## What was tried and not adopted

The measurements were made on a patched build before the adoption. Their
results in short:

- **No phase two.** 39,476 starts are not guaranteed to mate: phase three
  has no move that brings a distant queen closer.
- **One move to an adjacent rank or file, not repeated.** 17,156 starts are
  not guaranteed. White Ka1, Qb1 against Black Kg8: after 1. Qf1 Kh8 the
  queen reaches neither lock square of h8.
- **A diagonal move first.** A diagonal queen move does not always give the
  smaller cage, and 11,160 starts are still not guaranteed.
- **Repeating without a condition on knight distance.** The phase can repeat
  for ever. White Ka1, Qc1 against Black Ke4: 1. Qa3 Kd5 2. Qc1 Ke4.
- **Excluding the two-by-two block without a corner mate.** Eight starts
  lose the guarantee. White Kc1, Qc2 against Black Ka1: rule 1.2 then
  permits 1. Qh2, stalemate. Phase zero mates there.
- **The largest shrink inside phase three** gave the shortest games (longest
  29, mean 13.573) but keeps the comparison of cage sizes.

## Sources and verification

- Source commit `b18c7811f4d8f3c564d2a4cfbb12312d43bf2717`, runtime source
  identity `c2ae5cb5aed561e8`.
- `kqk_daniel --knight-follow audit`: 144,508 of 144,508 legal starts mate
  under every allowed choice and reply; 195,172 reachable states; longest
  line 31 White moves; mean 14.382788496.
- The document model `tools/checks/kqk_knight_document_model.py`, written
  from the instruction text, agrees with the controller in all 288,744
  paired states, with no gap. It reads 2.2's continuation literally: after
  2.2 the entry condition of phase two is not checked again.
- The continuations check finds no gap. Its negative control, 2.2 without
  its condition, flags the 13,280 exits where Black's reply leaves the queen
  at knight distance: 6,808 to 3.4 Follow, 256 to an inversion and 6,216 to
  phase four.
- `tools/live_checks.py`: all 34 checks pass at commit `94e6def`, which has
  the same runtime source.
- `tools/kqk_validate.py --graph`, an independent replay of the exported
  graph: 144,508 of 144,508 roots mate, longest 31; 400 complete
  longest-line games replay legally to mate.
- `cargo test --release`: all tests pass, among them the exhaustive test of
  phase zero over all legal starts (192 starts, each a mate).
- The guides check replays 58 illustrated games with 525 White choices
  against the current controllers; the thirteen Knight Follow games cover
  all thirteen rules.
- The Python suite has one failure that predates this change and concerns
  the KRK half-board example inventory
  (`tests/test_half_board_examples.py`).

The [receipt](evidence/kqk-knight-follow-establish-knight-distance-2026-11-25.json)
holds the hashes.

The [maximum-shrink adoption](kqk-knight-max-shrink-adopted-2026-10-27.md)
and its checkers describe the controller of their own revision; the rule
they verify is replaced by this decision.

## What follows the change

- Instructions, glossary, rule numbering table and implementation notes.
- Controller `src/kqk/knight_follow.rs` with rules Z1 (0.1) and A2 (2.2).
- Rust tests, the document model, the continuations, exit-state and
  skipped-condition checks, and the guides check.
- Example games: the complete teaching game is new (White Kf1, Qg1 against
  Black Kd2, 15 White moves), a short game shows 2.2, the former shrink
  games show the corner mate and two moves to knight distance, and two games
  take another reply at the old shrink move. All games that shared the old
  source pin are re-pinned.
- The illustrated companion with its PDF, the method book (HTML) and the
  paper with its Knight Follow figures.

Not rebuilt: `output/pdf/three-methods-playing-instructions.pdf`, which needs
a font the iMac lacks.

## Book follow-up on the edge inversions

The book's count for play without edge inversions was measured again after
the change to phases zero through two. In this experiment, omitting 3.2 and
3.3 lets an edge position fall through to ordinary following and the king
wait. Of 144,508 starts, 91,256 still guarantee mate and 53,252 lose the
guarantee. The four-move repetition in the book illustrates one such start.

To reproduce the measurement, apply the [experiment patch](evidence/kqk-knight-follow-no-inversions-2026-11-25.patch)
to a separate checkout of `9b0217ba33f1cbfe8b2bb5bb10fc8edce4e8b0b3`.
Build with `cargo build --release --bin kqk_daniel`. The reconstructed
binary's `build-id` was `5f492582106dee6b`, matching the experimental
source. Its `--knight-follow audit` produced the counts above. The adopted
controller at the same commit has runtime identity `c2ae5cb5aed561e8`.

## Reviews

Gemini's and Grok's independent reviews of Knight Follow cover the text
before 2026-11-23. They do not cover phase zero, the changed valid quarter
cage or phase two. The independent AI review of the changed instructions is
still to come. Codex gave design feedback on the discussion before the
adoption; that is not an instruction-first review.
