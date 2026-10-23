# KRK half-board litmus: local Grok first-stage intake

2026-10-18. Reviewed repository commit
`5d966404f62d59c011c8a98dfc83821b24d8c27e`, runtime source identity
`85c2b8f9c8206ca2` (derived from committed source; no new production build).
This is a separate first-stage submission from the Gemini submissions.

## Frozen submission and access

Daniel supplied `reading.md`, `access.md` and `krk_half.py` from
`C:/temp/grok`, plus a short report transcribed in the evidence directory.
The access record reports Grok 4.7, provider xAI, Python 3.12.10 and
python-chess 1.11.2. It says that only the initial prompt and instruction
packet were read, without author implementation, tests, results or reviews,
and that no clarification was received. Model identity and access scope are
self-reported; a complete conversation and tool-access transcript were not
supplied. No coordinator findings or project code were sent to Grok during
this intake.

The originals, available packet inputs and measurement request were frozen in
commit `1dfed8a`. The
[receipt](evidence/instruction-litmus/2026-10-18-grok-local-krk-half/receipt.json)
records exact paths, byte counts, raw and LF-normalised SHA-256 hashes and
line endings. Every retained artifact/input Git blob was checked against its
raw receipt hash before committing. The submitted source is 50,816 bytes,
with raw SHA-256
`0f22265a231f98a4bf81bfa320d15e921f8d97ff9014bf7e98de66c31874f0a7`.
Local Git attributes preserve original bytes.

Both available input hashes match the exported coordinator manifest, whose
source commit is `980a4b318cbd5b9d150644f94623d0ef1b6efd78`. This verifies the
packet available at the reported paths, not independently what was accessed.

## G1: reproduced first-stage claims

The unchanged submitted `--self-check` ran successfully under Python 3.12.10
and python-chess 1.11.2. The
[coordinator output](evidence/instruction-litmus/2026-10-18-grok-local-krk-half/coordinator-check.json)
retains the exact command, full stdout, summary and selected probes.

| Check | Reproduced result |
| --- | --- |
| Legal White-to-move KRK positions | 175,168 |
| Initial selection with no candidate | 0 |
| Phase-one gaps in its uncaged, non-corner cohort | 0 |
| Rank/file cage states without a move from the corresponding first rule | 0 |
| Rank-cage states without a move when resuming at FR3 | 0 |
| Missing target when FR5 or later was selected in the rank-cage cohort | 0 |
| Q1 legal roots / mating leaves | 28 / 28 |
| Q2 legal roots / mating leaves | 28 / 28 |
| Corner-tree illegal continuation, nonmate or intermediate stalemate | 0 |

The rank-rule histogram is FR1 28,000; FR2 3,360; FR3 4,704; FR4 504;
FR5 13,104; FR6 504. Its total is 50,176 rank-cage positions.

A separate coordinator replay of the reported position Kf8/Ra7 against Kh8
checks every move against python-chess legality and obtains
`1. Ra6 Kh7 2. Rb6 Kh8 3. Rh6#`. Each Black reply is unique.

Selected candidate probes also retain:

- Ke6/Rd4 against Kg8: B1 supplies both Rd7 (rank depth one) and Rf4
  (file depth two).
- Ka1/Rd2 against Ke4: initial S3 supplies FR2 Ra2 for rank play and
  FF5 Kb2 for file play, preserving unequal-depth cage choices.
- Ke3/Ra4 against Ke5: FR4 Ra5+ stores `rank:FR3` for the next White turn.

These observations reproduce the bounded claims. They do not establish
full multi-turn faithfulness or universal mate. Further claims in the reading,
such as all B1 replies preserving a cage and the complete characterization
of manually requested invalid rank/file states, were not separately reproduced
by this intake's checker.

## G2: an explicit continuation interpretation remains visible

Grok interprets resuming at B1 as rechecking phase one's entry condition. If
a cage exists then, `drive` skips to phase two. The probe Kb2/Rd4 against Kf8
with an explicitly supplied `b1` state demonstrates this: the selector gives
S3 moves FR1 Rd7 and FF1 Re4 instead of running B1.

