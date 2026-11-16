# Frozen KQK methods: major-issue review

Reviewed candidate: `28e00fcfba14cf580e6362239dd49d784400f149`.
Runtime source identity: `37070183f472de43`.
Reviewed completion/freeze commit: `eeee78c38ffd8df542abe7d3ae5a4246b5c8e9fa`.
Reviewer: Codex, 2026-11-16; code-aware development review.
Scope: KQK half-board, KQK quarter-board and KQK Knight Push, at Daniel's
explicit request; clear fixes authorized, then retain the frozen status.

## FQ1 — the documented harness skipped existing tests: fixed

`tests/evidence_harness.py` explicitly selected four Python test files: only
45 of the 117 current tests. It omitted all 11 newly added half-board
model tests, alongside continuation, repetition, terminal-permission and
other controls. The tests existed, but the standard verification command
did not run them.

Fixed in `24ee772`: discover the complete `test_*.py` suite. All 117 tests
pass. No Rust controller or playing instruction changed. The independent
chess replays and live model comparisons remain separate verification layers.

## Result

No further major defect found in the reviewed code, instructions, exchanges
or companion additions. All three methods remain frozen; no playing-rule
decision is needed.

Fresh independent whole-graph replay mates from all 144,508 legal starts for
each method. Maximum White moves remain **26 / 30 / 30**. All three document
models agree with the controllers, all 65 focused Rust tests pass, all 15
selected live checks pass, and all 41 illustrated games replay legally with
correct rules and complete coverage. The frozen instructions/controllers
and shared chess/geometry helpers match the original freeze commit.

The [permanent review record](../../decisions/frozen-kqk-review-2026-11-16.md)
and its evidence manifest contain commands, exact sources, checker identities,
receipts and coverage limits. The complete seven-method wrapper was not
rerun: its changed Python command and all three in-scope graph replays were
run. Rust execution used Ubuntu/WSL, not native Windows. This is not an
isolated instruction-first review, publication clearance or a usability study.

Earlier review/feedback files remain intact because the concurrent article
review is a separate task. No instruction changes or pending tasks from this
review depend on this exchange folder.
