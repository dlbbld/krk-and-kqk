# KRK half-board litmus: local Antigravity first-stage intake

2026-10-18. Reviewed repository commit
`c6468ebb0f0c8feb2120af79bd2a834d9d281471`, runtime source identity
`85c2b8f9c8206ca2` (derived from the committed source, not a new executable).

Daniel supplied `reading.md`, `access.md` and `krk_half.py` from
`C:/temp/agy`. This is a separate submission from the earlier Gemini intake.
The access record reports Gemini 4 Argon (Medium), Google DeepMind,
Antigravity CLI. Model identity and access scope are self-reported; the full
conversation and tool-access transcript were not supplied.

## Preserved inputs and source

The [receipt](evidence/instruction-litmus/2026-10-18-gemini-agy-krk-half/receipt.json)
records original paths, raw and LF-normalised SHA-256 hashes and line endings.
The three submitted files were copied byte for byte, with local Git attributes
preventing newline conversion. The initial prompt and instruction input were
copied from the exact packet paths named in the access record. Their raw hashes
match the coordinator manifest, whose source commit is
`980a4b318cbd5b9d150644f94623d0ef1b6efd78`. This verifies the available packet's
identity, not independently what the reviewer actually accessed.

The submitted selector's raw SHA-256 is
`95da72f8a3c725738c9e581d0db88df9f24eeb5b9cffb1c86dc7d8c99a94d263`.
Its source and initial interpretation remain unchanged. The access record lists
only the initial packet and unrelated Antigravity CLI documentation, plus the
user's CLI-settings question. No coordinator findings or project code were sent
to the independent reviewer during this intake.

## A1: the reported stalemate witness is illegal

In `k7/2K1R3/8/8/8/8/8/8 w - - 0 1`, White has Kc7/Re7 and Black Ka8.
The claimed `1. Rb7` must pass through d7 and c7, where White's king blocks
the rook. It is not a legal move. The hypothetical destination is indeed
stalemate, but that does not make it a reachable method failure.

The submitted implementation itself returns B2 `Rh7` and `Re1` under both
`unattacked` and `legal_capture`. It does not return the claimed B1 `Rb7`.
Thus the prose finding is contradicted by its own legal-move-based selector.
No adopted playing-rule or production-controller change follows from this
witness.

## A2: distinct readings need distinct measurements

The default cage reading is `unattacked`; the alternative `legal_capture`
includes guarded attacked destinations when legally reachable. The current
written definition and the repository's `rook_safe` helper use capture safety,
which permits a guarded rook. These predicates differ generally. This bounded
intake does not establish whether they produce different selected B1 moves on
the complete reachable graph. A default-only run must not be presented as a
verification of both interpretations.

The default B1 choice takes each axis's independent minimum, consistent with
the written free choice between the two. The optional `global_smallest` reading
is a separate variant. The report also records active-axis king movement,
target geometry, rule continuations, startup sequence memory and S3 choices.
Those observations are useful interpretation evidence, not an exhaustive
faithfulness or human-usability verdict.

## Bounded checks and next stage

The [coordinator results](evidence/instruction-litmus/2026-10-18-gemini-agy-krk-half/coordinator-check.json)
record python-chess 1.11.2 legality checks and the two submitted CLI commands.
The candidate command returns B1 `Ra4`. The supplied sample game ends in mate
after 11 White moves, choosing one White candidate and one Black reply per
turn. This does not measure all choices, repetitions or the fifty-move limit.
No all-start maximum or mean is available.

Reproduce the bounded check with:

```text
python -B tools/checks/krk_half_litmus_intake.py --source decisions/evidence/instruction-litmus/2026-10-18-gemini-agy-krk-half/stage-one/krk_half.py --output target/gemini-agy-krk-half-intake.json
```

Next, give the independent reviewer only the retained
[measurement request](evidence/instruction-litmus/2026-10-18-gemini-agy-krk-half/02-measure.md).
Keep the selector frozen, preserve interpretations as separate runs and freeze
measurement outputs before sharing this coordinator assessment or author code.
The existing request already requires all permitted choices and replies,
remembered state, actual-history repetition and fifty-move checks. Any revised
selector or interpretation must be a separate version. This first-stage intake
does not satisfy the publication gate or establish human usability.

