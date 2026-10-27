# Development tasks

Completed and superseded tasks are removed; their history remains in Git and
the permanent decision records.

- [ ] Complete the KQK Knight Push method. The four phases, their
  continuations, FR1/FF1's one-line cage move (from quarter-board R1) and the
  cage-lock exclusion for FR4/FR5 and FF4/FF5 are written and implemented,
  with instruction tests. The complete check mates from 105,852 of 144,508
  legal starts. FR5/FF5 can repeat with our king on a square the queen needs
  (Qb4 against Kd3/Kc2 with our king on a4/a3), and 24 positions have no
  allowed move (Qc3 against Kb1 with our king on d1). Daniel decides the
  corrections.
  The rank/file-count definitions remain deferred. Do not invent additional
  playing conditions or fallbacks. Afterwards, update the document model and
  prepare fresh examples and measurements.
  Knight Approach's separate maximum-shrink replacement is already implemented
  and verified; see [its adoption record](decisions/kqk-knight-max-shrink-adopted-2026-10-27.md).

## Remaining review wording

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
