# Quick review after the Grok high-level follow-ups

Reviewed commit: `2b7d1347ccfe1e28f27ea25a1f9d42d5e731d91f`.
Follow-up candidate: `44d08e8e45e3996d85b9567baee7a1133af02e29`, incorporating
the concurrent approved wording change `ef799e1` (see addendum below).
Runtime source identity: `f22ca3c8c77ccf8d`.
Reviewer: Codex, 2026-11-17. This is a coordinator's integration check,
not an independent derivation or a qualifying publication review.

## Outcome

No blocking finding and no additional method correction proposed. The
current material is suitable for preparing the next high-level review when
Daniel requests it. No Gemini review was started.

Reviewed the three commits after `f5a2a46`, the recorded dispositions of
both Grok reviews, the changed Knight Follow captions and four new games,
the companion builder, the continuation-check correction and the review
packet changes. The playing instruction documents and all of `src/` are
unchanged from `f5a2a46`.

The companion changes clarify existing rules: the king's location inside
the block, cage sizes before and after the move, the five permitted king
waiting squares and a Black reply that selects a different next rule. The
new cases illustrate building after Black's reply, a tied minimum shrink,
restoring knight distance without reaching the target cage, and the
32-move line. The later-decision diagram explicitly identifies its position
after 1. Qc4 Ka7. These examples add no playing instruction.

The continuation checker now mirrors the capitalized Rank mate/File mate
step names as well as the underlying rank/file wording. This repairs the
checker after the approved naming alignment.

## Checks

- All 21 high-level packet tests pass. Both quarter-board and Knight
  Follow packets build in the tests; negative controls reject the maximum
  outside the allowed longest-defence material and reject the number of
  starts and mean inside that material.
- All 48 illustrated games replay against the current controllers under
  Ubuntu/WSL: 389 White choices and their rule labels agree. Games end in
  legal mate without repetition or a fifty-move draw; source-pin checks
  and the false-rule negative control pass.
- The method surface checker passes for all six methods at the commit and
  runtime identity above, including document/export/label consistency.
- Focused manoeuvre-text checks pass for both KRK instruction documents.
- The document gate passes: links in 1,162 governing documents resolve,
  with no prohibited dependency on the review exchange.
- Rendered and inspected the changed Knight Follow PDF pages 1, 2, 3, 6,
  9 and 10. Captions, the later-decision board and the complete longest line
  are readable, without clipping or overlap.

## Scope of the next review

The recorded allowance of 2026-11-17 deliberately exposes the author's
maximum and longest line in the KRK quarter-board and Knight Follow
companions. The review request discloses this and asks the reviewer to
measure independently without fitting its implementation to that figure.
Agreement on the maximum is therefore not blind. This is the agreed
high-level procedure, not a change to the instruction-first publication gate.

This quick check did not repeat exhaustive verification or audit Grok's
external frozen workspaces on the other computer. Replaying the longest
line confirms its permitted moves and length, not by itself the global
maximum. The playing source is unchanged; existing exhaustive evidence is
not replaced by this report. Fresh packet creation must still bind the
chosen commit to its matching author graph before the next review starts.

## Concurrent wording change and printing-copy correction

While publishing this report, `ef799e1` arrived on the branch. It removes
the explanation of parenthesized step numbers from the KRK quarter-board
instruction document, as approved by Daniel, and updates the paper appendix
and paper PDF. Merged without rewriting either history. Runtime source
identity remains unchanged. The 21 packet tests and all six method surface
checks pass again at the follow-up candidate above.

One integration issue was found: the separate three-method printing PDF
still contained the removed sentence on page 6. Rebuilt that PDF from the
current documents, verified the old sentence is absent and inspected the
rendered quarter-board pages 5-8. This corrects the generated copy without
changing any source instruction. No unresolved finding remains.
