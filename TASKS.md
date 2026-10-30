# Development tasks

Completed and superseded tasks are removed; their history remains in Git and
the permanent decision records.

- [ ] Complete the [paper draft](paper/README.md) for KRK half-board, KRK
  quarter-board and KQK Knight Push. Its open items are listed there:
  author details, verified references and the novelty comparison, final
  candidate figures and archive DOI, two qualifying independent reviews per
  method, and the AI-assistance disclosure. The draft is not a submission
  candidate.

- [ ] Finish verifying the KQK Knight Push method. Its four phases are
  written and implemented with instruction tests, and the complete check mates
  from all 144,508 legal starts within 30 White moves, and the one-move
  markers match. The document model, rewritten from the current text, agrees
  with the controller in every reached state. The rank/file-count definitions
  remain deferred. Do not invent additional playing conditions or fallbacks.
  Obtain a fresh instruction-only review. Five rule-labelled teaching games
  in `docs/methods/examples/` replay through the current graph.
  `tools/live_checks.py` routinely runs Knight Push's own finishing-detector,
  geometry and symmetry check.
  The 2026-10-28 direction-specific 3.R1/3.F1 update and phase-three title are
  implemented; [their verification](decisions/knight-push-specific-orientation-2026-10-28.md)
  retains the updated mean, 30-move maximum, model alignment and board history.
  Knight Approach's separate maximum-shrink replacement is already implemented
  and verified; see [its adoption record](decisions/kqk-knight-max-shrink-adopted-2026-10-27.md).
  The [overall 2026-10-28 audit](decisions/knight-push-overall-review-2026-10-28.md)
  passes full graph replay, document alignment, both-turn history, all eight
  board symmetries and Knight Push's own finishing detector on every legal start.
  A frozen instruction-only packet is prepared; no independent AI run or human
  trial is implied. 3.R1/3.F1's orientation restriction is local to those rules;
  3.R2/3.F2 still permit the opposite one-line orientation when their conditions hold.

## Remaining review wording

- [ ] O3's introductory target wording, O7's 2x2 explanation and O9's
  optional guarantee sentence remain unadopted. Their scope is recorded in
  [the wording follow-up](decisions/round-two-wording-followup.md).
- [ ] Optional, later: KQK half-board 2.R1/2.F1 could say "a knight's move from
  Black's corner" instead of "knight distance from Black".

## Later explanation work

The [illustrated companions](docs/methods/illustrated/README.md) now provide
visual overviews, phase/rule-labelled walkthroughs and exceptional entry cases
for KRK half-board, KRK quarter-board and KQK Knight Push. The half-board
walkthrough shows the changing king approach square and the waiting rook's
inward step. These are explanatory materials, not practical usability trials.
- [ ] Replace KRK quarter-board's delegated mate-within-three task before
  presenting the method as the intended complete basic procedure. Daniel
  rejected that tactical-solving burden on 2026-10-30; a generic mate-in-two
  task does not remove it. Specify explicit moves and continuations covering
  the complete corner/opposition entry family of rules 1.1 and 2.1, obtain
  agreement, then verify the affected method and update evidence and examples.
  Do not merely delete the trap rules: with White Ka3/Rb5 and Black Ka1,
  removing 1.1 lets 1.3 admit Rb2, which stalemates. Existing rules and the
  whole-task budget remain adopted until a checked replacement is agreed;
  the present 36-move bound is not automatically a bound for a replacement.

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
