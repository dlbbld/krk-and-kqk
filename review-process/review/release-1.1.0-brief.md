# Review request for release 1.1.0

Candidate `f0f82c592cd34aa220b7263019df16568c136d08` on `random-measure`.
Controller source identity `dfb8de021c2f3b69`. The [verification record](../../decisions/release-1.1.0-verification.md)
identifies the study checker separately.

Please review the candidate and verification record independently before
the PR to `main`. Read-only review is enough. Please report a verdict and
any blocking findings with file and line references.

1. Check [release scope](../../RELEASING.md#release-scope) against Daniel’s
   decision. The paper and books stay at `1.0.0`. Compare the retained files
   with that tag. The method suite was deliberately excluded.
2. Check the six means, 18 decimal places, reachable mate counts and rook
   capture rules against the [study](../../decisions/random-measure.md),
   checker and evidence. Check that the counts distinguish boards and
   symmetry classes.
3. Check the version, changelog, README links, notes below and the
   C++20 requirement in the independent verification script. Confirm the
   changes after the candidate are confined to records and documentation.

The draft uses the future tag for study links. Check the paths at the
candidate now. After tagging, insert the full merge SHA and have both
reviewers independently check the live links and GitHub draft. No new
PDFs or archive deposit are planned.

## Draft GitHub release notes

---

## Random winning play in five chess endgames

How long does mate take if White always keeps a forced win but chooses uniformly among the moves that do so? Black chooses uniformly among the longest defences against perfect play. Repetitions are allowed and move-count draws are ignored.

The [study](https://github.com/dlbbld/krk-and-kqk/blob/1.1.0/decisions/random-measure.md) starts each endgame from a position where perfect play takes the most moves to mate. It covers a queen, a rook, bishop and knight, opposite-coloured bishops and two rooks. From the same mate-in-seven position with two rooks, allowing rook captures increases the mean from about 6,108 to 27.7 billion White moves.

- [Exact rational bounds](https://github.com/dlbbld/krk-and-kqk/blob/1.1.0/decisions/evidence/random-measure.txt) certify the first 18 decimal places of all six means. An [independent implementation](https://github.com/dlbbld/krk-and-kqk/blob/1.1.0/decisions/random-measure.md#independent-verification) confirms them.
- The [checkmate counts](https://github.com/dlbbld/krk-and-kqk/blob/1.1.0/decisions/random-measure.md#reachable-checkmate-positions) distinguish individual final boards from classes under rotation and reflection.
- The [reproduction instructions](https://github.com/dlbbld/krk-and-kqk/blob/1.1.0/decisions/random-measure.md#reproduce-the-results) cover both the means and the checkmate counts.

The three playing methods, their proofs, the paper and the illustrated method books remain unchanged from [1.0.0](https://github.com/dlbbld/krk-and-kqk/releases/tag/1.0.0).
