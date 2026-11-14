# Development tasks

Completed and superseded tasks are removed; their history remains in Git and
the permanent decision records.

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

- [ ] Refine the integrated instructions with Daniel, then obtain renewed
  instruction-first review of the exact candidate in isolated workspaces.
  Freeze initial derivations, games and player-burden findings before code
  comparison. Previous reviews do not cover this change. Daniel authorized
  development integration before that review; publication readiness remains
  gated. Keep 0.6.0 as the baseline rather than adding a seventh method.
- [ ] Refresh the KRK half-board illustrated companion and example games for
  the integrated core, including a retreat and a refusal finish and their
  file reflections. The existing companion still illustrates the 0.6.0 core.
  Perform final whole-method verification on the settled instruction candidate;
  the current integration reuses retained measurements and focused checks.
- [ ] Before making a history-aware single-error recovery claim, audit both-turn
  repetition over every compliant prefix, one cage-preserving king-approach
  error and its complete permitted suffix. Keep cage-loss recovery, repeated
  errors, nonzero-clock limits and axis-switch experiments distinct; no new
  recovery playing instruction has been adopted.

## Preparation for the next independent AI review

Daniel requested staged technical verification on 2026-10-31, before starting
another independent AI review. Check all six methods; his stated later review
focus is KRK half-board, KRK quarter-board and KQK Knight Follow. Further KQK
half-board improvements are outside this preparation. Stage one is complete.
Daniel subsequently authorized stage two, which passed on the same day; see
the [bounded-check record](decisions/method-stage-two-preparation-2026-10-31.md).
On 2026-11-01 Daniel authorized cleanup of H1–H5 and stage three. The five
cleanup items are completed in commit `d879824`: current generated wording,
the six-method packet heading, current versus historical checker guidance,
Knight Follow's phase-ordered CLI listing and KQK quarter-board's manoeuvre
comments. Playing instructions are unchanged. The full stage-three run is
recorded in the [verification record](decisions/method-stage-three-preparation-2026-11-01.md).
The checker-only R5 repetition failure was repaired and its full rerun passed.
Daniel explicitly approved C1's mate ending on 2026-11-01; the
[adoption and follow-up checks](decisions/kqk-half-wait-mate-ending-2026-11-01.md)
close that finding. All three preparation stages are complete, with no open
preparation finding.

Later on 2026-11-01 Daniel requested the Gemini/AGY independent KRK half-board
review. Its [active record](decisions/gemini-krk-half-review-2026-11-01.md) pins
the core instructions at `6255fe1`. The prose account, independent selector,
five complete games and player-burden account are frozen. Ordinary chess replay
of all five games passed. The fourth harness passes isolated controls. Two
incomplete runs of the original independent selector expose rook-capture
failures. A separately retained code-only revision passes 24 controls and its
full 175,168-start measurement (maximum 47 White moves, no failures or audit
violations). Results were committed before the pinned author source was exposed
for the subsequent comparison.

The requested Gemini diagnostic review is now complete. Its separate revised
selector passes the full measurement and the complete candidate/reply/memory
comparison: 312,272 paired White states, 1,398,952 Black replies and zero
differences. All original findings, failed runs, code-only revisions and factual
errata are retained in the permanent record. No playing instruction changed.
This is one initial review, not publication clearance; the further round and
two-other-AI requirements remain part of the publication work below. Optional
wording recommendations remain unadopted recommendations, not open method fixes.

## Existing publication and method work

- [ ] Complete the [paper draft](paper/README.md) for KRK half-board, KRK
  quarter-board and KQK Knight Follow, as confirmed on 2026-11-11. Replace
  the draft's older Knight Push selection and half-board figures, and include
  the verification framework in the same article. Knight Follow retains its
  shortest king walk and restores the fixed two-square finish. Its open items are listed there:
  author details, verified references and the novelty comparison, final
  candidate figures and archive DOI, two qualifying independent reviews per
  method, and the AI-assistance disclosure. The draft is not a submission
  candidate.

- [ ] Finish verifying the KQK Knight Push method. Its five phases are
  written and implemented with instruction tests, and the complete check mates
  from all 144,508 legal starts within 30 White moves, and the one-move
  markers match. The document model, rewritten from the current text, agrees
  with the controller in every reached state. The inclusive rank/file-count definitions were approved and added on
  2026-10-30. Do not invent additional playing conditions or fallbacks.
  Obtain a fresh instruction-only review. Five rule-labelled teaching games
  in `docs/methods/examples/` replay through the current graph.
  `tools/live_checks.py` routinely runs Knight Push's own finishing-detector,
  geometry and symmetry check.
