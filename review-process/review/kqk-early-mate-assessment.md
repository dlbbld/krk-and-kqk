# KQK early-mate assessment

Reviewed commit: `59cd2de7745226981c47073afaea7d6d8e01be9e`.
Runtime source identity: `320ea51b7eb3f581`.
Codex, 2026-10-23. Production controllers are unchanged from `6219c9f`.

## EM1 — Knight approach excludes preparatory mates

All 193,772 reached states and 520,816 White choices were scanned. Mates
occur only under explicit Z1 (784 state-and-choice cases) or M2 (16 cases).
The auditor independently replayed all 36,968 checking choices and compared
all legal Black replies with python-chess. No preparatory rule mates.

The four-square exclusion has a concrete effect: Kc6/Qc7 against Ka8 would
allow guarded, legal Qb7# under C1's other conditions, but that move creates
a forbidden four-square cage. C1 instead allows Qd7 through Qh7.

## EM2 — Quarter-board has additional A1 mates

All 293,144 states and 638,616 choices were scanned; all 58,016 checking
choices were independently replayed. Mates occur under Z1 (784), A1 (200)
and M2 (56), and nowhere else. Every A1 mate creates a four-square cage.
Kc6/Qb2 against Ka8 selects A1 Qb7# here, while knight approach selects
K3 Qb5 from the same placement. This is a real difference in permitted play.

## EM3 — Exclusions are local; A1 wording remains unresolved

Knight approach M2 may itself create a four-square cage: eight of its 16
mating choices do so. The other eight leave no geometric cage because
Black shares the queen's rank/file. Do not generalize the exclusion into
a global ban, or claim every mate forms a four-square cage.

**DEEP RED — INSTRUCTION/CONTINUATION MISMATCH (existing A1 issue).**
A1's candidate conditions allow those mates while its current continuation
still asks for a Black reply. The earlier explicit terminal-ending proposal
remains pending. No ending, new exclusion or method alignment was adopted
during this check. Winning play and complete instruction compliance remain
separate conclusions.

## EM4 — Reproducibility and controls

The auditor was committed at `251e60f` before its result was recorded. Its
source/dependency and binary identities were verified. Graph payloads match
the retained current-source receipts exactly. Both new controls pass,
including the queen-attack filter versus python-chess on all 249,984 distinct
placements, so checking candidates cannot be missed by that filter.

The permanent finding, exact hashes, controls, full result and witnesses are
in `decisions/kqk-early-mate-assessment.md` and its evidence directory. TASKS
retains the finishing-policy question. This is an implementation audit,
not a new instruction-only AI review or a finding about human usability.
