# Stage two: bounded preparation checks

Reviewed source and checker commit: `0c7996b5d113f0248e91cf667564a9b560b190e4`.
Runtime source identity: `fec095d1e64333dd`.
Reviewer: Codex, 2026-10-31; code-aware development preparation.
No independent instruction-first AI review was started.

Later status: H1–H5 are complete. The [stage-three report](stage-three.md)
records the exhaustive checks and the initial wording finding C1, now closed
in the [closure report](stage-three-closure.md).
This file retains the stage-two snapshot.

## Result

Stage two passed across all six methods and the optional KRK half-board
optimization. No new playing defect or document/controller mismatch was
found in the bounded checks. Production source and playing instructions
were unchanged. Stage-one findings H1–H5 remain open in `TASKS.md`.

| Method or variant | Complete selected paths reaching mate | Position visits checked |
| --- | ---: | ---: |
| KRK half-board core | 336 | 2,792 |
| KRK quarter-board | 302 | 4,921 |
| KQK half-board | 352 | 2,380 |
| KQK quarter-board | 355 | 2,915 |
| KQK Knight Follow | 352 | 2,839 |
| KQK Knight Push | 363 | 2,862 |
| KRK half-board optional optimization | 300 | 2,355 |
| Total | 2,360 | 21,064 |

These are visits, not unique states. The paths include all 64 saved example
games and 2,296 generated walks from explicit boundary roots and seeded
pseudorandom roots, using all eight board transformations. All applicable
public rules were visited. Rule coverage does not exhaust their conditions.

## Depth of checking

- All 28,321 permitted White choices at visited positions were checked with
  python-chess for legality, stalemate, immediate piece capture and terminal
  correctness. This enumerated 61,088 local Black replies.
- 13,537 visits were paired with the retained document models for KRK
  quarter-board, KQK quarter-board, Knight Follow and Knight Push. Rule labels
  and complete White move sets agreed while each model retained its own memory
  along selected paths. The half-board methods use instruction regressions and
  local safety checks in this run, without full document-model pairing.
- Every immediate Black reply to sampled king-target steps was separately
  checked: 783 KRK branches required the compulsory rook step and 80 KQK
  branches required the compulsory queen step. The complete restoration move
  sets agreed with the respective document models.
- 2,009 root symmetry comparisons passed. Selected complete paths reached
  mate without a third occurrence on either turn or a fifty-move claim.
- All 115 focused Rust regression tests passed across eight integration-test
  targets. Ten full-domain tests were deliberately excluded. The bounded
  explicit KRK mating-task test covered its 432 eligible entries.
- Three false rule/move/inventory controls were rejected by the pairing
  comparator. Document links and the exchange-dependency gate also pass.

Cases include tied choices, axis selection, preparation, direct continuations,
maximum shrink, edge inversions, support/waiting boundaries and final-cage
entry. Specific recent changes are checked: KQK quarter-board's king-target
step, compulsory queen restoration, edge-opposition exclusion and diagonal
priority; Knight Push's one-line transition into phase four; and Knight
Follow's one-shot maximum shrink and phase-three continuations.

## Evidence and limits

The permanent [record](../../decisions/method-stage-two-preparation-2026-10-31.md)
contains reproduction commands and scope details. Its
[JSON receipt](../../decisions/evidence/method-stage-two-preparation-2026-10-31.json)
and [regression log](../../decisions/evidence/method-stage-two-preparation-2026-10-31.rust.log)
retain the exact command, seed, roots, coverage and hashes. All 110 recorded
input snapshots were compared with the retained measured commit at recording
time, and its runtime source identity was reconstructed and matched.

The reusable checker and probe are `tools/checks/method_spot_check.py` and
`tools/checks/method_spot_probe.rs`; neither constructs complete graphs or
changes production rules. The models are existing code-aware development
models, not freshly blinded independent AI derivations.

This stage validates Linux/WSL execution. Native Windows execution was not
validated, and Windows Smart App Control was preserved. A concurrent unrelated
`README.md` edit was left untouched and excluded from these commits.

No complete graph, all-start mating bound or universal history proof was
computed in this stage. Stage three remains pending, followed later by the
required isolated independent AI review. No publication-readiness or practical
usability claim follows. The stage-one report and the feedback folder are
retained; this adds the requested preparation results without closing the
unresolved cleanup exchange.
