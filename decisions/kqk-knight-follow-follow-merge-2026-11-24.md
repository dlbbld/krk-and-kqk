# Knight Follow: one rule for following

Decided by Daniel on 2026-11-24. Development work; the independent AI review
of the changed instructions is still to come.

## Decision

Phase three of KQK Knight Follow had two rules that move the queen to a
square at knight distance. They are merged into one.

Before:

- **3.4 Restore knight distance.** If the queen is not at knight distance and
  you can move it to a square at knight distance, keeping a valid quarter cage
  with the same quarter cage corner, play it.
- **3.5 Follow.** * If the queen is at knight distance and you can move it to
  another square at knight distance, keeping a valid quarter cage with the
  same quarter cage corner, play it.
- **3.6 King waiting move.**

Now:

- **3.4 Follow.** If you can move the queen to a square at knight distance,
  keeping a valid quarter cage with the same quarter cage corner, play it
  (also if the queen is already at knight distance).
- **3.5 King waiting move.**

The continuation of 3.4 is the one both earlier rules had: if after White's
move there is a target cage, continue with 4.1 after any Black move;
otherwise continue with 3.1. Rules 3.1 to 3.3 and the wording of the king
waiting move are unchanged.

The merged rule carries no (*) marker. From knight distance it supplies
exactly one move; otherwise it supplies one or two.

## Where the split came from

Until 2026-11-01 there was one rule, "3.4 Follow": "If you can move the queen
to another square at knight distance, keeping a valid quarter cage with the
same corner, play it." Grok's independent review read it widely and noted
that a narrow reading, only for a queen already at knight distance, was
possible. The same day a clarification was added and Daniel then replaced it
with the split (commits `767978b4` and `fe49cb3e`). On 2026-11-24 Daniel
asked why two rules are needed, and decided to merge them with the wording
above; the parenthesis answers the narrow reading.

The controller computed both rules as one step before the merge: every queen
move to a square at knight distance that keeps a valid quarter cage with the
same corner, without crossing Black's rank or file. Only the label depended
on whether the queen already stood at knight distance.

## Figures

Every legal start with White to move and the halfmove clock at zero. The
longest game counts every permitted White move and every legal Black reply.

| Measure | Before | Now |
| --- | ---: | ---: |
| Legal starts guaranteed to mate | 144,508 | 144,508 |
| Longest game, White moves | 31 | 31 |
| Sum of each start's longest game | 2,030,000 | 2,030,000 |
| Mean of each start's longest game | 14.047665181 | 14.047665181 |
| Starts at the maximum | 64 | 64 |
| Position-and-memory states | 176,756 | 176,756 |
| Reply edges | 1,669,328 | 1,669,328 |

With the earlier rule names replaced by the new ones, the graph before the
merge is identical to the graph after it, line by line, apart from its source
line.

Positions in which the rules apply, and how many moves they supply:

| Rule | Positions | One move | Two moves |
| --- | ---: | ---: | ---: |
| 3.4 Restore knight distance, before | 17,840 | 11,624 | 6,216 |
| 3.5 Follow, before | 11,816 | 11,816 | 0 |
| 3.4 Follow, now | 29,656 | 23,440 | 6,216 |

Two examples, White to move in phase three:

- White Ka1, Qc4 against Black Ka7. The queen is not at knight distance.
  3.4 permits Qb5 and Qc6.
- White Kd2, Qb3 against Black Kc5. The queen is at knight distance. 3.4
  permits only Qa4.

## Sources and verification

- Adopted source: commit `1f9a719e8fa046c9a7e07aa16f2c42f645d16a9d`, runtime
  source identity `fc46cb6b5a29dbd7`. Graph from
  `kqk_daniel --knight-follow graph`.
- Baseline: commit `9e03d172123182748c9fe4de2d1fcd7aae4f720b`, runtime source
  identity `b3b10fc94a20f447`.
- The document model written from the instruction text,
  `tools/checks/kqk_knight_document_model.py`, agrees with the controller on
  the rule and the complete move set in all 270,736 paired states: no gap, no
  mismatch. 3.4 Follow decides 52,264 of them, the 30,248 and 22,016 of the
  two earlier rules.
- All 34 live checks of `tools/live_checks.py` pass at commit `add78ba6`,
  among them the continuations, exit states, skipped conditions, move-choice
  markers and third-occurrence board history for both turns. The
  method-surface check passes for all methods.
- Rust: all 141 tests pass (`cargo test --all-targets`). Python: 139 of 140 tests
  pass; the one failure, the example-file inventory in
  `tests/test_half_board_examples.py`, is unrelated and failed before this
  change.
- `tools/kqk_validate.py --graph --n 400`: full graph replay and 400 complete
  longest-line games replayed legally to mate, longest 31.
  `tools/krk_validate.py` with `--half` and `--quarter` at the same source:
  175,168 of 175,168 starts mate, longest 37 and 36.
- All 101 published example games replay through the current graphs. The
  illustrated-games check passes 57 games and 515 White choices with
  their rule labels, legal mates, draw history and the false-label control.

The [receipt](evidence/kqk-knight-follow-follow-merge-2026-11-24.json) holds
the identities, the graph hash, the figures and the names of the live checks.

## What follows the change

- Instructions: rules 3.4 and 3.5, and the explanations and examples that
  named 3.5 and 3.6.
- Controller: the rule labels in `src/kqk/knight_follow.rs`. The internal
  names are F4 for 3.4 Follow and F5 for 3.5 King waiting move; F6 no longer
  exists.
- Checks: the label map, the document model, the continuation check with its
  wrong-continuation control (68,736 + 43,808 = 112,544 exits to F4), the
  complete-game check and the games check.
- Example games: the rule tags of the twelve Knight Follow games. No move
  and no caption changes, except one caption that named 3.5. The complete
  companion game still shows two moves from knight distance to knight
  distance and one move that restores knight distance.
- Companion: the heading "3.4: Restore knight distance" is now "3.4: Follow".
- Paper: the description of phase three, the review section, the source of
  the results table and the instruction appendix.
- Method book: its links to the instructions and to this record. The book
  names no rule numbers. Its text and move comments keep "restore" and
  "follow" as ordinary words for the two situations of the one rule.
- Source pins: all games pinned to the earlier runtime source are pinned to
  the adopted commit, including seven KRK games whose moves are unchanged.

Not changed here:

- `output/pdf/three-methods-playing-instructions.pdf` and the method book
  PDFs. They need fonts the Mac used for this change does not have;
  [TASKS.md](../TASKS.md) holds the task for the printing PDF.
- Dated records and reviews that name 3.4 Restore knight distance, 3.5
  Follow or 3.6 King waiting move describe the instructions of their date.

## Reviews

Gemini's and Grok's instruction-first reviews of Knight Follow cover the
instruction excerpt with the two rules 3.4 and 3.5, and with the earlier
finishing table; see the
[reconciliation](two-independent-reviews-2026-11-19.md) and the
[support mating square record](kqk-knight-follow-support-square-2026-11-23.md).
The independent AI review of the changed instructions is still to come and
has to cover this merge as well.
[Publication readiness](../publication-readiness.md) records this.
