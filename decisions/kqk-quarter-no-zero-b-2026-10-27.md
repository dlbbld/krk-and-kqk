# KQK quarter-board: phase zero B removed

Development change, 2026-10-27, on `further-ai-review`, requested by Daniel.
Runtime source before: `d8fa4e24514017ba`; after: `bf34936d18c8d843`.

## Change

Phase zero B ("corner finish", ZB1–ZB5) is removed from the KQK
quarter-board method. Phase zero A (corner opposition, ZA1) remains.

Phase zero B was entered when Black's king was in a corner and the queen was
at knight distance. Without it, these starts go to phase one: with the queen
a knight's move from Black's corner there is no queen quarter cage, so B1
builds one. Example: Black Ka8, White Kd8 Qc7. B1 allows Qc1 to Qc6; after
1. Qc1 Kb8, A1 plays 2. Qc6.

The explanation of phase zero B is removed. The knight-square explanation now
says that these blocks occur only in starting positions, "where phase zero A
or phase one handles them".

## Controller and checks

`kqk::quarter` loses `Rule::ZB1`–`ZB5` (15 rules), the `ZB3 { corner }` and
`ZBMate` memories and their helper functions. Phase zero entry is corner
opposition only.

- Tests: `phase_zero_entries.rs` expects 376 quarter-board phase-zero starts
  instead of 832; `kqk_quarter_phases.rs` replaces the ZB tests by one that
  the knight-square starts use B1.
- `kqk_quarter_document_model.py` (written from the document) drops phase
  zero B. Its queen quarter cage now also applies the definition's exclusion
  of a queen a knight's move from the block's corner, which phase zero B had
  previously masked. Model and controller agree in all 293,424 states, with
  no gaps.
- Continuations, skipped conditions, exit states and terminal choices drop
  the ZB rules.

## Effect

| Measurement | Before | After |
| --- | ---: | ---: |
| Mating / legal starts | 144,508 / 144,508 | 144,508 / 144,508 |
| Position-and-memory states | 293,848 | 293,424 |
| Longest line, White moves | 37 | 37 |
| Mean longest line per start | 15.537492734 | 15.548398705 |

456 starts change, all longer: 16 by one move, 40 by two, 208 by three,
104 by four and 88 by five. Their longest line was at most 9 White moves and
is now at most 12. Example: Black Ka8, White Kg8 Qb6, from 6 to 11.

These are implementation checks, not independent reviews or human practice.
