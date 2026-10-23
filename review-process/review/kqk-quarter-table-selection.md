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

## QT4 — Geometry protects L1, but does not select L3's support

Follow-up snapshot `56519aa`, unchanged runtime `4dcfaaa6a4cb8464`.
Daniel is correct about L1: in Kc5/Qb7 against Kg8 only the intended e7
lock is reachable. In the a8 rank orientation, reaching the other lock b5
would require starting on b7 (illegal White-turn check against Ka8) or d7
(already final). The symmetric argument covers every orientation.

This does not resolve L3. Kd3/Qe7 against Kc8 enters phase four on a fresh
scan and has neither L1 nor L2 available. The intended support b6 gives
Kc4/Kd4. A diagnostic replacing only Grok's lock selection with both a8
locks adds Ke4 through the other row's support c7. This is a move-set
difference, not a demonstrated mating failure. The frozen selector and
production files remain unchanged. The proof and concrete witness have been
extracted into the permanent independent-review record.

## QT5 — Daniel's table split adopted

Approved follow-up to snapshot `36a7c43`; production runtime remains
`4dcfaaa6a4cb8464`. The method now gives separate four-row rank-cage and
file-cage tables. The introduction selects them from the current one-line
cage's interior rank or file, then selects the row by its corner. The old
already-final queen-square match and alternating-Black explanation are removed.
No controller or finishing square changes were needed.

The existing document model parses exactly the same eight configurations
before and after the edit. All six instruction-litmus tests pass, along with
the quarter-board continuation text check, document gates and whitespace
check. The adoption is extracted into the permanent independent-review record
and TASKS marks table selection complete; other readability proposals remain
pending.
