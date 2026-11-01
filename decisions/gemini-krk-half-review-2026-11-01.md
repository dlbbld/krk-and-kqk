# Gemini/AGY independent KRK half-board review — 2026-11-01

**Completed initial diagnostic review.** Gemini's separate independent code-only
revision mates from all 175,168 starts, maximum 47 White moves, and its complete
paired-policy comparison has zero differences from the pinned author source.
The original selector's failures and all reporting errors remain preserved.
No adopted playing instruction or production controller changed; this is not
a publication-readiness result or evidence of practical usability.

Daniel requested this review through the Gemini command line and confirmed
KRK half-board using the existing AGY setup. The coordinator pulled
`codex/knight-push` before freezing inputs; it was already up to date.

## Frozen candidate and supplied inputs

- Instruction candidate: `6255fe187a0732a7cf51142f736231f7d09d9383`.
- Associated runtime identity: `c3c95484962c1848`.
- Method: core KRK half-board; the optional optimization is outside this review.
- Supplied instruction SHA-256, UTF-8 LF:
  `ef657f657acda977c252396d5537e5a15bd202da9ed5aa2f609126884d09fc0c`.
- [Staged packet manifest](evidence/gemini-krk-half-review-2026-11-01/packet/manifest.json).
- [Frozen first prose account and access record](evidence/gemini-krk-half-review-2026-11-01/reading-account/manifest.json).
- [Frozen independent implementation](evidence/gemini-krk-half-review-2026-11-01/implementation/manifest.json).
- [Complete first-stage snapshot](evidence/gemini-krk-half-review-2026-11-01/first-stage/manifest.json), committed in `37243d6` before measurement preparation.

Only `instructions.md` and `prompt.md` were supplied as method inputs. The
excerpt includes Plan of play, definitions and playing instructions, excluding
explanations, examples and optional optimization. The measurement request was
supplied only after the first stage was frozen. The comparison request and
author source stayed coordinator-only and unmounted through the independent
full measurement, whose committed result precedes their exposure.

## Tool, models and isolation

The installed Windows AGY 1.4.12 lists Argon High and Flash High. Review
execution uses the previously verified Linux AGY 1.4.7 binary, SHA-256
`40349135371a8ed1f1af1e9f8b741de99174ae9fce6380b96c2d1f543480af7a`,
with explicit high effort and model IDs confirmed in its own inventory.

The generic Argon isolation probe succeeded. Its terminal could not see
`/mnt/c`. It also established that the nested terminal dropped the outer
PYTHONPATH; the actual review therefore has a read-only copy of ordinary
python-chess 1.11.2 inside its workspace. That library supplies mechanics only.

The actual Argon reading request returned an individual-quota error before
writing any reading artifacts, reporting a reset in about 35 hours. Daniel's
standing preference authorizes `gemini-3.8-flash-high` when Argon is unavailable.
The model handoff and all requested IDs/effort are retained; this is one review
with operational attempts, not two independent AI reviews.

An initial Flash attempt began enumerating board placements before saving its
first account, contrary to the bounded first-turn request. It was stopped and
is excluded as the qualifying first reading. Its original private logs and
workspace remain retained outside the repository; its
[sanitized diagnostic snapshot](evidence/gemini-krk-half-review-2026-11-01/discarded-unfrozen-attempt/manifest.json)
is retained separately. No finding or numerical claim is adopted from it.

The qualifying retry uses a fresh profile, project, context and filesystem/PID
namespace. Only the OAuth sign-in token was copied into the profile; previous
history, memory, knowledge items, configurations and other review workspaces
were not copied. No author checkout, Windows filesystem, other review or
cancelled-trial workspace is mounted. Credentials are excluded from evidence.

For the initial account turn, terminal execution, URL tools and MCP tools were
denied. The recorded tools are read_file and write_file. The account was frozen
before enabling bounded computation. During implementation, terminal access is
enabled inside the same namespace while the frozen account and initial inputs
are read-only. URL/MCP tools remain denied. Provider API networking is shared;
this is filesystem/PID isolation, not network isolation. Project retrieval is
prohibited and tool accesses are retained for audit.