The written B2–B4 continuations say to continue with B1. Daniel's standing
instruction is that reading guidance must not introduce general playing checks
or automatic phase exits. The extra check is therefore an interpretation to
retain and audit, not a proposed rule to adopt. A manually supplied state is
not evidence that this difference is reachable from a legal initial state.
The historical author-controller check in
[explicit continuations](explicit-continuations.md) found no KRK half-board
exit gap, but that is not a new reachability measurement of Grok's selector.
No instruction or production-controller change is warranted by this probe.

Unlike Gemini's default reading, Grok uses capture safety for B1 and attack
safety only where individual rules specify it. Its initial cage skip, free
S3 selection, stored direction and nonmating-check continuation are explicit
in the source. The reading describes competing interpretations and player
checks and memory, including the already-occupied target case. This is useful
evidence of interpretation, not proof of human usability.

## G3: next independent stage

Full defences outside the corner sequences were not traversed. Repetition on
actual board history and the fifty-move limit were not checked. No universal
success count, all-start maximum or mean longest-line length is available.

Give Grok only the retained
[measurement request](evidence/instruction-litmus/2026-10-18-grok-local-krk-half/02-measure.md)
next, using its frozen first-stage selector and interpretation. Preserve all
White choices, legal Black replies, required remembered state and failures.
Freeze its measurement report, harness and raw output before sharing author
code or this coordinator assessment. Any revision is a separately identified
run. These first-stage checks do not satisfy the publication gate.

The bounded checker was committed with the frozen artifacts in `1dfed8a`.
Its LF-normalised SHA-256 at recording is
`ba9172c232db7ec62d9930d94b9de1378af6ede53199aa0f84d399c10c1fc4cd`.
The checked source hash is unchanged before and after execution.
Reproduce with:

```text
python -B tools/checks/krk_half_grok_intake.py --source decisions/evidence/instruction-litmus/2026-10-18-grok-local-krk-half/stage-one/krk_half.py --output target/grok-local-krk-half-intake.json
```

## G4: full measurement received and reproduced

Later on 2026-10-18 Daniel supplied Grok's `measure.py` and `measurement.md`.
The preceding sections describe the initial intake; the pending measurement
status is superseded by this section. Both new files and their receipt were
frozen in commit `d073dd4` before the coordinator rerun. The exact first-stage
selector and reading still match their Git blobs from `1dfed8a`, as do the
copies in the reviewer's workspace.

| Measurement artifact | Raw SHA-256 |
| --- | --- |
| `measure.py` (CRLF, 58,036 bytes) | `712a326576ab26586b77910d6137c089891b3f395d5142e75abd29521b52c8e5` |
| `measurement.md` (LF, 6,854 bytes) | `85e12745c1c885bde1a74e14cd3564dbdafdb1eff87656fd0ca4e1b92f506f7f` |

The [original measurement](evidence/instruction-litmus/2026-10-18-grok-local-krk-half/measurement-submission/measurement.md),
[harness](evidence/instruction-litmus/2026-10-18-grok-local-krk-half/measurement-submission/measure.py)
and [receipt](evidence/instruction-litmus/2026-10-18-grok-local-krk-half/measurement-submission/receipt.json)
remain unchanged. A separate raw console transcript from Grok's original
execution was not supplied. Its report says no author code or result was
consulted; no updated full access transcript was supplied to independently
establish that scope. The coordinator rerun's raw console output is retained
and must not be attributed to Grok's original execution.

The rerun imports the retained selector and harness unchanged and calls the
counting, expansion, analysis and repetition functions. It does not call the
harness's file-writing `main`, which uses absolute paths and would overwrite
the original report. The input hashes are checked against `FROZEN_HASHES`
before the search and again afterwards. The harness's original legal-move
cache and UCI-for-SAN speedups are used for graph expansion, then restored.

