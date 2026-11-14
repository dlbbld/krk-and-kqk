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
- [ ] Perform final whole-method verification on the settled instruction candidate;
  the current integration reuses retained measurements and focused checks.
- [ ] Before making a history-aware single-error recovery claim, audit both-turn
  repetition over every compliant prefix, one cage-preserving king-approach
  error and its complete permitted suffix. Keep cage-loss recovery, repeated
  errors, nonzero-clock limits and axis-switch experiments distinct; no new
  recovery playing instruction has been adopted.

## Existing publication and method work

- [ ] Complete the [paper draft](paper/README.md) for KRK half-board, KRK
  quarter-board and KQK Knight Follow, as confirmed on 2026-11-11. Since
  2026-11-14 the draft covers these three methods with the day's instruction
  texts, figures and measured figures, and the verification framework is in
  the same article. Its open items are listed there:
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
