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