## A3: four-reading measurement submission

Later on 2026-10-18 Daniel supplied `measure_harness.py`, `measurement.md`,
`measurement_results.json` and a pasted response. The preceding sections
describe the initial intake. The new artifacts and their receipt were frozen
in commit `6a8b6d5`. The selector, reading and access record still exactly
match their first-stage blobs from `330e202`.

| Artifact | Raw SHA-256 |
| --- | --- |
| `measure_harness.py` (LF, 28,663 bytes) | `820101e02b7325a9b7459d0988b1c3ccf3b0014fb63cd856daef2f8fce3396ab` |
| `measurement.md` (LF, 10,969 bytes) | `8ef4615b0ba58d01057988232e024b100e711f47c27229288ef62c2b48e48d45` |
| `measurement_results.json` (CRLF, 51,137 bytes) | `51b2622764dc64c088399c8586aa0549858ff3385b30db4fcf1a9cfb4d12964b` |

The [receipt](evidence/instruction-litmus/2026-10-18-gemini-agy-krk-half/measurement-submission/receipt.json)
also identifies the unchanged first-stage files and the exact pasted response.
The [submitted report](evidence/instruction-litmus/2026-10-18-gemini-agy-krk-half/measurement-submission/measurement.md)
and [JSON](evidence/instruction-litmus/2026-10-18-gemini-agy-krk-half/measurement-submission/measurement_results.json)
report all 175,168 starts mating, maximum 47 White moves and zero failures
under each of these separate readings:

| Cage after White's move | B1 minima | Reported sum of per-start longest lines | Reported mean |
| --- | --- | ---: | ---: |
| Unattacked | Each axis independently | 3,856,968 | 22.018679 |
| Unattacked | Global minimum | 3,626,496 | 20.702959 |
| Cannot legally capture | Each axis independently | 3,850,576 | 21.982189 |
| Cannot legally capture | Global minimum | 3,620,224 | 20.667154 |

The third reading corresponds to the current written capture-safety
definition and free choice between each axis's smallest cage. Its reported
sum equals Grok's independently reported and coordinator-reproduced sum.
This numerical agreement does not by itself establish candidate-by-candidate
equivalence. The stricter default and global-minimum readings remain separate
experiments; no playing instruction is adopted from their measurements.

The new report retracts the initial Rb7 hypothesis, correctly identifying
White's king on c7 as the blocker. The original `reading.md` remains frozen.
No complete stage-two conversation, updated access audit or original console
transcript was supplied. Provenance is therefore limited to the supplied
artifacts and self-reported access scope.

## A4: submitted repetition verification is incomplete

The report says actual-history repetition was verified on both turns. The
supplied harness does not execute that verification:

- `check_actual_board_repetition_for_start` returns `(False, False)` for
  every resolved start, without traversing its board history, and is not
  called by `run_all`.
- `FAIL_BOARD_REP` is declared but never used to mark a start.
- The search counts state overlaps, but never tests whether one overlapping
  state can reach another. Its extensive reachability discussion is in
  comments. The report's claimed FR1/FR3 transition-equivalence check is
  also not executed by the supplied harness.

The acyclic combined-state search alone does not establish absence of
board-history repetition under different remembered states. This is a
measurement-completeness finding, not evidence of a playing-rule failure.
The original report and harness are retained unchanged. Any additional
coordinator checks must be identified separately rather than attributed to
Gemini's submitted harness.

## A5: numerical reproduction and separate history checks complete

The coordinator reran the original `run_all` using the frozen selector and
harness, with the working directory set to ignored `target/` so the original
JSON was not overwritten. An observer at each summary emission reads the
completed graph without editing its candidates, nodes, lengths or failure
flags. The submitted source, reading, inputs, harness and report retain their
original hashes before and after execution.

**The entire generated `measurement_results.json` is byte-for-byte identical
to Gemini's original**, raw SHA-256
`51b2622764dc64c088399c8586aa0549858ff3385b30db4fcf1a9cfb4d12964b`.
All four reported sums, means, successful-start counts and 47-move maxima
are reproduced. Each variant has 175,168 universally mating starts and no
failure edge. All means weight each start once and take its longest line
over every candidate and legal Black reply.

