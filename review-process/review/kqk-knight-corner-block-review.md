# Review: excluding the knight-corner block from cages

Reviewed commit: `3703d0320ff350c71ce95837a4fdf1dc0c86a17c`.
Runtime source identity: `9e0f48f0949b9428` (recomputed from committed source).
Codex, 2026-10-25. Review only; no adopted instructions or controller changed.

## KC1 - P1: quarter-board startup loses its defined table selector

The new definition correctly says that a block with the queen a knight's
move from its corner is not a cage. However,
`docs/methods/kqk-quarter-board-method.md:54` defines finishing squares only
"For a one-line cage", and the table-selection instruction at line 64
requires a rank or file cage. ZB1 and ZB2 still require identifying "the
cage lock square" before making a move (lines 145 and 150).

Concrete legal start: White Ka1/Qc7, Black Ka8, White to move
(`k7/2Q5/8/8/8/8/8/K7 w - - 0 1`). Phase zero A does not apply; phase zero B
does. The a8-c7 block is now expressly not a cage, so it has no rank-cage
classification under the written definitions. The player cannot select
the rank-table lock d7 from the stated table-selection rule. The controller
still supplies Qd7. Previously this particular start had a one-line cage
that was separately forbidden; the change removes that basis for lookup.
Cases where our king prevents a geometric cage already had a related scope
problem; the new definition makes it apply to every phase-zero-B start.

**Method correction proposed!!!!!!** Add a short, explicit table-selection
instruction scoped to quarter-board phase zero B, covering positions before
a cage exists. Use Black's corner and the queen's initial rank/file
orientation: the adjacent rank selects the rank table (Qc7/Ka8 -> d7),
and the adjacent file selects the file table (Qb6/Ka8 -> b5). Explain that
ZB3's "other" lock uses the other table for the remembered corner.
Keep the shared definition of cage lock square unchanged outside this
startup use. This repairs the written lookup, not the controller's moves.
Daniel's explicit agreement is required before adopting this additional
playing instruction. Nothing is implemented by this review.

## KC2 - P2: correct the baseline source identity in the evidence record

`decisions/kqk-knight-corner-block.md:45` identifies build
`041c1462a97adcf7` as the source of commit `18be36b`. Recomputing the runtime
digest using the repository's SOURCE_FILES order and LF normalization gives:

| Commit | Runtime source identity |
| --- | --- |
| `7c669d7` | `041c1462a97adcf7` |
| `18be36b` | `5f72c4c0a7730089` |
| `1f93b50` | `5f72c4c0a7730089` |
| `3703d03` | `9e0f48f0949b9428` |

The after identity matches. The six KQK source files are byte-identical
between `7c669d7` and `18be36b`, so this does not demonstrate changed queen
play. Correct the baseline attribution to the actual retained source/build
used, and name the committed after source. Do not relabel or regenerate
historical results to conceal the mismatch. No new exhaustive run is needed
merely to correct this attribution.

## KC3 - P2: the recorded checker diagnosis points to the wrong repair

`TASKS.md:27` says two controls fail and specifically says the old-FR4
control now equals the current wording. That is false. The old-FR4 injection
changes the document, and its missing continuation is detected. The rook
FF4 body-symmetry control also detects its injected error.

The queen body-symmetry control at
`tools/checks/explicit_continuations_check.py:889` still expects `FR5/FF5`.
The renumbered straight check is `FR4/FF4`; that is exactly the asymmetry the
checker detects. Looking for the old pair returns false, which also makes
the aggregate `old_fr4_control.passed` false. These are two failing result
fields caused by one stale assertion, not proof that the old-FR4 injection
is broken. Reproduced on current text, `18be36b` and `55bb4d3`; the queen
control expects the correct pair on the parent of `55bb4d3`.

Correct the task and the diagnosis at the end of the decision record.
The maintenance repair should update this assertion to the current pair,
retain the real mutations, and verify they still detect their errors.
No checker or production code was modified here.

## Checks and limits

- Inspected all changed method text, controllers, tests, implementation
  description, exit-state predicates and the three committed comparison
  receipts. The graph-comparison checker has the recorded LF SHA-256
  `4deb4b48916b3c12c7d2d460b8b8f7e0fb5b0c2bc0c2a63cfa974fd1ed78c6fa`.
- Independently checked all 196 nondegenerate queen-corner blocks: exactly
  eight have six squares, and these are exactly the knight-move placements.
  This supports replacing the separate exclusion with the new definition.
- All five current methods pass continuation-text matching, continuation
  symmetry and whole-rule rank/file symmetry checks.
- Under Ubuntu/WSL: 35 knight-approach instruction tests, eight quarter-board
  phase tests, eleven quarter-board reduction tests and the changed
  quarter-board unit test pass (55 total). This is Linux/WSL validation.
- Document dependency/link gates and whitespace checks pass.
- No new full graph export, mating-bound measurement or full-suite run was
  performed. The comparison receipts report identity but do not contain the
  raw graphs; this review does not claim independent replay of those graphs.

No controller move-generation defect found in this change. KC1 is a written
instruction gap that graph identity cannot detect. KC2 and KC3 concern the
accuracy of the accompanying records and maintenance instructions.
