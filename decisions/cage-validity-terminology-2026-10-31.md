# Explicit cage validity

Daniel requested and adopted this refinement on 2026-10-31. It changes the
presentation of existing restrictions, not the permitted-game relation.

## Scope

- KRK quarter-board: quarter cage is the broad geometric rectangle; a block
  of two times two squares is invalid, and every other quarter cage is valid.
- KQK quarter-board, Knight Follow and Knight Push: quarter cage is the broad
  geometric rectangle; a queen a knight's move from its corner makes it
  invalid. These are the two-times-three and three-times-two blocks.
- KQK half-board: a half cage is invalid when Black is in a corner and the
  queen is at knight distance from Black. The condition also classifies its
  rank/file variants. The additional phase-one exclusion concerning Black
  next to the corner remains in force.
- KRK half-board: no analogous exclusion exists, so its definitions and
  playing instructions are unchanged.

The building phase explicitly accepts either no geometric cage or an invalid
one. Building, shrinking, retention and advancement predicates use valid
cages. One-rank, one-file and one-line quarter cages remain valid-only types,
as do final cages and the existing shrink/waiting-target definitions. Thus
the broader geometric definition cannot make an excluded block skip into
ordinary reduction or finishing play.

The rook method's phase-one entry still tests connection. Neither stalemate
trap is narrowed to invalid cages: their existing corner-opposition tests
and prescribed mating task remain. The king step of 3.2 and the finishing
wait can temporarily remove the cage geometry; no general requirement to
keep a cage after every individual move has been added.

## Implementation boundary

The existing controller/model predicates named `cage`, `cage_size` and their
half-cage equivalents already test what the instructions now explicitly call
valid cages. They retain that meaning. No new fallback, safety filter,
priority, continuation or move is introduced. Broad geometric cages are a
reader-facing classification, not additional candidates for those predicates.

All runtime files listed by `tools/method_tools.py` were compared with commit
`c3ec22f` after LF normalization and are byte-identical. Runtime source identity
remains `111d899f16384bef`. Historical measurements, checker pins and their
recorded identities are not edited or relabelled.

## Documentation and verification

The master glossary and group-specific inventory, all five affected instruction
documents, implementation explanation, affected PGN captions, the two relevant
illustrated companions, paper discussion and generated appendix were updated.
Literal text expectations in the active continuation and finishing-table checks
now name valid cages; their geometric predicates are unchanged. The document
models receive comments explaining the existing valid-cage contract.

Validation:

- 41 focused Python tests pass: document/dependency gates, instruction export,
  continuation conditions, skipped conditions and rule numbering.
- Glossary consistency, unused definitions and rule-form checks pass.
- Every active method's continuation text and rank/file symmetry match its
  checker table. The written operative clauses were compared with `c3ec22f`
  after the declared validity qualification, equivalent entry disjunction and
  cleanup of leftover wrapped piece-prefix spellings.
- The available document models have unchanged Python syntax trees; the added
  comments do not alter any predicate or continuation.
- All 16 illustrated games and 139 White decisions still match the current
  controllers. Legal mates and the false-rule negative control pass.
- Finishing tables, rule numbers, PGN moves and source headers are unchanged.
- The 13-page rook quarter-board and 16-page Knight Push PDFs were regenerated,
  rendered and visually inspected. Layout bounds pass. Current manuscript
  source compiles; the saved paper PDF is explicitly identified as older.

No fresh all-game graph search or move-length measurement was needed: the
runtime and permitted moves are unchanged. This refinement does not itself
establish human usability or satisfy the independent publication-review gate.

The focused tests can be repeated with:

```text
python tools/doc_gates.py
python -m unittest tests.test_doc_gates tests.test_instruction_litmus tests.test_continuation_conditions tests.test_skipped_conditions tests.test_rule_labels -q
python tools/checks/rule_form_check.py
python tools/checks/unused_definition_check.py
```

For example replay, build the library under WSL in `target/wsl-tests`, link
`tools/checks/illustrated_game_moves.rs`, and run
`tools/checks/illustrated_guides_check.py` against that matching executable.
Native Windows executable validation is not claimed; security settings were
preserved.
