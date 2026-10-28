# Development tasks

Completed and superseded tasks are removed; their history remains in Git and
the permanent decision records.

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
  The 2026-10-28 direction-specific FR1/FF1 update and phase-three title are
  implemented; [their verification](decisions/knight-push-specific-orientation-2026-10-28.md)
  retains the updated mean, 30-move maximum, model alignment and board history.
  Knight Approach's separate maximum-shrink replacement is already implemented
  and verified; see [its adoption record](decisions/kqk-knight-max-shrink-adopted-2026-10-27.md).
  The [overall 2026-10-28 audit](decisions/knight-push-overall-review-2026-10-28.md)
  passes full graph replay, document alignment, both-turn history, all eight
  board symmetries and Knight Push's own finishing detector on every legal start.
  A frozen instruction-only packet is prepared; no independent AI run or human
  trial is implied. FR1/FF1's orientation restriction is local to those rules;
  FR2/FF2 still permit the opposite one-line orientation when their conditions hold.

## Remaining review wording

- [ ] Decide whether to move KRK half-board's phase-zero handling into phase one.
  The [isolated comparison](decisions/krk-half-phase-one-options-2026-10-28.md)
  verifies both B1/B2 stalemate exclusions and a provisional B0 moving the rook
  to the opposite empty edge line, then B1. Both mate all 175,168 starts within
  47 White moves (31 with the optional optimization); B0 is used at most once
  and its next B1 always builds the cage. B0 is recommended for discussion;
  neither alternative nor renumbering is adopted.

- [ ] O3's introductory target wording, O7's 2x2 explanation and O9's
  optional guarantee sentence remain unadopted. Their scope is recorded in
  [the wording follow-up](decisions/round-two-wording-followup.md).
- [ ] Optional, later: KQK half-board FR1/FF1 could say "a knight's move from
  Black's corner" instead of "knight distance from Black".

## Later explanation work

- [ ] After the methods work, revisit the KRK half-board explanation and
  diagrams for the changing king approach square and the waiting move's
  inward step along the rook's current rank/file. Daniel deferred this work
  on 2026-10-26; the current pass concerns instructions and implementation.
- [ ] Later, consider teaching help for KRK quarter-board's delegated
  mate-within-three task without distracting from the main method. Retain
  the task and its whole-task budget for now; no replacement is adopted.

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
