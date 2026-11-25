# Gemini high-level review of KQK Knight Follow

Status: complete. Exhaustive verification and both author-table comparisons
pass; Gemini's final written assessment is retained with coordinator
disposition and corrections below. No playing-rule change is proposed or
adopted. Daniel approved GKF-1; the editorial follow-up below is implemented.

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

The completed procedure froze and checked the independent source, ran
exhaustive verification, retained results, compared both result tables and
obtained the final written assessment without giving the reviewer author
code or results. Findings remain proposals for Daniel; no method change is
authorized by this review.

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
not 3.4.

## Final assessment and disposition

Gemini's [final text assessment](evidence/gemini-high-level-kqk-knight-follow-2026-11-17/final-assessment/final-text-gaps.md)
reports no verified method error and withdraws its initial objections about
1.2's deferred timing and phase-two priority. Its
[final companion assessment](evidence/gemini-high-level-kqk-knight-follow-2026-11-17/final-assessment/final-companion-review.md)
reports complete rule coverage and proposes editorial and coverage additions.
Those reports are preserved verbatim; they are not adopted specifications.

The first final-assessment execution saved four reports but stopped after
attempting the incorrect outside path `/companion/companion.md`. Its headless
permission denial and partial files are retained in
[partial-final evidence](evidence/gemini-high-level-kqk-knight-follow-2026-11-17/final-assessment-partial/manifest.json).
A narrow same-context follow-up completed the missing companion report using
existing context and the original allowed `/work` packet. Permissions were
not broadened. The [final manifest](evidence/gemini-high-level-kqk-knight-follow-2026-11-17/final-assessment/manifest.json)
verifies all required reports, unchanged prior final reports, packet, results
and exact Git-reconstructed measured source.

### Supported improvement — approved and implemented

**GKF-1 — Make the green-ring legend specific to Knight Follow.** Replace
the generic phrase "approach or waiting target" with:

> A green ring marks the support mating square during our king's phase-four approach.

Knight Follow 3.6 has no waiting target; its seven ring-bearing diagrams mark
the support mating square. This improves precision without changing any rule.
The previous "only when" phrasing was not a demonstrated playing-rule error.
Daniel subsequently approved this wording on 2026-11-17. The companion
generator now uses it in both Markdown and PDF. All discussion points remain
unchanged and no examples were added, as he requested.

Validation: all 48 existing illustrated games and 389 White choices with
their rule labels pass the current-controller replay under Ubuntu/WSL;
the false-rule negative control is rejected. The rebuilt legend page was
rendered and visually checked. Playing instructions, controllers, game
moves and diagrams are unchanged. Frozen reviewer inputs and measured
source/result identities are preserved for their stated candidate.

### Discussion and optional coverage

- **GKF-D1 — Invalid-cage illustration:** an optional small comparison could
  show Kf5/Qd3 against Ka2: 2.1 selects Qc3, whereas the smaller block after
  Qb3 is invalid. This illustrates an existing geometric condition; it must
  not introduce a general stalemate check. Gemini's proposed full continuation
  contains an early mate outside the active rule and must not be copied.
- **GKF-D2 — Additional 1.2 branch and king-retreat pictures:** optional,
  not missing rules. The companion already describes the alternative Black
  reply after 1.2; the method explicitly illustrates a permitted king move
  farther from Black in its king-step explanation. All twelve rules already
  have companion coverage. No additional games are recommended as required.
- **GKF-D3 — Explain cage preservation after 1.1:** optional explanatory
  material, not a missing condition or additional check for the player.
- **GKF-D4 — One-rank/one-file wording:** retain the approved inclusive
  definitions and names. An extra explanation that Black's king has one
  rank/file available is optional; no terminology change is needed.
- **Closed — Tied minima:** the common guidance already says that if a rule
  supplies several candidates, any may be chosen. Gemini's final description
  of a missing tie-break as an unresolved question is rejected.
- **Closed — 4.1 detour:** the outside-cage condition selects exactly one
  straight step in every relevant geometry, and the asterisk already states
  the one-move guarantee. The existing example illustrates it. No added
  tie-break or parenthetical playing instruction is needed.
- **Closed — Timing and priority:** 1.2 explicitly checks after Black's move;
  phase order and the companion already put phase two before an existing
  target cage. No correction is needed.

### Corrections and limits of Gemini's prose

The independent tables and original example games pass. Some statements in
the review prose do not; the coordinator does not adopt them as evidence:

- The [example check](evidence/gemini-high-level-kqk-knight-follow-2026-11-17/full-v4/final-report-example-check.json)
  confirms that both tied shrinks have 42 squares and longest line 21, but
  Qb3's file indices are 1–7, not 0–7. After Qh3+ Kb4 in the edge-line
  example, the corner is a8, not a1, with 17 White moves remaining (18
  including Qh3), not 32 for that particular continuation. The starting
  position's overall maximum remains 32 under other permitted choices.
- The [companion-claim check](evidence/gemini-high-level-kqk-knight-follow-2026-11-17/full-v4/final-companion-claims-check.json)
  corrects the report's Game 1 initial move list to Qh3/Qg3/Qf3, the detour
  game's mate to Qb7#, and the corner after Qh3+ Kd2 Qc8 to h1. The tied-shrink
  game starts with queen b1, not a1. The shrink-first example is 2.1, not 4.2.
  In its proposed invalid-cage game, White move six must be Kb3 under 4.1;
  the suggested Qb2# skips that instruction. Kc4 does not increase the defined
  king distance from e2 (both d4 and c4 have distance two); Kc5 does.
- There are 462,880 board/move/rule associations but 439,976 distinct
  board/move pairs. These must not be conflated when describing averages.
  The final move of the 63-ply witness is White's 32nd move, not move 63.
  The 5.5 GiB address-space limit is 5,632 MiB, not 5,500 MiB.
- The finite exhaustive result supports no cycles or threefold repetition.
  Gemini's proposed explanation by universally decreasing cage dimensions
  or king distance is not established and conflicts with the method's
  explicit example in which following enlarges the cage. The verifier does
  not separately measure whether twofold repetition occurs somewhere, so
  the report's assertion of an attained maximum of two occurrences is not
  adopted. No third occurrence was found; the retained longest witness has
  no repeated board on the same turn.
- The coordinator verified SVG piece placements and timing, not raster
  rendering, typography or every arrow/shading attribute. Gemini's broader
  diagram claims remain reviewer observations with that limitation.

These are corrections to reviewer prose, not defects found in the adopted
method. Human usability remains untested. This completed high-level review
does not establish that the instructions stand alone and does not satisfy
the instruction-first publication gate.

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
