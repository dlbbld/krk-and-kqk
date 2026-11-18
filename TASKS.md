# Development tasks

Completed and superseded tasks are removed; their history remains in Git and
the permanent decision records.

KQK half-board, KQK quarter-board and KQK Knight Push are
[frozen since 2026-11-15](FROZEN.md). Their parked tasks are listed there and
are not open tasks. Add no task for them here until the article is submitted,
unless Daniel names the method.

## KRK half-board revision after the 0.6.0 checkpoint

Release 0.6.0 remains the reproducible 47-move core baseline. On 2026-11-01
Daniel explicitly requested integrating the already measured 37-move edge-push
core into the current method for development, without another long full-domain
measurement. He confirmed retaining the existing depth-one finish. The
[current instructions](docs/methods/krk-half-board-method.md) now include
2.R5/2.F5 with the explicit check/refusal wait/mate steps. The rank/file
switch was dropped from the instructions on 2026-11-12; the controller keeps
it as an experiment with its earlier choices, skipping those new rules. The separate
b/g-file knight-distance check is not included.
The [integration record](decisions/krk-half-mate-trap-integration-2026-11-01.md)
records source-equivalence and continuation checks against the retained
experiment, focused Rust/Python checks and the three requested 37-move PGNs.

- [ ] Obtain renewed instruction-first review of the exact candidate in
  isolated workspaces after the approved 2026-11-16 refinements and removal
  of the quarter-board king-building rule.
  Freeze initial derivations, games and player-burden findings before code
  comparison. Gemini's KRK half-board review of commit `8cd7d8c8` is now
  [complete](decisions/gemini-krk-half-review-2026-11-18.md), with reviewer
  errors and Daniel's editorial decisions recorded. Gemini's fresh
  KRK quarter-board review of commit `c9922e39` is also
  [complete](decisions/gemini-krk-quarter-review-2026-11-18.md), including
  exhaustive checks and the complete code-aware comparison. Gemini's fresh
  KQK Knight Follow review of commit `db07505a` is
  [complete](decisions/gemini-kqk-knight-follow-review-2026-11-18.md), with
  all 144,508 starts successful and zero full-comparison discrepancies.
  Grok's [quarter-board](decisions/grok-krk-quarter-review-2026-11-18.md)
  and [Knight Follow](decisions/grok-kqk-knight-follow-review-2026-11-18.md)
  reviews are also complete. Grok's new
  [half-board review](decisions/grok-krk-half-review-2026-11-18.md) of
  commit `737b6eb8` is complete as well, so both reviewers have reviewed all
  three methods instruction-first. Daniel accepts the descriptive
  exit-state clarification as preserving completed reviews. The
  [status record](decisions/author-play-testing-and-review-status-2026-11-18.md)
  distinguishes this from final publication readiness. Daniel authorized
  development integration before that review; publication readiness remains
  gated. Keep 0.6.0 as the baseline rather than adding a seventh method.
- [ ] At the final publication candidate, repeat whole-method verification on
  its exact committed sources. The 2026-11-16 development candidate has fresh
  exhaustive replay, model pairing and both-turn history checks; see the
  [adoption record](decisions/approved-method-refinements-2026-11-16.md).
- [ ] Before making a history-aware single-error recovery claim, audit both-turn
  repetition over every compliant prefix, one cage-preserving king-approach
  error and its complete permitted suffix. Keep cage-loss recovery, repeated
  errors, nonzero-clock limits and axis-switch experiments distinct; no new
  recovery playing instruction has been adopted.

## Existing publication and method work

- [ ] Complete the [paper draft](paper/README.md) for KRK half-board, KRK
  quarter-board and KQK Knight Follow, as confirmed on 2026-11-11. Since
  2026-11-16 the draft includes the approved instruction refinements and
  fresh measured figures for these three methods, and the verification framework is in
  the same article. Its open items are listed there:
  author details, verified references and the novelty comparison, final
  candidate figures and archive DOI, the per-method review citations with
  reviewed-version reconciliation, and the AI-assistance disclosure. The draft is not a submission
  candidate.

## Remaining review wording

- [ ] O3's introductory target wording, O7's 2x2 explanation and O9's
  optional guarantee sentence remain unadopted. Their scope is recorded in
  [the wording follow-up](decisions/round-two-wording-followup.md).

## Later explanation work

The [illustrated companions](docs/methods/illustrated/README.md) now provide
visual overviews, phase/rule-labelled walkthroughs and exceptional entry cases
for all six methods.
The half-board walkthrough shows the changing king approach square and the
waiting rook's inward step. These materials explain the playing instructions.
The renewed instruction-first reviews of KRK quarter-board's explicit
corner-mating task are complete through
[Gemini](decisions/gemini-krk-quarter-review-2026-11-18.md) and
[Grok](decisions/grok-krk-quarter-review-2026-11-18.md). Final-candidate
reconciliation remains part of the publication gate.

## Manuscript work preserved from the previous review exchange

- [ ] In the review section, report the reviews of the final candidate
  once they exist. Retain the reported Grok continuation findings and
  distinguish locally audited evidence from raw access/comparison records
  still held on the other machine.
- [ ] Finish the paper artifact checks: compare the bibliography entries
  with the printed originals (catalogue records were compared on
  2026-11-15; the page range of the ICGA Journal article is unconfirmed),
  cite optimal mate-length bounds (16 for KRK is documented by the UCI
  King-Rook vs. King dataset; a citable source for KQK's 10 is missing),
  and identify the exact source/checker/receipt for every final
  results-table row. Regenerate and inspect the final PDF and instruction
  appendices together at the final candidate.
