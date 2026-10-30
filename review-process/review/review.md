# Knight Push: review of Claude Code's five-phase implementation

Reviewed Claude candidate: `94dcd24`, including `02de375`, `a01899d` and
`bfe68ba`. Approved count definitions: `bdd5f1a`.
Runtime source identity: `f1a5913ddc765f01`; exact playing sources retained
at `a01899ddf1a62bdbaba5b21213148afeb3f63fb0`.
Audit source snapshot: `2617f2f3fd11bdec124576b1bb2d8a3b48fad4d6`.
Reviewer: Codex, 2026-10-30, code-aware development review. This is not a
blinded instruction-first AI review or publication-readiness approval.

## Verdict

The five-phase implementation follows the adopted instructions and passes
the checks below. I found no playing-rule defect and propose no method
correction. The new phase four resolves the reported one-line-cage concern:
phase three is never played with a queen one-line quarter cage, including
every reached inversion state.

The remaining findings concern stale documentation/evidence pointers and
target highlighting. They do not invalidate the measured mating result.
Daniel's approved rank/file-count definitions have been added to the method,
glossary, inventory and generated manuscript appendix. They include both
boundary lines and preserve every playing move.

## NP1 — P2: Make the status and rule references describe the implemented method

Affected text:

- `decisions/kqk-knight-push-phase-four-specification-2026-10-30.md:3` still
  starts with **not adopted**, although its following paragraph says the two
  stages were implemented. Its change-4 section still calls D5 open and uses
  the pre-swap meanings of 3.R1/3.R2 without clearly labelling that section
  historical. Its problem section also describes the old method in the
  present tense.
- `docs/implementation.md:34` still ends Knight Push's rule list with
  `4.1–4.2`. The current list needs `4.1–4.4, 5.1–5.2`.
- `TASKS.md:41–42` attributes the direction-specific one-line construction
  to 3.R1/3.F1 and the possible opposite orientation to 3.R2/3.F2. Following
  the swap, those statements belong to 3.R2/3.F2 and 3.R1/3.F1 respectively.
  The method explanation and production code already have the correct roles.

Update the current status, and explicitly label retained old-rule discussion
as intermediate history. These are documentation corrections, not additional
playing requirements. The task is restated outside this disposable exchange.

## NP2 — P2: Point current verification claims at current retained evidence

`docs/methods/kqk-knight-push-method.md:428` points only to the 2026-10-28
four-phase audit and distinguishes later representation/editorial changes.
The new phase four and rule-priority swap change permitted play. An older
four-phase receipt therefore does not verify the current instructions merely
because the maximum remains 30.

This review independently corroborates the final-stage numbers and now retains
their source/checker/graph identities in the
[five-phase audit record](../../decisions/knight-push-phase-four-review-2026-10-30.md).
Use that current record in the method's explanation and final-candidate
manifest. Keep the older audit as historical evidence.

The specification also reports intermediate step-one figures. This review
inspected that implementation diff but did not reconstruct and measure the
intermediate build. Retain its original receipt or distinguish reported
intermediate figures from the final results reverified here. Do not silently
attribute either result to another checker identity. The paper's older-PDF
disclaimer also needs the actual PDF input snapshot when its reading copy is
next refreshed; compiling the current TeX is not exporting that saved PDF.

## NP3 — P3: Show the support target in the new phase-four diagrams

The new games are useful: they show why the queen cannot immediately reach
its lock, the following move, and the king's temporary departure from its
support square. Their moves and rule labels pass controller replay.

However, `tools/build_illustrated_guides.py:148` only implements Knight Push's
waiting-target branch in `marked_target`. For 4.3, 4.4 and 5.1 it returns no
target. In Game 3, move 3, the prose sends our king towards **b6**, but that
destination is unmarked; the same omission appears in the reflected game.
This falls short of the guide's useful convention of showing the selected
king approach/waiting target.

As a presentation improvement, mark the support mating square selected by
the current one-line cage's table row for 4.3/4.4, and consistently for 5.1.
Do not mark the queen's lock square as the king's destination. Rebuild the
SVG/PDF and check the selected row; no playing rule changes.

## What was checked

| Check | Result |
| --- | --- |
| Legal starts universally mating | 144,508 / 144,508 |
| Maximum / mean longest permitted line | 30 / 13.021673540565228 White moves |
| Position-and-method states | 293,968 |
| Paired document-model states | 302,248; zero gaps or move-set mismatches |
| Independent chess replay | Complete legal moves/replies, successors, mates and universal lengths pass |
| Written continuations | 2,006,704 edges checked; zero gaps |
| Inverted-condition controls | All 1,620,936 conditional edges detected |
| Phase exits and skipped-condition checks | Pass |
| Board-history checks | No third occurrence on any path, on either turn |
| All eight board symmetries | 2,351,744 state comparisons pass |
| Finishing detector | Agrees with the eight-row definition at all 144,508 roots |
| Phase-three states with a one-line cage | 0 / 78,536 |
| Inversion states with a one-line cage | 0 / 4,672 |
| Single-move markers | Exactly 3.R2, 3.R3, 3.F2, 3.F3, 4.1, 4.2, 5.2 |
| Rust instruction / CLI tests | 28 / 2 pass under Ubuntu/WSL |
| Knight Push complete example games | All 11 PGNs replay through the stateful graph |
| Illustrated games across the three guides | All 16 games / 139 White decisions pass; false-label control rejected |
| Documents | Links/dependency gate, glossary, rule forms and unused-definition checks pass |
| Rendering and manuscript | New 16-page companion inspected; layout bounds pass; current TeX compiles |

Phase four selects a move at 17,128 graph states. Of the legal starts,
128,964 have some permitted path through it, and 18,976 visit it on every
permitted path. These are graph-reachability counts, not frequencies of
human play. The eight finishing-table rows and fixed mating destinations
remain unchanged; no wider-lock variation was adopted.

The main implementation points were also inspected directly: 1.1's branch
is resolved after Black's reply; 1.2 retains its previous continuation;
initial one-line positions still test phase two when applicable; 3.R1/3.F1
test final-cage status at the stated after-White point; 3.R2/3.F2 use their
after-Black continuation; and phase four uses the quarter-board phase-four
move function with Knight Push's own state and public rule labels. Its
candidate sets agree with the separately expressed Knight Push model.

## Evidence, cleanup and limits

Permanent receipts and reproduction instructions are in the audit record
linked above; open follow-ups are stated in full in TASKS.md. The two old
exchange folders were cleared at Daniel's explicit request after extracting
lasting work. Their inventory and retained Git snapshot are recorded in the
[cleanup decision](../../decisions/review-exchange-cleanup-2026-10-30.md).
The feedback folder is empty apart from its placeholder, ready for a reply
addressing NP1–NP3.

Only the affected Knight Push graph was remeasured. The illustrated replay
also checks the unchanged rook examples, but this is not a fresh exhaustive
audit of all other methods. No intermediate-step benchmark, new isolated AI
reading, human trial or broad literature review was performed. Practical
usability remains untested. The two qualifying independent reviews and the
other final-candidate publication requirements remain outstanding.