## Initial prose account

Gemini Flash High saved `reading.md` and `access.md`. It gives a per-rule
account, terms, inferences, findings, wording points and an implementation plan.
It reports a claimed phase-two stalemate and concerns including references to
omitted optional rules and target definition scope. The original prose remains
unchanged. During implementation, Gemini independently retracted its claimed
stalemate in a [separate erratum](evidence/gemini-krk-half-review-2026-11-01/first-stage/work/implementation-errata.md):
it had mistakenly treated b8 as attacked by a king on b6. The legal reply Kb8
remains available. No author solution or correction was supplied. Other prose
concerns remain distinct from demonstrated playing failures.

The [first-account snapshot](evidence/gemini-krk-half-review-2026-11-01/reading-account/manifest.json)
retains its exact artifacts and public conversation/tool trace with hashes.
Provider reasoning fields are omitted and account/credential data is excluded
or redacted. Raw originals remain private outside Git; public traces are not
claimed byte-identical to them. Available builtin skills are disclosed in
`access.md`; neither was activated or read.

## Independent code, games and player-burden account frozen

The frozen selector's raw SHA-256 is
`88e995a6332f1c48af22c743712a0e9451f85731ca3b33a7d196cac9ff1a1ea4`.
Its API, bounded smoke script, implementation access account and erratum are
preserved. All 17 files inherited from the implementation snapshot remained
byte-identical while the reviewer produced its games and usability account.

Gemini supplied five complete games and its player-obligation predictions.
The [coordinator replay](evidence/gemini-krk-half-review-2026-11-01/coordinator-games-replay.json)
confirms legal White-to-move starts, every move/reply, FENs, counts, no path
draw and final checkmates. The lengths are 10, 11, 7, 3 and 6 White moves.
This is ordinary-chess sample validation; it neither imports the author
selector nor establishes method faithfulness or universal success. The replay
checker was committed before execution and is retained under the coordinator directory.

Only after freezing the complete first stage was the independent measurement
request copied into the isolated workspace. The preparation-only transport
requires controls, a saved harness, raw hashes and a reproducible full command,
but forbids a full or background run until the exact harness is retained in Git.
The selector and first-stage files remain read-only. Author code/results and
the comparison request remain inaccessible.

## Measurement preparation: first harness retained, revision required

The [first preparation snapshot](evidence/gemini-krk-half-review-2026-11-01/measurement-preparation/manifest.json)
is retained in commit `6d51749`. Its harness is not accepted for exhaustive
measurement: `--full` is a placeholder, the fifty-move/cache interaction is
unsound, repetition-cache safety uses insufficient occurrence information,
and relative/root witness paths are mixed. Its audit propagation duplicates
events and its controls do not establish all requested properties. The five
reported smoke results are diagnostic outputs of that harness, not permanent
full-domain findings about the method.

The coordinator supplied generic harness feedback only, requesting a separate
version with executable enumeration, exact history checks, legal witnesses,
bounded resources and stronger controls. The original harness, controls and
readiness claims remain unchanged. All 23 first-stage files were checked against
the committed preparation snapshot and retain identical raw bytes. Author
source and measurement results remain inaccessible to Gemini. Full enumeration
has not started.

The [second harness snapshot](evidence/gemini-krk-half-review-2026-11-01/measurement-v2/manifest.json)
is retained in commit `a534f2f`. Gemini's expanded 15 controls initially caught
three issues and subsequently passed after edits. Coordinator inspection still
found incomplete acceptance coverage: a later failing branch can retain an
earlier successful witness, and resumed
aggregation resets previously accumulated counts. The planned report and some
source/aggregate fields are also absent. These are harness defects, not findings
against the playing instructions. The second version is not accepted for full
execution. Generic feedback requests a separately retained third version,
including direct controls for these cases and a practical cache budget.

