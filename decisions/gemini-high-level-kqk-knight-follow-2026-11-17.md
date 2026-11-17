# Gemini high-level review of KQK Knight Follow

Status: exhaustive verification and author-table comparison complete; Gemini's
final written assessment is running from its frozen independent results.

Daniel requested this third-method review after completing KRK quarter-board
and instructed the coordinator to continue without pausing. Candidate:
`4f07431614626b80a3bd819192c200878bca63a2`, on `codex/post-0.7.0`.
Runtime source identity: `f22ca3c8c77ccf8d`.
This follows the [high-level review procedure](../docs/high-level-review.md),
not the instruction-first publication gate.

## Frozen inputs and boundary

The author graph was regenerated from the matching release binary under
Ubuntu/WSL. The packet builder checked it against the committed candidate
and generated 47 reviewer input files. The
[manifest](evidence/gemini-high-level-kqk-knight-follow-2026-11-17/packet-build/manifest.json)
records source, packet, builder and graph identities. The author graph stays
outside the reviewer workspace.

The reviewer receives the method document, explanations, companion, SVGs and
annotated games, plus ordinary python-chess 1.11.2 mechanics. Under Daniel's
approved allowance, the longest-defence section and game disclose the
maximum; the number of starts and mean remain hidden. Agreement on the
maximum will not be blind.

This is a new isolated workspace, profile and conversation, not a continuation
of the KRK reviews. Only the OAuth sign-in token was copied; no old history,
memories, configuration, other reviews or project data were copied. The
[isolation probe](evidence/gemini-high-level-kqk-knight-follow-2026-11-17/isolation-probe.json)
confirms Windows mounts, the host home and repository are unavailable.
Read-only mounts protect supplied inputs and mechanics. Provider networking
remains available; browsing and fetching project material are prohibited,
and URL/MCP permissions are denied. This is not network isolation.
Credentials and private reasoning stay outside retained evidence.

## Model and execution

Argon's quota remained exhausted following its recorded HTTP 429 in the
quarter-board review. Daniel's standing instructions approve Flash High as
the fallback. A fresh installed inventory check lists
`gemini-3.8-flash-high`; it was explicitly selected with high effort. The
[provider initialization](evidence/gemini-high-level-kqk-knight-follow-2026-11-17/provider-init.json)
confirms that model in the new conversation. Unlike quarter-board, this
method's review begins on Flash; no Argon derivation is claimed for it.
The [environment record](evidence/gemini-high-level-kqk-knight-follow-2026-11-17/environment.json)
records runtime and library identities.

Local run directory:
`/home/danie/independent-reviews/gemini-high-level-2026-11-17-4f07431-kqk-knight-follow`.
Its live status is `coordinator/status.json`; the retained
[status](evidence/gemini-high-level-kqk-knight-follow-2026-11-17/status.json)
is the launch snapshot (18:20 UTC / 19:20 Zurich on 2026-11-17).

The [operational prompt](evidence/gemini-high-level-kqk-knight-follow-2026-11-17/launch-prompt.txt)
requests an independent reading, selector, verifier, standalone controls,
access record, text/companion findings and bounded tests. It requires a stop
before exhaustive execution for a Git source freeze. Generic verification
requirements address failed choices, both-turn repetition, depth-independent
caching, affected-start statistics, complete exports, witnesses and progress.
They supply no chess-method resolution or earlier review finding.

After freezing and checking the independent source, the coordinator will run
exhaustive verification, retain results, compare both result tables and obtain
the final written assessment without giving the reviewer author code or
results. Findings remain proposals for Daniel; no method change is authorized
by this review.

## Verifier completion checkpoints

Version two is retained at `48b72f1`, including its 100-start smoke outputs.
It corrects the direct 51st-move defect and tests the actual measured engine.
The coordinator did not clear it for exhaustive execution: its longest-line
witness was still a one-move placeholder, some controls advertised failure
or nonzero-audit coverage without exercising those conditions, audit counts
counted events rather than affected starts, and full-run progress and exact-sum
outputs were incomplete. These are verifier defects, not method findings.

A further same-context request asks Gemini to finish the witnesses, all-category
failure/audit accounting, substantive controls and incremental outputs in a
separate version three. The selector and earlier checkpoints remain frozen.
The [request](evidence/gemini-high-level-kqk-knight-follow-2026-11-17/verification-v3-prompt.txt)
contains only coordinator inspection of its independent verifier, not author
implementation or results. No exhaustive result is claimed yet.

Version three was frozen in `0db315b14d23c1aae24cc049e50b93202b32ffb4`.
The coordinator reran its controls with networking disabled and obtained exit
zero; the [log](evidence/gemini-high-level-kqk-knight-follow-2026-11-17/verification-v3/v3-control-replay.json)
retains the actual results. The source was reconstructed from that Git commit
and compared byte-for-byte before launching full execution with a 5.5 GiB
address-space limit and reduced priority. No method change was made.

The [one-shot coordinator](evidence/gemini-high-level-kqk-knight-follow-2026-11-17/verification-v3/finish-and-request-assessment.py)
waits for successful complete execution, freezes the independent outputs and
requests final prose in the same isolated conversation. Only the reviewer's
own outputs are supplied; the author comparison stays outside. Gemini's
resource forecasts are estimates, not established bounds: its claimed total
state-space upper bound below the number of starting states is unjustified.

