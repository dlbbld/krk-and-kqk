# Stage three: full preparation checks and H1–H5 completion

Reviewed runtime and initial checker commit: `d879824e8a677b20b07f0bba67819839a0dcb06e`.
Runtime source identity: `c3c95484962c1848`.
Checker repair: `d39f8cfa8aa3174048fead0346e2aa630300b638` (same runtime and method documents).
Reviewer: Codex, 2026-11-01; code-aware development preparation.
No independent instruction-first AI review has started.

Current status: Daniel explicitly approved the mate ending. The
[closure report](stage-three-closure.md) records its adoption and successful
follow-up checks. C1 is closed; all three technical preparation stages are
complete. The original findings and receipts below are retained.

## Initial verdict, before C1 adoption

H1–H5 are complete. All exhaustive controller/chess replays, document-model
comparisons and whole-graph history audits passed. Stage three is **not fully
cleared**: C1 below needs an explicit written mate ending, subject to Daniel's
agreement. The initial run also found an obsolete checker assumption, which
has been repaired and fully rerun successfully. No playing moves changed.

## Cleanup findings closed

| ID | Completed change at d879824 |
| --- | --- |
| H1 | Regenerated the Knight Push appendix; wording and excerpt digest match current Markdown. The declared older PDF was preserved. |
| H2 | Corrected the current packet heading to six methods; frozen packets preserved. |
| H3 | Distinguished current inventory checks from historical label-only migration checks; original pin preserved. |
| H4 | Put Knight Follow's CLI inventory in phase order; actual priorities unchanged. |
| H5 | Refreshed KQK quarter comments for the king step and compulsory restoration. |

The full surface check now passes without findings. Illustrated provenance
checks retain exact source-pair allowances for the non-playing edits and
continue rejecting unrelated changes and altered playing guards.

## C1 — explicit mate ending missing from KQK half-board waits

**Method correction proposed!!!!!!**

White **Kb3/Qf2**, Black **Ka1**, White to move: 2.R6 Wait prescribes **Qb2#**.
Its present ending says to continue with 2.R1 after Black's reply. The file
reflection, White Kc2/Qb6 against Ka1, produces Qb2# under 2.F6. Production
selection and independent python-chess checks confirm both witnesses.

The terminal auditor found 40 mating choices under each wait rule. The code
wins, but the written continuation does not explicitly cover that ending.
The proposed correction is:

> Then if this move produces mate, we are finished. Otherwise, after any Black
> move, continue with 2.R1.

Use 2.F1 for file play. This changes the written ending, not the permitted move
set. Daniel's explicit agreement has been requested and has not been received.
**Does Daniel agree to adopt this ending in 2.R6 and 2.F6?**

AGENTS.md requires explicit agreement before adopting an additional
continuation. Neither the instructions nor the terminal auditor's authorization
list has been changed to make this finding disappear. C1 is fully stated in
`TASKS.md` and the permanent record; it does not depend on this exchange file.

## Full technical coverage

- 137 Rust tests pass; the complete 80-test Python suite passes. Two additional
  graph-adapter controls pass after the checker repair. Formatting and Clippy
  with warnings treated as errors pass.
- All seven complete graph variants pass independent chess replay: every White
  choice, all legal Black replies, captures, terminal boards and all-successor
  longest-line values. All 2,800 sampled longest-line games replay to mate.
- Document-model comparisons pass for both quarter methods, Knight Follow and
  Knight Push. The half-board methods use the full chess, continuation,
  rule/geometry and boundary checks; no full document-model comparison for them
  is claimed in this run.
- Continuations, rule forms, definition usage, move-choice markers, finishing
  tables, Knight Push finishing/symmetry, optional KRK optimization, every phase
  exit and skipped-condition audit pass.
- All seven whole-graph board-history audits pass on both turns: no third
  occurrence along a permitted path. The bounds are below the fifty-move
  boundary under the stated initial clock assumption.
- All 64 saved examples and all 16 illustrated games pass current controller
  replay. Illustrated labels, coverage, original provenance and false-label
  rejection also pass. Document and exchange-dependency gates pass.

| Method or variant | Legal starts, all mating in chess replay | Maximum White moves |
| --- | ---: | ---: |
| KRK half-board core | 175,168 | 47 |
| KRK half-board optional optimization | 175,168 | 31 |
| KRK quarter-board | 175,168 | 36 |
| KQK Knight Follow | 144,508 | 33 |
| KQK half-board | 144,508 | 37 |
| KQK quarter-board | 144,508 | 30 |
| KQK Knight Push | 144,508 | 30 |

Totals: 1,103,536 method/start combinations, 1,649,800 continuation states and
11,778,496 reply or terminal edges. These controller/chess results do not
resolve C1's wording. Means, graph hashes and exact identities are in the
permanent record.

## Checker defect repaired

The L1 checker initially raised `KeyError: R5`: it reused an older fixed
rule-to-continuation dictionary. The repair follows actual graph successors
with the reusable `acyclic_board_history.graph_history` function. It keeps the
historical helper and its pins unchanged. New controls detect path-local
repetitions even with the new labels and accept disconnected occurrences.
The repaired full L1 replay, universal bounds, final-cage example and both-turn
history check pass. Its nine input snapshots match its committed checker tree.

The original live run reports 31/33 passing checks. With the repaired L1 audit,
32/33 are cleared; the remaining terminal audit exposes C1. The terminal audit
passes for Knight Follow and Knight Push before reaching that finding; its
unchanged quarter-board component was separately run and passed as well.
Original failure receipts are preserved, not rewritten into a passing run.

## Evidence and limits

The [permanent record](../../decisions/method-stage-three-preparation-2026-11-01.md)
links [combined results](../../decisions/evidence/method-stage-three-preparation-2026-11-01/results.json),
[both witnesses](../../decisions/evidence/method-stage-three-preparation-2026-11-01/wait-mate-wording.json)
and the [73-file audit archive](../../decisions/evidence/method-stage-three-preparation-2026-11-01/checks.zip).
All 441 initial input snapshots were compared with the retained commit and the
runtime identity reconstructed. The checker-only repair changes no runtime or
method text. Build/execution validation is Ubuntu/WSL; native Windows Rust
execution was not validated. Windows security settings are unchanged.

The unrelated README working edit is untouched and excluded. The other side's
feedback folder and earlier preparation reports are retained. No independent
AI review, release, submission, deposit or publication-readiness announcement
was initiated. Practical usability remains untested. C1 requires the author's
decision, then the affected terminal/text checks and a retained result before
stage three can be cleared.