Coordinator erratum: the third-version feedback also alleged that the frozen
second version still undercounted halfmoves. That statement came from inspecting
an in-progress file. The retained final second version does add White's plies;
Gemini's later replay reports 29 White moves and 57 plies for the first smoke
start. Its earlier undercount is preserved in the tool trace, but it is not a
remaining defect of the frozen second version. The generic feedback is retained
unchanged; this correction does not erase it or excuse the other acceptance
gaps.

The [third harness snapshot](evidence/gemini-krk-half-review-2026-11-01/measurement-v3/manifest.json)
is retained in commit `6c0a59e`. Its 18 reported controls passed, but the
coordinator's additional ordinary-chess control failed. The
[retained result](evidence/gemini-krk-half-review-2026-11-01/coordinator-v3-audit-control.json)
was produced by the generic control committed in `8dad634`: after warming a
descendant from another root, v3 returns an audit event with that old root's
prefix and counters. Its first witness move is illegal from the new root.
The synthetic selector injects the event label; this is not a method finding.

Focused fourth-version feedback supplies that control and its original output,
requests relative cache-event paths, exact event replay, a total cache budget,
and actual nonterminal-continuation controls. It also asks Gemini to inspect
whether its smoke one-move allegation mixes different selecting rules/directions
before a direction is chosen. Every candidate remains in traversal; no change
to the frozen selector or playing instructions is authorized. The coordinator's
v2 timing erratum was included explicitly. Full measurement had not started at
that checkpoint.

## Fourth harness accepted; original independent selector fails

The [fourth preparation snapshot](evidence/gemini-krk-half-review-2026-11-01/measurement-v4/manifest.json)
was committed in `87b68c7` before execution. Its raw harness SHA-256 is
`b3bd4de4056bf7b426dd2ea8870cbf17db32040c8cc246702acaba767b7d9ad7`.
The [23 controls](evidence/gemini-krk-half-review-2026-11-01/controls-v4-execution/collection.json)
and [additional cache control](evidence/gemini-krk-half-review-2026-11-01/audit-control-v4-execution/collection.json)
passed in separate filesystem/PID/network namespaces, without AGY, profile,
credentials or author-source mounts. All frozen source bytes were unchanged.
These are coordinator executions of the reviewer's committed programs.

Two original-selector runs were then started and gracefully interrupted:

| Retained run | Starts examined | Universally successful in examined prefix | Failed starts | Elapsed seconds |
| --- | ---: | ---: | ---: | ---: |
| [Default cache](evidence/gemini-krk-half-review-2026-11-01/full-v4-default-cache-partial/collection.json) | 696 | 640 | 56 | 340.941 |
| [Larger cache](evidence/gemini-krk-half-review-2026-11-01/full-v4-large-cache-partial/collection.json) | 667 | 616 | 51 | 208.420 |

These are overlapping prefixes, not independent cohorts; do not combine them.
Both are **incomplete**. All-start maximum and mean are undefined. The first
was interrupted to try a larger cache because progress was slow; the second
was interrupted after reproducing the original selector's concrete failures.
No playing choice, rule or selector byte changed between them. The larger
cache uses 300,000 entries and 20,000,000 occurrence references; both retain
the external 5.5 GiB process limit. Actual peak RSS was 97.89 and 178.73 MiB.
The preparation's projected memory estimate is not a proven heap bound; its
cache weight counts occurrence-map references, not every Python allocation.

First failure: `8/8/8/8/8/8/R7/K2k4 w - - 0 1`, White Ka1/Ra2 against Black
Kd1. The independent selector allows `1. Rc2 Kxc2`, then labels the missing
cage an instruction gap. Rule 1.1 explicitly requires the destination to be
unattacked by Black or guarded by **our king**. Coordinator source inspection
finds the independent code tests any White attack before moving, thereby
counting the moving rook's attack on its own destination. This is a concrete
implementation discrepancy; it is not an adopted-method correction or an
author-controller finding. The original selector remains immutable.