- [x] Publication blocker (Daniel, 2026-10-30): Knight Push applied its
  knight-distance and inversion rules to a one-line quarter cage that
  was not yet the final cage (Kb2/Qa1 against Kd8, 1.Qa7 Kc8, then 2.Qe7 by
  3.R3). Resolved on 2026-10-30 by Daniel's changes: 1.1 proceeds to a new
  phase four (KQK quarter-board's) with a one-line cage, phase three is used
  only without one, knight distance is 3.R1/3.F1 and mate is phase five. See
  the [specification](decisions/kqk-knight-push-phase-four-specification-2026-10-30.md).
  The proposed wider cage lock squares are a separate topic. A fresh
  instruction-only review of the changed method is still required.
  The 2026-10-28 direction-specific 3.R1/3.F1 update and phase-three title are
  implemented; [their verification](decisions/knight-push-specific-orientation-2026-10-28.md)
  retains the updated mean, 30-move maximum, model alignment and board history.
  Knight Follow's separate maximum-shrink replacement is already implemented
  and verified; see [its adoption record](decisions/kqk-knight-max-shrink-adopted-2026-10-27.md).
  The [overall 2026-10-28 audit](decisions/knight-push-overall-review-2026-10-28.md)
  passes full graph replay, document alignment, both-turn history, all eight
  board symmetries and Knight Push's own finishing detector on every legal start.
  A frozen instruction-only packet is prepared; no independent AI run or human
  trial is implied. Since the five-phase change, 3.R2/3.F2's orientation
  restriction is local to those rules; 3.R1/3.F1 (knight distance) still permit
  the opposite one-line orientation when their conditions hold.

## Five-phase Knight Push review follow-up

- [x] Correct current status and rule references after the five-phase adoption.
  Done 2026-10-30 (see the feedback reply).
  The phase-four specification still starts with "not adopted" and retains
  unresolved-D5/old-priority wording; label historical sections and mark the
  final decisions implemented. The implementation-guide row must include
  4.1-4.4 and 5.1-5.2. The task's direction-restriction statement must attach
  to 3.R2/3.F2; it is now 3.R1/3.F1 that may create the opposite orientation.
- [x] Done 2026-10-30. Link the current method's verification explanation to the retained
  five-phase audit rather than suggesting the 2026-10-28 four-phase audit
  covers the new behaviour. Use the exact source, checker and receipts in
  the [current verification](decisions/knight-push-phase-four-review-2026-10-30.md).
  Retain a receipt for the specification's intermediate step-one figures or
  label them as reported intermediate measurements rather than independently
  reverified results. Identify the paper PDF's actual input snapshot when
  refreshing its older-reading-copy disclaimer.
- [x] Done 2026-10-30. Show the king's support mating target in the new Knight Push phase-four
  4.3/4.4 diagrams (and consistently in 5.1). The guide builder currently
  marks waiting targets but returns no target for those rules; e.g. Game 3,
  move 3 uses b6 without showing that destination. Rebuild the diagrams and
  PDF and check the target against the applicable finishing-table row.

## Remaining review wording

- [ ] O3's introductory target wording, O7's 2x2 explanation and O9's
  optional guarantee sentence remain unadopted. Their scope is recorded in
  [the wording follow-up](decisions/round-two-wording-followup.md).
- [ ] Optional, later: KQK half-board 2.R1/2.F1 could say "a knight's move from
  Black's corner" instead of "knight distance from Black".

## Later explanation work

The [illustrated companions](docs/methods/illustrated/README.md) now provide
visual overviews, phase/rule-labelled walkthroughs and exceptional entry cases
for KRK half-board, KRK quarter-board, KQK Knight Push and KQK Knight Follow.
The half-board walkthrough shows the changing king approach square and the
waiting rook's inward step. These are explanatory materials, not practical
usability trials.
- [ ] Obtain renewed instruction-first review of KRK quarter-board's explicit
  corner-mating task adopted on 2026-10-30. It replaces delegated tactical
  solving while keeping the calls in rules 1.1 and 2.1 and forward-only phases.
  Technical verification and illustrated examples accompany the implementation;
  this does not establish practical usability or clear the publication gate.

## Manuscript work preserved from the previous review exchange

- [ ] Distinguish completed reviews of earlier instruction texts from pending
  qualifying reviews of the final candidate throughout the abstract,
  contributions and review section. Retain the reported Grok continuation
  findings and distinguish locally audited evidence from raw access/comparison
  records still held on the other machine.
- [ ] State the longest-line recurrence and its assumptions, including states
  offering both immediate mates and nonterminal choices. Explain that graph
  legality is separate from agreement with the written action sets; list the
  actual remembered state and avoid implying automatic proof of prose meaning.
- [ ] Finish the paper artifact checks: verify bibliography entries against
  originals, check the Stroehlein thesis type, credit the chess-piece artwork,
  cite optimal mate-length bounds, provide a portable figure rebuild, and
  identify the exact source/checker/receipt for every final results-table row.
  Regenerate and inspect the final PDF and instruction appendices together.

## Checker maintenance

- [ ] Make the new live-check runner repeatable: use fresh per-run output
  directories so four receipt-protecting checkers do not fail on a second run.
  Validate every `--only` name before graph export, and reject selections that
  would otherwise return success after running zero checks. Preserve existing
  receipts and the checkers' overwrite protection.
- [ ] Move the remaining live checkers' default result destinations from
  permanent evidence to ignored `target/`, with an explicit option for recording
  new evidence. Preserve historical files and update any output dependencies;
  the current KQK rule checker already follows this convention.