| Indicator | Grok report and reproduced result |
| --- | --- |
| Legal starts | 175,168 |
| Starts mating under every permitted choice and legal reply | 175,168 |
| Maximum per-start longest line | 47 White moves |
| Sum of per-start longest lines | 3,850,576 |
| Mean per-start longest line, each start weighted once | 3,850,576 / 175,168 = 21.982188527584945 |
| Missing/illegal move, stalemate, rook loss, fifty-move draw, repetition, nontermination, White mated | 0 each |
| State nodes / edges / method states | 314,640 / 1,408,728 / 14 |
| Combined-state cycles / unexpanded nodes | 0 / 0 |

The start count is independently derived by Grok's geometry as
249,984 injective placements minus 26,040 king-contact placements minus
48,776 remaining rook-check placements. python-chess accepts the same
175,168 starts. Its legal moves agree with the harness's generators on every
start and on all 48,776 rook-check placements for Black replies.

## G5: separate graph, draw and longest-game checks

The coordinator checker in `d073dd4` independently topologically orders the
complete graph and recomputes the longest line at every state. All 314,640
lengths agree with the supplied harness. The graph has only continuation
edges (1,408,224) and checkmate edges (504); no failure edges occur.

For repetition, an independent NetworkX SCC computation confirms exactly
16 cyclic White-placement projections. A separate forward path-counting
pass, seeding every legal initial state, finds a maximum of **one actual
occurrence** for each of those placements on any real method-state path.
Placements outside cyclic projection components cannot repeat. Thus no
White-to-move board actually repeats in this run, a stronger observation than
the report's safe upper bound of two for the two-state groups. Independently
rebuilding and topologically checking the Black-placement projection also
finds it acyclic. Both sides to move are covered; absence of a combined-state
cycle alone was not used as the repetition argument.

With no captures on any permitted line and starting half-move clock zero,
the reproduced 47-White-move maximum also excludes the fifty-move draw on
every line. No general stalemate or rook-safety filter was added to the
selector.

The submitted longest PGN starts at
`8/8/8/8/8/R7/2k5/K7 w - - 0 1`. Replaying it with the unmodified public
selector, without the measurement speedups, verifies every legal move and
every White selecting-rule label. It ends in `47. Rh8# {FR4}`, with half-move
clock 93. The PGN is a witness for the maximum; the graph supplies the
all-choice bound and the mean.

The [coordinator checks](evidence/instruction-litmus/2026-10-18-grok-local-krk-half/measurement-submission/coordinator-rerun/coordinator-check.json)
and [rerun console](evidence/instruction-litmus/2026-10-18-grok-local-krk-half/measurement-submission/coordinator-rerun/rerun-console.txt)
retain the results and tool versions. The checker was committed in
`d073dd4`; its LF-normalised SHA-256 is
`87ee3d8e7c54a1b188ea5a025b05297f501c7811577b18336fac21793e336a05`.
The retained source, harness and checker identities were checked against
their exact committed snapshots at recording time.

```text
python -B tools/checks/krk_half_grok_measurement_check.py --base decisions/evidence/instruction-litmus/2026-10-18-grok-local-krk-half --output target/grok-local-krk-half-measurement-rerun
```

## G2 closed on the reachable graph

There are 18,416 reachable nodes whose remembered phase is one, resumed
after B2–B4. **None has a cage.** The extra cage check when resuming at B1
therefore never selects a different continuation on a permitted line from
any legal start. This resolves the concrete reachability question without
editing Grok's selector or adopting another player check. The earlier
manually supplied caged `b1` state remains outside these reachable states.

## Outcome and remaining scope

The small instruction-only test now has one successful complete result for
KRK half-board under Grok's frozen reading, reproduced by the coordinator.
The alternative readings listed in the report remain unmeasured; none was
silently substituted for this run. Equality of aggregate bounds with an
author result is not an exhaustive comparison of the two controllers.
The [comparison](instruction-litmus-comparison.md) records this independent
result while leaving the other four methods pending. The two Grok-specific
open tasks have been completed and removed from `TASKS.md`.

This completes this reading's formal first test. It supplies no actual human
practice and does not by itself complete the publication-readiness gate.