The v3 full run ended with `MemoryError` at the configured 5.5 GiB limit.
It retained 54,945 completed per-start rows, all successful; the last periodic
checkpoint reported 54,000 starts and 5,491.6 MiB worker peak RSS. The
[failed-run evidence](evidence/gemini-high-level-kqk-knight-follow-2026-11-17/failed-full-v3/manifest.json)
retains logs, source identity and compressed partial rows. This is an
incomplete measurement, not a method failure. No overall maximum or mean
is inferred from it.

The [v4 request](evidence/gemini-high-level-kqk-knight-follow-2026-11-17/verification-v4-prompt.txt)
asks Gemini to bound memoization without dropping global observations or
permitted branches, test eviction equivalence, and correct audit-prefix
rerooting and the diagnostic replay's Black-transition timing. The original
selector and previous verifier versions remain frozen. Final assessment was
not launched after the incomplete v3 run.

Version four was frozen in `454af6d891ff50ae1a447800525a5f38febe3117`.
The [coordinator replay](evidence/gemini-high-level-kqk-knight-follow-2026-11-17/verification-v4/v4-control-replay.json)
passed all eight control groups, including forced eviction equivalence,
nonzero cached-audit rerooting, post-Black transition replay and interruption
handling. Full execution uses that committed source, unchanged, with cache
eviction at completed-root boundaries after 20,000 entries and the same
5.5 GiB process limit. This is a boundary eviction threshold, not a strict
instantaneous cache-size or memory bound. The earlier reports' resource
forecasts remain estimates. The final-assessment pipeline was updated to use
only the complete v4 outputs.

## Complete exhaustive result and comparison

The [v4 result](evidence/gemini-high-level-kqk-knight-follow-2026-11-17/full-v4/summary.json)
completed from the exact frozen source in 419.66 seconds (about seven minutes),
with 1,281.96 MiB worker peak RSS and 15 cache evictions. The original selector,
verifier source and all packet inputs remained unchanged. The retained
[manifest](evidence/gemini-high-level-kqk-knight-follow-2026-11-17/full-v4/manifest.json)
records reconstruction from Git at recording time and hashes of the raw and
compressed result tables.

| Indicator | Independent result |
| --- | ---: |
| Legal starts / starts mating under every permitted choice | 144,508 / 144,508 |
| Maximum longest line, White moves | 32 |
| Exact sum of longest lines | 2,127,892 |
| Mean longest line | 14.725080964 |
| Distinct board-and-memory states reached | 270,392 |
| White-to-move boards reached | 144,508 |
| Failures, gaps, one-move anomalies, continuation endings | 0 in each category |
| Threefold repetition possible | No |

The [author comparison](evidence/gemini-high-level-kqk-knight-follow-2026-11-17/full-v4/author-comparison.json)
agrees on every start's initial move set and longest line, all 439,976 reached
board/move pairs and every rule number. This is the high-level comparison by
board; it is not the instruction-first comparison of individual remembered
states. The disclosed maximum is not a blind comparison.

The [coordinator result check](evidence/gemini-high-level-kqk-knight-follow-2026-11-17/full-v4/coordinator-result-check.json)
recomputes the exact sum and mean, finds 64 starts attaining 32, and legally
replays the complete 63-ply witness with the frozen selector and correct
post-Black transitions, ending in mate without board repetition.

The [companion check](evidence/gemini-high-level-kqk-knight-follow-2026-11-17/full-v4/companion-evidence-check.json)
replays ten games, verifies all 106 White moves and rule labels, covers all
twelve rules and matches piece placements and diagram timing in all 34 SVGs.
This coordinator check does not claim raster rendering or a complete
arrow/shading audit. The [geometric check](evidence/gemini-high-level-kqk-knight-follow-2026-11-17/full-v4/disposition-checks.json)
examines 880 legal phase-four geometries: all 16 diagonal-detour cases have
exactly one straight step outside the cage. It also corrects the preliminary
invalid-cage example's active rule: Ke4/Qf3 against Ka1 starts with 2.1 Qc3+,
not 3.4. Final wording disposition remains pending Gemini's final reports.

## Initial checkpoint and measurement-engine audit

The initial eight artifacts were frozen as `f1b43b1`; the
[manifest](evidence/gemini-high-level-kqk-knight-follow-2026-11-17/initial-implementation/manifest.json)
records byte hashes and confirms all supplied packet inputs are unchanged.
Gemini reports replaying all ten companion games and inspecting 34 SVGs.
Its initial reports and access events remain immutable. Their wording
observations are provisional until the final assessment and coordinator
disposition.

The coordinator found that `verify_controls.py` tests a different search
engine from `measure.py`, and that the latter's non-smoke entry point only
prints that measurement is scheduled; it cannot yet produce the required
full-run outputs. A [direct control](evidence/gemini-high-level-kqk-knight-follow-2026-11-17/measurement-boundary-control.json)
of the actual measurement engine incorrectly accepts a mating White move
after 50 White moves have already been spent. Inspection also found
cache/history, Black-turn repetition counting, cached audit propagation,
branch completeness and export/witness concerns.

The [follow-up](evidence/gemini-high-level-kqk-knight-follow-2026-11-17/verification-followup-prompt.txt)
asks the same isolated Flash High session to preserve its selector and
initial artifacts, implement a complete `measure_v2.py`, and supply controls
that import the actual measured engine. It stops before full execution for
another source freeze. These are measurement-program defects, not evidence
of a faulty chess method. No author program, graph or prior review was supplied.