The [first](evidence/gemini-krk-half-review-2026-11-01/default-cache-partial-integrity.json)
and [second](evidence/gemini-krk-half-review-2026-11-01/large-cache-partial-integrity.json)
output checks independently count 175,168 legal starts, verify identities,
prefix uniqueness, exact aggregates, failure prefixes, reported audit witnesses
and longest PGNs. Their source labels remain unchanged; rook loss and
insufficient material are recorded as overlapping physical conditions on each
selected failure witness. An earlier coordinator checker incorrectly rejected
any terminal instruction-gap prefix. Its [diagnostic rerun](evidence/gemini-krk-half-review-2026-11-01/output-check-original-diagnostic/execution.json)
and committed original source remain retained. The corrected checker was
committed as `27414dc` before these result files were recorded. Both coordinator
Python controls were executed as UTF-8 LF; raw hashes in results refer to those
bytes.

Only these independent results were supplied back to Gemini, still without
author code or results. It is asked to diagnose the discrepancy and, if it is
a code-only error against its frozen reading, prepare a **separate** revised
selector and adapted harness. New playing instructions are not authorized.
The original derivation and both failed measurements remain distinct from
any revised run. This is one diagnostic review with revisions, not a second
independent reviewer or a fresh confirmation round.

## Separately frozen independent implementation revision

The [independent revision](evidence/gemini-krk-half-review-2026-11-01/independent-revision/manifest.json)
was committed in `2d851d9` before execution. All 47 preceding files were
byte-checked unchanged. The revised selector differs only in its identifying
docstring and the rule-1.1 guard test: it tests attacks by the White king,
instead of attacks by any White piece. No rule, priority or fallback is added.

| Revised source | SHA-256 of UTF-8 LF bytes |
| --- | --- |
| `selector_revised.py` | `a97e9beec858204f8756dfb8ec3a15cbef1f566e0eeb9094f867c14af1ec2a47` |
| `harness_revised.py` | `276f8bb294d7561bf9f0469903dd72ed7e5f2bf735700867bfef666fd2dcf134` |
| `controls_revised.py` | `80d982b0a2923910675e75aad2d19d8c5b82d565128b77e36f5a5ab2062360ee` |

The [24 revised controls](evidence/gemini-krk-half-review-2026-11-01/revised-controls-execution/collection.json)
and [coordinator cache control](evidence/gemini-krk-half-review-2026-11-01/revised-audit-control-execution/collection.json)
passed in separate network-isolated executions. The updated generic cache
control binds to the harness's actual selector module; its original version
and earlier results retain their old identities. All source line-ending counts
are recorded in [the byte-form table](evidence/gemini-krk-half-review-2026-11-01/source-byte-forms.json).

A [small-entry revised partial run](evidence/gemini-krk-half-review-2026-11-01/revised-small-entries-partial/collection.json)
examined 659 starts with no failures. Its [integrity check](evidence/gemini-krk-half-review-2026-11-01/revised-small-entries-partial-integrity.json)
passes; all-start maximum and mean remain undefined. It was interrupted only
to use the already-supported larger cache-entry limit after cache statistics
showed extensive bypass of large subtrees. The continuing full run uses the
same committed source, 300,000 cache entries, 20,000,000 occurrence references
and a 100,000-reference entry limit, under the same external 5.5 GiB cap. These
are instrumentation/resource settings, not changed playing choices.

The reviewer's implementation-revision narrative contains factual errors,
including an invented rank/file priority, an invented exception string and a
wrong hash for the unchanged reading. The [separate prose erratum](evidence/gemini-krk-half-review-2026-11-01/revision-report-errata/manifest.json)
retracts these; neither original report nor code was overwritten. The actual
reading hash remains `6f4dc4d26b82b5b386aad2d510741c47a3361af63a6aaa18a148735ebcad73a8`.
All 58 preceding files were checked unchanged during this prose-only turn.
Its provider stream ended with ERROR after both required addenda were saved;
the process exit was zero. The full trace preserves that distinction. The
saved addenda are retained, rather than claiming a successful provider result.