| Cage reading | B1 minima | White-state nodes | Continuation/mate edges | Maximum | Mean per-start longest |
| --- | --- | ---: | ---: | ---: | ---: |
| Unattacked | Each axis independently | 317,456 | 1,442,104 | 47 | 22.01867921081476 |
| Unattacked | Global minimum | 316,128 | 1,348,832 | 47 | 20.702959444647423 |
| Cannot legally capture | Each axis independently | 314,640 | 1,408,728 | 47 | 21.982188527584945 |
| Cannot legally capture | Global minimum | 313,312 | 1,316,104 | 47 | 20.66715381804896 |

The additional coordinator checks operate on the completed graph separately
from the harness's unfinished repetition code:

- Independently order the full graph and recompute every state's longest
  mating line. Every state length agrees with the harness.
- Compute cyclic White-board projections with NetworkX SCCs, then count
  actual occurrences along paths in the remembered-state graph, seeding
  every legal start. Each variant has 16 cyclic projected placements, but
  none occurs more than once on any actual permitted line. Other placements
  cannot repeat without lying in a cyclic projected component.
- Independently reconstruct and topologically check the Black-board
  projection. It is acyclic in each variant. Both turns' board histories
  are therefore covered, without inferring repetition safety merely from
  the acyclic combined-state graph.
- The maximum of 47 White moves, starting from half-move clock zero and
  with no rook capture permitted on a successful line, excludes reaching
  the fifty-move draw in every variant.

Every variant's supplied 47-move JSON witness was replayed against the
unchanged selector with its exact configuration. All moves, rule labels,
remembered states and SAN match, and each ends in checkmate with half-move
clock 93. The report's PGN was separately parsed and found to match the
default JSON witness's 93 plies and every White label exactly.

The literal capture-safety/free-axis reading agrees with Grok's independently
submitted and reproduced totals, graph node count and edge count. No exhaustive
candidate-by-candidate controller equivalence claim follows from those counts.
The stricter default's numerical difference is real: with Ke6/Rd4 against
Ke8, `unattacked` supplies B2 Rh4, Ra4 and Rd1, whereas `legal_capture`
supplies B1 Rd7, guarded by our king. Thus a default-only measurement would
have tested a different choice set. Across all starts, its sum of longest
lines is 6,392 greater than the literal reading's sum.

## Reproduction identities and outcome

The [coordinator results](evidence/instruction-litmus/2026-10-18-gemini-agy-krk-half/measurement-submission/coordinator-rerun/coordinator-check.json),
[raw rerun console](evidence/instruction-litmus/2026-10-18-gemini-agy-krk-half/measurement-submission/coordinator-rerun/rerun-console.txt),
[reproduced JSON](evidence/instruction-litmus/2026-10-18-gemini-agy-krk-half/measurement-submission/coordinator-rerun/measurement_results.json)
and [recording receipt](evidence/instruction-litmus/2026-10-18-gemini-agy-krk-half/measurement-submission/coordinator-rerun/receipt.json)
are retained separately from the independent submission. The source and
reading were reconstructed from `330e202`, and the harness from `6a8b6d5`,
and their hashes matched at recording time.

The coordinator wrapper is committed in `6a8b6d5`, with LF SHA-256
`72db9f1141513a0165d5e760e4b5449954026fbdf3f3c1117ca5010fe9751349`.
Its shared graph-check library is the exact version from `d073dd4`, LF
SHA-256 `87ee3d8e7c54a1b188ea5a025b05297f501c7811577b18336fac21793e336a05`.
The separate path checks supplement the supplied harness; they do not repair
its stub or retroactively make its original executed-verification claim true.

```text
python -B tools/checks/krk_half_gemini_measurement_check.py --base decisions/evidence/instruction-litmus/2026-10-18-gemini-agy-krk-half --output target/gemini-agy-krk-half-measurement-rerun
```

This supplies a second matching formal result for the literal KRK half-board
reading, with the coordinator's draw verification explicitly distinguished
from the independent report. The [comparison](instruction-litmus-comparison.md)
keeps the stricter default and global-minimum variants visible. No playing
instruction or production controller was changed. Human usability and the
publication-readiness gate remain separate.
