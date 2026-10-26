# Development tasks

Completed and superseded tasks are removed; their history remains in Git and
the permanent decision records.

- [ ] KQK Knight Push.

## Remaining review wording

- [ ] O3's introductory target wording, O7's 2x2 explanation and O9's
  optional guarantee sentence remain unadopted. Their scope is recorded in
  [the wording follow-up](decisions/round-two-wording-followup.md).
- [ ] Optional, later: KQK half-board FR1/FF1 could say "a knight's move from
  Black's corner" instead of "knight distance from Black".

## Checker maintenance

- [ ] Resolve the full pre-release formatting failure in
  `src/kqk/knight_approach.rs`, `src/krk/quarter.rs` and
  `tests/quarter_quick.rs`; both Ubuntu/WSL and Windows format checks fail.
- [ ] Repair the current KQK quarter-board L1 checker: its imported older
  repetition helper raises `KeyError: 'ZB1'` on the current startup labels.
  Preserve historical models and evidence. The separate all-method board
  history check already passes; the dedicated L1 checker itself remains failed.
- [ ] Replace the obsolete band-finish comparison behind the tool named
  `kqk_current_rule_check.py` with a comparison for the current fixed-square
  finish and startup phases. It expects `ReachBand` where the controller
  enters `Mate`, first at `8/8/8/8/8/8/4Q3/K5k1 w - - 0 1`. Preserve the
  historical band model and its measurements. See the
  [full verification record](decisions/pre-release-verification-2026-10-26.md).
- [ ] Move the remaining live checkers' default result destinations from
  permanent evidence to ignored `target/`, with an explicit option for recording
  new evidence. Preserve historical files and update any output dependencies;
  the current KQK rule checker already follows this convention.