Coordinator qualifications remain authoritative over unsupported narrative
claims: the API turns share networking for provider access (URL/MCP retrieval
denied), whereas pure measurement executions unshare networking. The addendum's
claim of a network-free API workspace is inaccurate. Exact line references and
claims about how an erroneous hash arose are not independently established by
the narrative. Verified source bytes, literal instructions, retained failure
data and measured outcomes take precedence over those reporting claims.

Author code/results remain withheld. The committed code-aware launcher checks
that independent results and their integrity report exist in a retained Git
commit before mounting the pinned author archive or Rust toolchain. Concurrent
Knight Follow changes were merged without rewriting review evidence; they do
not update this review's `6255fe1` candidate or enter the isolated workspace.

## Revised independent full measurement completed before author exposure

The [full execution collection](evidence/gemini-krk-half-review-2026-11-01/revised-full-measurement/collection.json)
retains the actual command, start/end timestamps, exit zero, unchanged source
identities, original stdout/stderr, summary and report. The per-start JSONL is
stored losslessly compressed; its decoded identity was checked against the
original raw file. The source was already committed as `2d851d9`; the execution
record names retained source commit `c0dfaf4` containing those same bytes.

| Indicator | Revised independent result |
| --- | ---: |
| Unique legal White-to-move KRK starts | 175,168 |
| Starts mating under every permitted choice and Black reply | 175,168 |
| Chess-outcome failures | 0 |
| Maximum per-start longest line, in White moves | 47 |
| Exact sum of per-start longest lines | 3,851,008 |
| Mean per-start longest line | 3,851,008 / 175,168 = 21.984654731457802 |
| DEEP RED / nonterminal continuation affected starts | 0 / 0 |
| One-move-claim / instruction-gap affected starts | 0 / 0 |
| Elapsed time | 1,384.134 seconds |
| Peak RSS reported by Linux | 721.71 MiB |

The [coordinator integrity check](evidence/gemini-krk-half-review-2026-11-01/revised-full-integrity.json)
passes: it independently counts the legal domain, verifies all reported starts
are distinct and legal, checks raw source identities, exact sums/distributions,
affected-start counts and the longest PGN. The frozen harness replays every
reported per-start mate witness; the coordinator checker does not repeat those
175,168 successful replays or claim method equivalence. Repetition is evaluated
on both turns with actual path history and the halfmove clock begins at zero.
Cache history/clock checks and all permitted White/Black branches remain in
the measured source. A full graph file was not saved; the original per-start
records and reproduction program are retained.

These are results of the separately revised independent implementation, not
the original failed selector and not the author's implementation. All original
failures remain retained. Author source is still withheld at this checkpoint;
equal bounds or means will not substitute for the subsequent candidate/reply/
successor-memory comparison.

## Staged-work checkpoint before author exposure

At that checkpoint the remaining work was:

1. Commit these independently measured results before exposing author code
   (subsequently completed in `5780918`).
2. Then compare
   paired candidate sets, replies and continuation memory, preserving all
   original findings and the distinction between chess success and compliance.

No adopted playing instruction has changed during this review. This is a
diagnostic development review, not evidence of practical usability.

## Code-aware comparison instrumentation checkpoint

The complete independent results were committed as `5780918` before author
exposure. Gemini's first comparison prototype, smoke results and interrupted
provider response are retained in the `comparison-preparation-v1` evidence
snapshot. That prototype is not accepted as a complete comparison: it rebuilds
independent state from author memory, coalesces physical moves, passes the
wrong board to the advancement API, does not validate actual successor boards
or unknown/null target memory, counts no paired Black states and hardcodes
coverage for its proposed full verdict. Its full mode has not been run.

The coordinator's separate [paired checker](../tools/checks/krk_half_paired_comparison.py)
is technical instrumentation, not another independent AI reviewer. It starts
every actual independent initial state and propagates actual advancement
results through a product-graph walk. It compares candidate contexts (move,
selecting rule and successor memory), every legal Black reply, raw target
boards and initial/continuation memory. Distinct raw memory alternatives stay
in the walk. Default-first-rule scans and a forced sole direction are the only
normalizations; unknown memory and missing targets fail. It also compares the
complete revised per-root longest-line vector, separately from playing equality.

