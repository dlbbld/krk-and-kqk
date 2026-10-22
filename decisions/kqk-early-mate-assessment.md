# Early mates in knight approach and quarter-board

Assessment requested by Daniel, 2026-10-23. No playing changes are adopted.
Production source: `6219c9fd8f8fa62a4c43354794a1ece93eca425b`, runtime
`320ea51b7eb3f581`. The audit ran from committed checker/source tree
`251e60f10a731f067258efb047ece4d2219625ea`, with the same runtime identity.

## Finding: the difference is real

Knight approach permits no mate under its preparatory rules on reached play.
Every mating choice is either the explicit Z1 startup shortcut or M2's
designated mating move. Quarter-board also permits mates under A1, all of
which produce a four-square cage.

| Controller | Reached states | White choices scanned | Z1 mating choices | A1 mating choices | M2 mating choices |
| --- | --- | --- | --- | --- | --- |
| Knight approach | 193,772 | 520,816 | 784 | 0 | 16 |
| Quarter-board | 293,144 | 638,616 | 784 | 200 | 56 |

Counts refer to a distinct White choice in a position-and-method state,
not distinct starting positions or full game lines. No other selecting rule
mates. The explicit Z1 shortcut is not an unexpected early termination.

## The four-square exclusion has a concrete effect

With White Kc6/Qc7 against Black Ka8, White to move:

`k7/2Q5/2K5/8/8/8/8/8 w - - 0 1`

Knight approach enters cage building because the existing six-square cage
is forbidden. Qb7# is legal, is guarded, and creates a geometric four-square
cage; it meets C1's other move conditions. The four-square exclusion rejects
it. C1 instead permits Qd7, Qe7, Qf7, Qg7 or Qh7. This isolates the exclusion's
role without changing a controller or adopting an experimental variant.

The difference also appears from the same legal starting position in both
methods, with White Kc6/Qb2 against Ka8:

`k7/8/2K5/8/8/8/1Q6/8 w - - 0 1`

- Quarter-board selects A1 Qb7#, creating a four-square cage.
- Knight approach selects K3 Qb5, establishing the final cage before its
  king approach and designated mate.

The exclusion is local to the preparatory instructions that state it.
M2 does not exclude four-square cages. Eight of knight approach's 16 M2
mating choices leave such a cage; the other eight leave no geometric cage
because Black shares the queen's rank or file. Thus a blanket assertion
that every mate creates a four-square cage would be false. Cage preservation
and the other movement requirements also matter for excluding early mates.

**DEEP RED — INSTRUCTION/CONTINUATION MISMATCH (existing A1 issue).**
Quarter-board A1's explicit mate-or-Black-reply ending is still pending as
already recorded. Its code allows these mating choices, while the current
written continuation still asks for a Black reply. This assessment neither
silently supplies that ending nor changes either method's permitted moves.

## A1 wording resolved on 2026-10-23

Daniel subsequently requested the explicit mate-or-continue ending in the
written quarter-board instructions. A1 now says: "Then if this move produces
mate, we are finished. Otherwise, after any Black move, proceed to phase
three." This resolves the A1 continuation mismatch identified above. Its
permitted choices and the production controller are unchanged; the retained
measurement remains an assessment of the source and wording named at the
time of the run. The cross-method early-mate policy question remains open.

## Knight approach Z2 adopted on 2026-10-23

Daniel subsequently adopted Z2 after Z1 at startup: with Black in a corner,
the queen at knight distance and our king guarding the inward diagonal
square, move the queen there to mate. Only six-square cages remain forbidden.
This supersedes the former four-square exclusion assessed above. The original
receipt still describes the earlier source; it is not a measurement of Z2.
The current method does not add a general mate override or a terminal
exception to C1. Quarter-board's explicit A1 ending remains distinct.

## Verification and exact artifacts

The reusable [terminal-choice auditor](../tools/checks/kqk_terminal_choices_check.py)
was committed at `251e60f` before the run. Its LF SHA-256 is
`2ae1ae8902f631ad72b414b11e202cd138e25411abe7abf53d4c79603925f269`.
It checks binary/source identity and committed dependencies, scans every
White choice in both complete graphs, and uses geometric queen attacks to
identify every possible checking move. Kings are never adjacent after an
allowed White move, so only the queen can give check.

All 36,968 knight approach and 58,016 quarter-board checking choices are
independently replayed with python-chess 1.11.2. Every legal Black reply is
compared with the graph. Every terminal choice is independently verified as
checkmate. The exact graph payloads also match the current-source receipts
in `decisions/evidence/kqk-forbidden-cages-and-target-distance/`.

The [filter controls](../tests/test_kqk_terminal_choices.py), committed at
`59cd2de7745226981c47073afaea7d6d8e01be9e`, pass: the attack filter agrees
with python-chess on all 64 x 63 x 62 distinct placements, and mating moves
with a four-square cage or no geometric cage are distinguished correctly.

The retained [result](evidence/kqk-early-mate-assessment/result.json) has LF
SHA-256 `fd5563f4f146776ac0b64131d2cf2141d60dba7af1391f14ebd13680faba77ab`.
It includes source/binary hashes, graph hashes, counts, method memories and
the concrete witnesses. Local attributes retain LF bytes. Reproduce with a
release build of the recorded tree and the auditor's `--output` option to
a new path. This is an implementation audit and independent legality check,
not a fresh blinded review or a human usability result.
