# Publication framing for human-play procedures - 2026-11-18

Daniel approved this framing for KRK half-board, KRK quarter-board and KQK
Knight Follow, and requested its adoption in the standing instructions and
current documents, followed by commit and push.

## Adopted presentation

Present explicit, step-by-step mating procedures intended for human play,
with computational verification of their mating guarantees over the stated
domain. Player-usability studies are outside the publication scope, not an
unfinished requirement. Current publication material does not need routine
"practical usability untested" disclaimers, compulsory author-testing
statements or statements that broader player testing has not occurred.

Practical experience can be mentioned where relevant. Readers can assess the
presentation, try the methods and offer feedback that may inform later versions.
Continue to review concrete readability, ambiguity, calculations, memory and
other player obligations. Claims should be supported by the appropriate evidence.

This supersedes the presentation requirements in the earlier same-day
[author-play-testing decision](author-play-testing-and-review-status-2026-11-18.md)
and earlier mandates for negative usability qualifications. That record's
review-status facts remain applicable.

## Context and boundaries

Daniel reports playing through the methods himself and showing all three in
two online sessions with his former teacher, whom he described as a player of
about 2300 Elo. This records his reported experience, not a structured study or
measured participant outcomes. Its inclusion in publication material is optional.

The scientific claim concerns the mating procedures and their computationally
verified guarantees. No playing rule, controller or verification result changes.
The new Grok KRK half-board instruction-first review remains in progress; the
overall two-AI milestone and final-candidate publication decision remain pending.
(Later on 2026-11-18 that review was completed; see its
[record](grok-krk-half-review-2026-11-18.md). The final-candidate publication
decision remains pending.)
This decision does not request a release, tag, submission or archival deposit.

## Implementation and validation

Updated the standing instructions, publication and release policies, repository
and paper overviews, three active method introductions, companion scope text,
verification-methodology conclusion and manuscript. Rebuilt the three active
companion PDFs, combined playing-instructions PDF and paper reading copy.
Historical reviews, raw evidence, release records and the three frozen methods
retain their original wording.

Validation:

- `python tools/doc_gates.py`: 1,760 governing documents pass local-link and
  exchange-dependency checks.
- `python -m unittest discover -s tests -p test_instruction_litmus.py`:
  all six tests pass. The three exported playing-instruction excerpts also
  match commit `737b6eb8e10c2f358a437cb3348fe48a6e82692c` byte for byte.
  Regenerating the paper's instruction appendices leaves them unchanged.
- The three companion builds and combined playing-instructions build succeed
  on Windows. Tectonic compiles the paper under Ubuntu/WSL without warnings.
- The five PDFs contain 16, 15, 13, 13 and 25 pages respectively. Text checks
  confirm removal of the superseded qualifications. Rendered layouts were
  inspected, including the changed scope pages and paper sections. Pixel
  comparison against the preceding commit confirms that only the final scope
  page changes in each companion; all game diagrams and captions are unchanged.

No chess computation is rerun for this presentation-only change; the playing
instructions, production source and existing verification evidence are unchanged.