Nineteen draft controls pass, including omitted Black replies, null targets,
wrong successor boards, wrong initialization/continuation, differing labels
and differing successor memories for the same physical move. The frozen
`paired-comparison-v1` snapshot includes this exact checker, both independent
selectors, pinned author source/binary and the complete independent root data.
It is committed before isolated full execution. Every mismatch will be retained
in machine-readable form; an exact all-state regeneration command accompanies
the counts. A divergent original-selector walk will stop pairing unmatched
branches, retain the differences and make no complete-equivalence claim.

## Complete paired-policy comparison

Frozen checker commit `accaafd` precedes both executions. The checker raw
SHA-256 is `88b68b69e5c417ae2ac5923654643fd3115f99c4e366fb58f6009334e7d5e9b4`
(LF bytes). All 19 controls pass in the separate network-isolated execution.
Both comparison processes exit zero with all source bytes unchanged; execution
records retain exact argv, committed source identity and original logs.

| Coverage | Revised independent selector | Original independent selector |
| --- | ---: | ---: |
| Actual initial states compared | 175,168 | 175,168 |
| Paired White states/candidate sets | 312,272 | 298,540 |
| Paired Black states/candidate contexts | 358,032 | 323,896 |
| Legal Black replies / actual successor memories compared | 1,398,952 | 1,251,864 |
| Author method states covered, of 260,160 | 260,160 | 246,428 |
| Retained mismatching White-state records | 0 | 19,308 |
| Per-root longest lines compared | 175,168 | unavailable for failed original |
| Complete policy equivalence reported | yes | no |

The revised walk exhausts its queue, covers the entire pinned author graph,
has zero mismatch counts and leaves no unpaired candidate contexts. Raw paired
state count exceeds author state count because distinct actual independent
memories are retained even where default scans/forced axis choices normalize
equivalently. Board comparison concerns piece placement and side to move;
path history and halfmove limits are verified by the separate independent full
measurement. No history-dependent move policy is introduced here.

The original selector has 20,208 extra candidate contexts, 18,856 missing
contexts and 20,208 rook-loss replies/invalid post-capture phase-two memories.
These are issue occurrences, not distinct failing starting positions. It stops
pairing divergent branches rather than repairing them, so its author-state
coverage is incomplete and it has no complete-equivalence verdict. Revised
longest-line values are used only to enumerate its root universe, never as its
unavailable original per-root measurement.

Evidence: [controls](evidence/gemini-krk-half-review-2026-11-01/paired-controls/collection.json),
[revised summary](evidence/gemini-krk-half-review-2026-11-01/paired-revised/work/paired-results-revised/comparison-summary.json),
[original summary](evidence/gemini-krk-half-review-2026-11-01/paired-original/work/paired-results-original/comparison-summary.json),
[revised integrity](evidence/gemini-krk-half-review-2026-11-01/paired-revised-integrity.json)
and [original integrity](evidence/gemini-krk-half-review-2026-11-01/paired-original-integrity.json).
The revised mismatch file is empty by design. The original retains every
mismatch losslessly compressed. Each summary gives an exact argv regenerating
all White/Black pair records; matched records were counted but not stored.
The integrity validator verifies transport bytes, counters and every retained
mismatch against the summary; it does not independently prove chess equivalence.
At that checkpoint Gemini was to inspect these frozen outputs and the
coordinator checker for its final code-aware assessment; that assessment is
completed below. Coordinator instrumentation is not a second AI.

## Final assessment, factual erratum and completion

Gemini's [final diagnostic assessment](evidence/gemini-krk-half-review-2026-11-01/final-assessment-v1/work/final-comparison.md)
and [structured findings](evidence/gemini-krk-half-review-2026-11-01/final-assessment-v1/work/final-findings.json)
accept complete core-policy equivalence for the separately revised selector
and refuse equivalence for the original. The external process exits zero
without a provider error event, and all prior inputs/author source remain
unchanged. The source-checked machine counters match the comparison summaries.
All 24 hashes in its final-access table match the actual files, as recorded by
the [access integrity check](evidence/gemini-krk-half-review-2026-11-01/final-assessment-access-integrity.json).

