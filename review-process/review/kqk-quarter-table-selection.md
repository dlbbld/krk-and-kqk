# KQK quarter-board: selecting the finishing row before the final cage

Reviewed commit: `734565a`; runtime source identity: `4dcfaaa6a4cb8464`.
Codex, 2026-10-22. Requested analysis, no method change adopted.

## QT1 — A selection instruction is missing

The table introduction matches an already-final queen square, whereas L1-L3
need targets before the final cage exists. The current text does not state
the orientation-based row selection implemented by all three controllers.
Earlier feedback understated this as a readability issue. Gemini explicitly
inferred the selection and called the omission minor; Grok described its
inferred rule without flagging the missing instruction. Their matching
results validate the implemented reading, not completeness of that text.

## QT2 — Correct the example without dismissing the gap

Kc6/Qb7 against Kf8 has cage corner h8, intended rank lock e7. A fresh scan
selects A1 Qd7 before phase four. Qb5 is a legal chess move and does not
establish a final cage, but cannot be described as an explicitly permitted
L1 move merely because L1's target lacks a complete definition.
The frozen Grok selector confirms A1; independent python-chess confirms
legality and all five replies after Qb5. No production changes were needed.

## QT3 — Proposal pending agreement

For phase four use the current cage's corner, then choose the row whose lock
is on the queen's rank for one interior rank, or on its file for one interior
file. Apply that row's targets to L1-L3. This is an additional explicit
instruction pending Daniel's agreement. Permanent findings are extracted into
the independent quarter-board review record; TASKS retains the unresolved work.
