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
  comparison. Previous reviews do not cover this change. Daniel authorized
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

- [ ] Obtain Daniel's decision on Gemini quarter-board review proposals:
  GQH-1 adds missing check signs to two alternative-move annotations; GQH-2
  states fixed cage lock squares at Phase 4 entry in both main companion
  games; optional GQH-3 illustrates rule 2.3's differing continuations after
  Black's reply. The completed [review record](decisions/gemini-high-level-krk-quarter-2026-11-17.md)
  gives the evidence and discussion points. No change is adopted yet.
- [ ] Obtain Daniel's decision on Knight Follow review proposal GKF-1:
  replace the generic green-ring legend with "A green ring marks the support
  mating square during our king's phase-four approach." Optional further
  illustrations and explanations remain discussion points; no method change
  is needed or adopted. The completed
  [review record](decisions/gemini-high-level-kqk-knight-follow-2026-11-17.md)
  records complete exhaustive agreement and the coordinator's disposition
  of Gemini's findings. No change has been adopted yet.

- [ ] Complete the [paper draft](paper/README.md) for KRK half-board, KRK
  quarter-board and KQK Knight Follow, as confirmed on 2026-11-11. Since
  2026-11-16 the draft includes the approved instruction refinements and
  fresh measured figures for these three methods, and the verification framework is in
  the same article. Its open items are listed there:
  author details, verified references and the novelty comparison, final
  candidate figures and archive DOI, two qualifying independent reviews per
  method, and the AI-assistance disclosure. The draft is not a submission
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
waiting rook's inward step. These are explanatory materials, not practical
usability trials.
- [ ] Obtain renewed instruction-first review of KRK quarter-board's explicit
  corner-mating task adopted on 2026-10-30. It replaces delegated tactical
  solving while keeping the calls in rules 1.1 and 2.1 and forward-only phases.
  Technical verification and illustrated examples accompany the implementation;
  this does not establish practical usability or clear the publication gate.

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