The assessment nevertheless contains factual prose errors. It was committed
unchanged in `af7a9c7` before asking for a separate
[factual erratum](evidence/gemini-krk-half-review-2026-11-01/final-erratum/work/final-erratum.md)
and [structured corrections](evidence/gemini-krk-half-review-2026-11-01/final-erratum/work/final-erratum.json).
The erratum preserves both verdicts and corrects the guard API signature,
mislabelled issue occurrences as distinct starts/crashes, wrong cage depths,
conflated Ka8/Kb8 positions, an invented readiness-file edit, claimed hardcoded
graph-hash validation and an inaccurate opposition explanation. The actual
guard is `is_guarded_by_white_king = (wk is not None and dest in board.attacks(wk))`.
The comparator computes/reports graph SHA-256; it validates the pinned binary,
runtime ID, graph source/references and process exit rather than a hardcoded
expected graph digest. Neither instrument repairs the other: measurement and
comparison have separate controls and retained versions.

One statement in the erratum is explicitly **not accepted**: further independent
reviews are not merely optional suggestions for scientific publication. The
project's exact-candidate, two-other-AI and further-round requirements remain
publication blockers until satisfied. Human practice is not mandatory under
Daniel's policy, and human usability remains untested. Gemini has no authority
to revise that policy. Its optional extended-material suggestions are outside
the stated KRK domain and create no additional task requirement.

Final dispositions, preserving the original allegations:

| Finding | Disposition |
| --- | --- |
| G1, alleged corner stalemate | Retracted chess error: Kb6 does not attack b8. With Ka8, 2.R5 Kb6 ...Kb8 Rh8# is legal. The different Kb8 starting board uses 2.R6 Rg7. |
| G2, absent 2.R0/2.F0 | Core-excerpt scope issue; the full candidate contains the optional switches. No missing core rule demonstrated. |
| G3, restricted king-approach definition | No undefined application in complete reached play after higher priorities. No extra player safeguard adopted. |
| G4, rook-only phase one | Confirmed design observation; universal success supplies no failure witness. |
| G5, opposition-check capture risk | No reached capture in complete revised play or paired replies; no added safety condition adopted. |
| G6, wording/player burden | Analytical recommendations and obligations inventory, not human validation or adopted wording changes. |
| T1, measurement harness defects | Retained versions and controls document fixes; revised suite 24/24 plus cache control, separate paired suite 19/19. |
| T2, independent king-guard defect | Original fails; separate pre-author code revision fixes the mismatch with the already-written king guard. |
| T3, reporting/provenance errors | Original reports preserved, separate errata and source checks govern. Unsupported policy claims rejected. |
| First comparison prototype | Preserved but rejected as complete proof; full mode never run. Replaced by the actual-memory paired walk. |

The frozen [player-obligation audit](evidence/gemini-krk-half-review-2026-11-01/first-stage/work/usability.md)
is a prediction. Obligations include phase entry and named continuations,
separate depth minima/ties, rook destination attack/king guard, empty edges and
safe corners; then direction memory, priority order, hypothetical tightening,
rook threat, opposition, recomputed approach square, target arrival/already-on-
target and waiting-edge cases. Ties and goals after Black's actual reply are
covered by the full independent execution. Explanatory exit states, king-outside
geometry and already-on-target consequences add no player checks. No additional
global stalemate, target or safety filter has been adopted. The optional wording
suggestions remain recommendations for consideration in a later review round.

This completes Daniel's requested Gemini diagnostic review of this pinned core
candidate. The permanent evidence can stand without correspondence folders.
All new compiled-binary execution here used Linux through WSL; no new native
Windows execution result is claimed. The optional optimization, another AI's
review and the required further round remain outside this completed request.
No release, archival deposit or readiness announcement follows.
