# Two independent reviews per article method - 2026-11-19

**Milestone complete, accepted by Daniel.** Gemini and Grok each completed
one isolated instruction-first review of KRK half-board, KRK quarter-board
and KQK Knight Follow. These are six reviews by two AI systems, not six
independent systems. Model fallbacks or corrected assessments within a
review are not counted as additional reviews.

Daniel requested a pragmatic, truthful reconciliation of the actual input
versions, particularly the descriptive exit-state clarification. The other
publication requirements remain separate; no release, deposit, submission
or publication-readiness declaration is made here.

## Exact reviewed versions

The current candidate checked here is commit
`a79eb9acefdcc48540c71647daaa0be05a1648e6`.
All six reviewed candidates have the same runtime source files and identity,
`f22ca3c8c77ccf8d`. The comparison is of the actual instruction-only packet,
including its starting domain and reading guidance, not merely rule headings.

| Method | Review | Input commit | Difference from current instruction excerpt |
| --- | --- | --- | --- |
| KRK half-board | [Gemini](gemini-krk-half-review-2026-11-18.md) | `8cd7d8c8` | Exit-state definition only |
| KRK half-board | [Grok](grok-krk-half-review-2026-11-18.md) | `737b6eb8` | Identical |
| KRK quarter-board | [Gemini](gemini-krk-quarter-review-2026-11-18.md) | `c9922e39` | Identical |
| KRK quarter-board | [Grok](grok-krk-quarter-review-2026-11-18.md) | `f3520fc3` | Exit-state definition only |
| KQK Knight Follow | Gemini (`gemini-kqk-knight-follow-review-2026-11-18.md`, removed on 2026-12-04) | `db07505a` | Identical |
| KQK Knight Follow | Grok (`grok-kqk-knight-follow-review-2026-11-18.md`, removed on 2026-12-04) | `063a1e81` | Exit-state definition only |

The earlier definition described the exit position only after Black's reply.
Commit `c9922e39` adds the immediate exit after White's prescribed checkmate.
It adds no action, candidate, priority, continuation, entry condition or
player check. The mating rules already end the game. Daniel accepts the
earlier three reviews with this explicit reconciliation. Grok's new
half-board review already saw the clarified definition.

Later introductory framing, explanations, examples, captions and diagrams
are outside the reviewed instruction excerpts. They are not represented as
independently reviewed merely because the playing instructions are covered.

## Completed results and qualifications

The retained reviews contain independent derivation and exhaustive
verification before author-code disclosure, then full code-aware comparison.
Their isolation accounts, staged freezes, corrections and player-burden
assessments remain part of the evidence. The present audit checks the
retained records and their identities; it does not replay the original
review sessions or repeat the exhaustive runs.

| Method | Legal starts, all mating | Maximum White moves | Review comparison qualification |
| --- | ---: | ---: | --- |
| KRK half-board | 175,168 | 37 | Gemini: moves and continuations agree, with the attribution defect below. Grok: no comparison mismatch. |
| KRK quarter-board | 175,168 | 36 | Both completed comparisons agree, including selecting rules. |
| KQK Knight Follow | 144,508 | 32 | Both completed comparisons agree, including selecting rules. |

Gemini half-board's original and second selectors had a king-guard coding
error and failed 20,452 starts. Its corrected selector was frozen and
exhaustively verified before author-code disclosure; that is the successful
result above. Its final comparison still has **23,056 normalized
selecting-rule differences**: the reviewer omitted the tightening condition
when distinguishing 2.R2/2.F2 from 2.R3/2.F3. The resulting moves and
continuations coincide. This is a reviewer coding error, not mere label
formatting, and not complete selecting-rule agreement. The frozen selector
and mismatch records remain unchanged. Grok's new half-board review matches
both moves and selecting rules without this defect.

The records also retain reviewer prose errors, withdrawn claims and optional
editorial observations. In particular, Grok half-board's off-path examples
do not establish failures reachable by following the method. Its two
misnumbered source comments are acknowledged in its record; the executable
labels and moves are correct. This task changes neither those comments nor
the reviewed playing instructions. No additional playing rule is adopted.

The accepted Knight Follow phase-two mate is documented in the
[companion decision](knight-follow-waiting-demonstration-2026-11-19.md).
It follows the existing text and changes no instruction, so it does not
restart this milestone. This is not permission to ignore an actual future
method failure.

## Reconciliation checks

Run the committed [checker](../tools/checks/review_version_reconciliation.py):

```text
python tools/checks/review_version_reconciliation.py --ref a79eb9acefdcc48540c71647daaa0be05a1648e6 --output target/six-review-reconciliation.json
```

The [result](evidence/two-independent-reviews-2026-11-19/reconciliation.json)
verifies each original document against its packet manifest, the initial
ZIP's two-file boundary and input hashes, reconstructed instruction excerpts,
and exact equality of all runtime source files. Only the single specified
exit-state paragraph may differ. It also checks retained Gemini final
assessments, errata and full-comparison artifacts against their manifests,
and the repository-retained Grok stage files against all three stage inventories.

Grok's inventories additionally name session files and other artifacts
retained on the iMac rather than in this repository. Their absence here is
disclosed in the review records and counted separately in this result; they
were not rehashed in this audit. Do not describe this as rechecking every
artifact of the external archives. The
[manifest](evidence/two-independent-reviews-2026-11-19/manifest.json)
pins this checker and its result.

The current review milestone is closed. Final-candidate technical validation,
remaining manuscript and archive preparation, and Daniel's readiness
decision continue under the existing publication gate. Reconcile any later
substantive candidate change before transferring these conclusions to it.
