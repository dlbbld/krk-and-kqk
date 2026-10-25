# Development tasks

Completed and superseded tasks are removed; their history remains in Git and
the permanent decision records.

- [ ] KQK Knight Push.

## Remaining review wording

- [ ] O8 remains pending by Daniel's explicit instruction: glossary and
  vocabulary work, including "available square", "free corner", "bordering
  edge", "inward", the two square-safety phrasings and the plan's cage names.
  Coordinate this with the vocabulary work already underway. O3's introductory
  target wording, O7's 2×2 explanation and O9's optional guarantee sentence
  remain unadopted. The completed changes and remaining scope are recorded in
  [the wording follow-up](decisions/round-two-wording-followup.md).
- [ ] Optional, later: KQK half-board FR1/FF1 could say "a knight's move from
  Black's corner" instead of "knight distance from Black". The cage name
  ("queen box cage" or "quarter cage") is decided in the naming proposal.

## Checker maintenance

- [ ] Move the remaining live checkers' default result destinations from
  permanent evidence to ignored `target/`, with an explicit option for recording
  new evidence. Preserve historical files and update any output dependencies;
  the current KQK rule checker already follows this convention.
- [ ] Two negative controls in `explicit_continuations_check.py` fail since
  `55bb4d3` (KQK half-board FF5 body symmetry; the old-FR4 control now equals
  the current wording). No continuation problem is reported.
