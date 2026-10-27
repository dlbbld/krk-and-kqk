# Development tasks

Completed and superseded tasks are removed; their history remains in Git and
the permanent decision records.

- [ ] Continue the KQK Knight Push instruction skeleton, then implement and
  verify it. The current document has exactly four phases: one builds a
  queen quarter cage; two makes one maximum shrink (A1); three selects and
  keeps rank/file play, with FR1–FR4 and mirrored FF1–FF4; four mates (M1/M2).
  FR1/FF1 preserve the cage corner and do not increase the chosen rank/file
  span; they test only for the final cage, continuing with M1 after Black's
  reply when it is created. The old K1–K3, F1–F5 and temporary L1–L4 phases
  are removed from the skeleton. Complete the remaining continuations:
  FR1/FF1's non-final branch and FR2–FR4/FF2–FF4. The rank/file-count definitions
  remain deferred. Do not invent additional playing conditions or fallbacks.
  Daniel requested written instructions only for this handoff. The Knight
  Push controller, helpers, copied tests and document model still implement
  the pre-amendment release-0.5.0 baseline, so full live instruction/controller
  alignment is pending. Old example games were removed from the skeleton;
  prepare fresh examples and measurements after the rules are complete.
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
