# Development tasks

Completed and superseded tasks are removed; their history remains in Git and
the permanent decision records.

KQK half-board, KQK quarter-board and KQK Knight Push are
[frozen since 2026-11-15](FROZEN.md). Their parked tasks are listed there and
are not open tasks. Add no task for them here until the article is submitted,
unless Daniel names the method.

## Manuscript coverage of the Lean proofs

Update the manuscript's verification and limitations sections to include
full-domain mate and repetition for KRK quarter-board and KQK Knight Follow.
Distinguish the kernel-replayed Knight Follow 31-move witness from the
compiler-trusted universal theorems. For KRK quarter-board the theorem
states the upper bound of 36; the graph establishes attainment.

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

Gemini and Grok have each completed an instruction-first review of all three
article methods. Daniel accepted the milestone on 2026-11-19; the
[six-review reconciliation](decisions/two-independent-reviews-2026-11-19.md)
records the exact packets, descriptive exit-state caveat and reviewer-specific
qualifications. The current instructions and runtime sources are reconciled.
A later method change needs a scoped assessment of its effect on that evidence.

- [ ] At the final publication candidate, repeat whole-method verification on
  its exact committed sources. The 2026-11-16 development candidate has fresh
  exhaustive replay, model pairing and both-turn history checks; see the
  [adoption record](decisions/approved-method-refinements-2026-11-16.md).
- [ ] Before making a history-aware single-error recovery claim, audit both-turn
  repetition over every compliant prefix, one cage-preserving king-approach
  error and its complete permitted suffix. Keep cage-loss recovery, repeated
  errors, nonzero-clock limits and axis-switch experiments distinct; no new
  recovery playing instruction has been adopted.

## Knight Follow support mating square, 2026-11-23

Daniel adopted one support mating square per corner for KQK Knight Follow;
see the [adoption record](decisions/kqk-knight-follow-support-square-2026-11-23.md).

- [ ] Independent AI review of the changed Knight Follow instructions.
  Gemini's and Grok's completed reviews cover the finishing table before
  this change. Daniel stated on 2026-11-23 that this review is still to come.
  It also has to cover the merge of 3.4 Restore knight distance and 3.5
  Follow into 3.4 Follow, decided by Daniel on 2026-11-24; see the
  [adoption record](decisions/kqk-knight-follow-follow-merge-2026-11-24.md).
  It also has to cover the corner mate of phase zero, the changed valid
  quarter cage and the new phase two, adopted by Daniel on 2026-11-25; see
  the [adoption record](decisions/kqk-knight-follow-establish-knight-distance-2026-11-25.md).
  It also has to cover the definition of a square attacked by Black's king
  and the shorter first sentence of 4.1, both of 2026-11-26 after Grok's
  high-level review of 2026-11-25, a development check; see the
  [adoption record](decisions/kqk-knight-follow-wording-after-grok-2026-11-26.md).
  Grok's instruction-first review of this text was completed on 2026-11-26;
  see the [record](decisions/grok-kqk-knight-follow-review-2026-11-26.md).
  The second independent review of this text is open, and so are Daniel's
  decisions on the wording points of Grok's review.
- [ ] Windows build of the Knight Follow method book PDF, if one is wanted:
  the HTML was revised on 2026-11-25 on the iMac.

## Existing publication and method work

- [ ] In the KRK half-board paper, distinguish two contributions. First,
  describe how the familiar rook fence, king opposition and checking advance
  become an explicit procedure covering every legal White-to-move start,
  including blocked builds and corner stalemates. Compare earlier teaching
  instructions before claiming that this degree of coverage is new. Second,
  explain Daniel's check with mate trap and its measured improvement over
  the fixed-direction 0.6.0 core, which could tighten directly and used
  opposition for its checking advance. Across 175,168 starts with a zero
  halfmove clock, the maximum fell from 47 White moves to 37 with the
  depth-restricted mate-trap check. That saves ten moves in the worst case
  and increases the margin to fifty from three moves to thirteen. Attribute
  the figures to these specific procedures. Check historical sources for
  precedents for the motif and for its use as a systematic playing rule.
  [Controlled comparison](decisions/krk-half-edge-push-2026-11-01.md)
  and [adopted-method verification](decisions/approved-method-refinements-2026-11-16.md).

- [ ] Complete the [paper draft](paper/README.md) for KRK half-board, KRK
  quarter-board and KQK Knight Follow, as confirmed on 2026-11-11. Since
  2026-11-16 the draft includes the approved instruction refinements and
  fresh measured figures for these three methods, and the verification framework is in
  the same article. Its open items are listed there:
  author details, verified references and the novelty comparison, final
  candidate figures and archive DOI, the per-method review citations with
  reviewed-version reconciliation, and the AI-assistance disclosure. The draft is not a submission
  candidate.
- [ ] A separate e-mail address for publishing is needed (recorded by Daniel
  on 2026-11-24). Set it up before the author contact is entered in the
  paper, an archival deposit or a submission.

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
