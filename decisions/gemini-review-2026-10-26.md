# Gemini written-first review, 2026-10-26

Instruction commit: `2d007c8e884efe8bca06291231c2d8e6636bd5e8`.
Instruction-associated runtime identity: `228c59ff10688b16`, not supplied to
Gemini. Later author-code comparison target: `8778492`, identity
`e4e7d81c5b593e36`; no author source or result has yet been supplied.
This is development review work, not a release/readiness verdict.

Daniel selected Gemini for KQK half-board and quarter-board and initially
requested **Gemini 4 Argon, high effort**, with no Flash fallback. Both first readings
use model ID `gemini-4-argon-high` and explicit high effort through official
Antigravity CLI 1.4.7. Binary SHA-256:
`40349135371a8ed1f1af1e9f8b741de99174ae9fce6380b96c2d1f543480af7a`.
The [allocation record](review-allocation-2026-10-26.md) describes setup and
Daniel's cancellation of the separate, unused Grok reading.

## Isolation and interrupted connections

Each Gemini review has its own fresh profile, project, context and filesystem/PID
namespace under WSL. Initial inputs are exactly its written instructions and
generic first-reading prompt, plus standard programming tools and read-only
python-chess 1.11.2 for ordinary mechanics. Neither sees the author checkout,
Windows files, another method's workspace, Claude/Grok material or prior results.
Only the sign-in token was copied into each profile; credential files are never
retained in evidence. API networking is shared, URL/MCP tools are denied and
retrieving project material is prohibited. This is not network isolation.

The first large half-board turn hit repeated five-minute stream-idle timeouts
before writing reports. Resuming the same context in smaller turns produced the
written account, independent source and games. The quarter-board used smaller
turns from the start. Provider results repeatedly say `ERROR`, specifically
"The stream was interrupted. Please continue the task you were working on",
although coordinator processes exit zero and the requested artifacts are saved.
Both statuses and original responses are retained. No clean provider completion,
quota diagnosis or underlying transport cause is invented.

The snapshots preserve public prompts, source/tool calls and results from the
provider transcript, with its `thinking` fields omitted. Each manifest records
the private original's raw hash, the public transcript hash, omissions and any
account-email replacement. Credential profiles and conversation databases are
excluded. These public exports are not claimed byte-identical to the originals.

## Initial first-stage artifacts received

- [Half-board snapshot](evidence/gemini-review-2026-10-26/kqk-half/reading/manifest.json):
  written account, unchanged independent `selector.py`, API guide, five presented
  games, raw outputs, usability predictions, access account and trace.
- [Quarter-board snapshot](evidence/gemini-review-2026-10-26/kqk-quarter/reading/manifest.json):
  written account, unchanged independent `kqk.py`, API guide, five presented games,
  original trials, usability predictions, access account and trace.

These are received first-reading artifacts, not exhaustive verification. The
coordinator's separate mechanics replay does not import either selector or
establish candidate completeness. It checks initial-position validity, recorded
FENs, legality of every recorded candidate/move/reply, and terminal checkmate.

Four presented games per method replay legally. Half-board's Game 4 starts at
`8/1k6/8/1Q6/K7/8/8/8 w - - 0 1`, where Qb5 already checks Kb7. Quarter-board's
presented ZA1 example starts at `k1K5/8/8/3Q4/8/8/8/8 w - - 0 1`, where Qd5
already checks Ka8. Both are illegal White-to-move starts and cannot count as
legal example games. Two unselected quarter-board raw trials also start with
Black already checked. The examples are retained as received; Gemini has been
asked for a separate errata/supplement using only this ordinary-chess feedback.
Neither playing method nor independent selector is being repaired.

The quarter-board reading's initial R1 double-choice example was independently
rejected by Gemini during its games stage: `k7/8/2Q5/8/8/8/8/7K w - - 2 2`
already has Black in diagonal check. The coordinator confirms that rejection;
the legal recorded line has one R1 move. The initial report and rejected trial
remain unchanged, with the later qualification retained. This is a rejected
review counterexample, not an adopted method finding.

The original replay helper first failed on an absent terminal Black-reply field;
its next version stopped at the first illegal start. The retained third version
collects all such starts and reports legal games separately. These are parser/
reporting revisions of a coordinator sample check, not changes to a method or
an exhaustive harness. No full-domain measurement has started. Complete the
example errata, retain the exact measurement harness in Git before executing it,
then freeze results before author-code comparison.

## Example errata completed

The [half-board supplement](evidence/gemini-review-2026-10-26/kqk-half/reading-supplement/manifest.json)
and [quarter-board supplement](evidence/gemini-review-2026-10-26/kqk-quarter/reading-supplement/manifest.json)
retain separate errata, access supplements and legal replacement games. Every
original first-stage file is byte-identical to the snapshot in `d5dcd66`;
neither independent selector nor initial finding was rewritten. The only
additional input was the coordinator's mechanics feedback about each
reviewer's own games, not an author solution or result.

The corrected five-game selections independently replay to legal checkmate.
Half-board lengths are 5, 11, 8, 14 and 10 White moves; quarter-board lengths
are 10, 1, 4, 9 and 17. All reported candidates in those examples are legal.
The coordinator replay result and checker identity are retained separately.
This does not establish candidate completeness, all-start termination or
instruction compliance. Provider results still report stream interruption;
the saved artifacts and that limitation remain explicit.

The next authorized step is generic measurement-harness preparation with
all original and supplemental first-stage files mounted read-only. A second
Git checkpoint is required before full execution. Author code remains absent.

## Half-board measurement harness prepared

The [half-board preparation](evidence/gemini-review-2026-10-26/kqk-half/measurement-preparation/manifest.json)
retains the exact harness, controls, previous versions/failures, independent
start count, limited smoke output, plan, readiness declaration and access
addendum. First-stage source remains unchanged and read-only. The final
harness raw SHA-256 is
`1a44132e1d2ff02b1ee26fcd17a91c275d82e1894d6373e42cdd68c863abc57e`.
The readiness declaration states that a full run has not started. Its two
identical copies are both retained.

Eight controls report success. The explicitly limited six-start smoke reports
mate under all choices at those starts, maximum 45 and mean 19.5; these are
not full-domain figures. The independently enumerated legal start count is
144,508. The coordinator will rerun controls against the exact committed source
before the first full run, without another AI call, in a network-isolated WSL
namespace containing only the reviewer workspace and standard OS. Source and
preparation files are read-only, no authentication profile or author checkout
is mounted, and source hashes are checked against Git before and after. There
is no time limit; a five-GiB address-space limit protects the notebook, and any
resource failure must be reported as incomplete rather than as a method result.

One preparation-document error is recorded rather than adopted: the plan's
starred-rule list includes ZA1/ZA2, although ZA1 is unstarred and ZA2 does not
exist here. The executable audit uses the frozen selector's actual candidate
flags, not that prose list. No instruction or candidate filter was changed.
The quarter-board harness preparation is still running.

## Quarter-board preparation and coordinator execution correction

The [quarter-board preparation](evidence/gemini-review-2026-10-26/kqk-quarter/measurement-preparation/manifest.json)
is also frozen before full execution. Its final harness raw SHA-256 is
`268ea4adb428ecc04155949322dd64813e6a556dae145e66e6d4abad633e355a`.
It retains six passing controls, limited 25-start smoke outputs for each
harness revision, prior failed controls, readiness and access accounts. Both
readiness declarations state that no full-domain run has begun.

The first half-board coordinator attempt stopped during controls because the
checker writes a fixed output filename that had been preserved read-only.
The [original attempt](evidence/gemini-review-2026-10-26/kqk-half/coordinator-execution-blocked/execution-access.json)
and logs are retained; no full traversal started. Runner v2 maps that control
output alone to a fresh capture and leaves the original preparation file intact.
It also faithfully handles quarter-board's planned stdout/stderr redirection
without passing shell redirection tokens as Python arguments. These are runner
changes, with no method or harness source edits. Full runs will be sequential
and their fresh control outputs will identify the exact committed source.

## Per-start reporting follow-up

The second half-board coordinator attempt used exact committed source from
`1113a92c9f10e01b97341f210afe9e868e9e8795`. Its eight controls passed and
start enumeration completed, but the planned full command requested
`--save-per-start`, which its harness did not implement. Argument parsing
rejected the command before traversal. The [original attempt and outputs](evidence/gemini-review-2026-10-26/kqk-half/coordinator-execution-cli-rejected/manifest.json)
are retained. This is a reporting/command defect, not a chess-method result.
Quarter-board's preparation also lacks per-start output.

Daniel briefly stopped work because of usage credits, then explicitly resumed.
Both same-context Argon High sessions are now revising generic reporting only:
retain a row for every start, including failures, and an exact integer sum and
denominator for successful starting lengths. Original preparations and failures
remain frozen. Selectors, playing instructions and traversal semantics must stay
unchanged. The revised harnesses require another Git checkpoint before full
execution. Author code and results remain unavailable to both reviewers.

Both [half-board](evidence/gemini-review-2026-10-26/kqk-half/measurement-preparation-v2/manifest.json)
and [quarter-board](evidence/gemini-review-2026-10-26/kqk-quarter/measurement-preparation-v2/manifest.json)
reporting revisions are retained. The coordinator inspected both diffs:
enumeration, selectors and recursive evaluation are unchanged. Additions concern
per-start serialization, output handling, exact sums and command-line parsing.
Revised harness raw hashes are respectively
`152756b385e9b7ed894342ab4d6d8a9b5c2d55d961d9f3b3be7ea2b866b64c95`
and `71042fa813eb8fa758e34834c38d60072f18b4e419d48fe6534ea6985815839d`.
Controls now also exercise reporting on success and failure. Provider responses
again end with stream-interruption errors despite saved artifacts; that limitation
remains. Executor v3 redirects the reporting control's fixed sample output to a
fresh capture as well as preserving the original control summary. No original
preparation output is overwritten during execution.

## Half-board full attempt: incomplete because of memory

The coordinator ran the revised half-board harness from `bfee5fb`, with fresh
passing controls and all inputs verified against Git. It saved 41,810 per-start
records, then exhausted the five-GiB address-space allowance while extending a
cached subtree's reachable-board set. Python reported `MemoryError`; process
exit was 1, and no final summary exists. [Original logs and partial records](evidence/gemini-review-2026-10-26/kqk-half/measurement-execution-v3/manifest.json)
are retained. All committed inputs remained unchanged. This is incomplete
measurement, not a failure of the playing method; all-start statistics remain
undefined. The execution metadata's child-RSS figure describes the namespace
wrapper, not the Python grandchild, so it is not a valid peak for the traversal.
A separate, frozen generic cache revision is needed before another full attempt.

Quarter-board's same-source attempt also exhausted the allowance, after 17,428
completed starts, while joining cached reachable-board sets in `_dfs_white`.
Its [original partial records and merged output](evidence/gemini-review-2026-10-26/kqk-quarter/measurement-execution-v3/manifest.json)
are retained with exit 1 and unchanged inputs. Neither incomplete attempt
supports all-start figures. Both reviewers are being asked for a conservative
between-start cache-eviction revision, with limited original-versus-revised
output comparisons, before another source freeze and full attempt.

## Half-board bounded-cache preparation

The [separate cache preparation](evidence/gemini-review-2026-10-26/kqk-half/measurement-preparation-v3/manifest.json)
retains harness raw SHA-256
`e3de989e7b9f2003a59856c5181f5e5ce1a54f09cc1895a6be1bfd2df608f16a`.
Its recursive traversal is unchanged. It clears reusable caches only after a
completed start, at a 15,000-entry threshold; a separate compact set preserves
the distinct-state count. Ten controls pass, including identical semantic
summaries and per-start rows with forced eviction, and identical mixed-failure
results. The limited comparison reports four evictions and 847 distinct states
under both policies. This validates the cache revision on controls, not the
whole method. A new full attempt uses distinct output filenames and the same
five-GiB allowance. Original failed execution and sources remain retained.

Quarter-board's [cache preparation](evidence/gemini-review-2026-10-26/kqk-quarter/measurement-preparation-v3/manifest.json)
is retained but is **not being executed as a full audit**. Gemini identified
that its pre-existing memo stores local starred-rule/continuation events without
all descendant events. A winning ancestor's cache hit can therefore omit a deeper
warning. This affects measurement completeness, not the frozen playing selector.
A separate generic audit correction and descendant-event negative controls are
required before full execution. The earlier trace-comparison control failure is
also retained: cached trace FENs carry their original trailing move counters;
positions, moves, rules and formatted games match on the revised small controls.
No change to either playing method is adopted.

## Corrected quarter audit; provider quota interruption

The [separate audit correction](evidence/gemini-review-2026-10-26/kqk-quarter/measurement-preparation-v4/manifest.json)
refuses to memoize a subtree containing any local or descendant starred-rule or
continuation event. Candidate selection and chess traversal are unchanged. Eight
controls pass. The new control demonstrates that the old harness loses each
descendant warning on a subsequent start, while the corrected harness retains
both kinds and matches traversal without cross-start reuse. Failed intermediate
controls, sources, the correction report and limited smoke outputs are retained.
Cached witness FEN move-counter metadata retains its earlier stated limitation.

Gemini then stopped with CLI exit 3 and provider HTTP 429, **Individual quota
reached**, before completing its readiness declaration and final access addendum.
No further Argon calls or Flash fallback are being attempted. The coordinator
added separately labelled readiness/access metadata without editing Gemini's
selector, harness or controls. Original stale readiness files and the complete
interrupted public trace remain retained. This is not a completed Gemini
assessment or access attestation. After committing the corrected source, local
coordinator measurement can proceed without further model usage; Gemini's final
assessment and author-code comparison remain pending. No author source/result
has been exposed to either Gemini context.

Daniel subsequently authorized continuing with Flash High and requested a
reusable instruction for future reviews. The installed Windows and isolated
Linux CLI inventories both identify that option as `gemini-3.8-flash-high`, not
the requested name "F4". Daniel explicitly confirmed that available option.
Both same-context handoff checks now request `gemini-3.8-flash-high` with
explicit high effort; their existing artifacts and measurement directories are
read-only. The first readings and selectors remain Argon-derived. The continuation
will be labelled with its model and stage, not presented as a new independent
reading or attributed entirely to Argon. The local full runs continue meanwhile.

The [quarter-board Flash handoff](evidence/gemini-review-2026-10-26/kqk-quarter/flash-handoff/manifest.json)
is retained. Flash checked the saved source, audit-clean memo invariant and
controls, and accepted the cache/audit correction without changing source. It
noted vestigial empty-event replay loops and the already disclosed cached-FEN
counter metadata. Its broad conclusion and resource estimate are code-inspection
opinions, not full-domain evidence or a measured worst-case memory bound. The
full CPU run was still active. No complete measurement, candidate-equivalence
or learner-usability verdict is inferred from this handoff.

## Final stop and received results

Daniel explicitly requested a full stop, followed by consolidation of existing
instruction findings. No further model call, assessment, comparison or traversal
is authorized by that request. All local model and measurement processes are
stopped; nothing is scheduled to resume.

The [half-board completed execution](evidence/gemini-review-2026-10-26/kqk-half/measurement-execution-v4/manifest.json)
uses exact source from `166181d`, exits zero, and reports all 144,508 starts
mating under every choice and reply, maximum 47 White moves, exact sum 2,782,948
and mean `99391/5161` (19.258090). No chess failure, repetition, gap, star or
continuation flag is reported. Existing-output validation confirms distinct legal
starts, arithmetic and the legal 47-move witness; it is not a separate instruction
derivation. Original summaries, logs and per-start rows are retained.

The [quarter-board interrupted execution](evidence/gemini-review-2026-10-26/kqk-quarter/measurement-execution-v5/manifest.json)
uses exact corrected source from `b30002d`. The coordinator sent an interrupt at
Daniel's request; exit 130 is a user stop, not a method failure. It saved 108,231
starts with no reported failure or audit flag. The remaining starts and all-start
statistics are unmeasured. Both executions confirm their committed inputs
unchanged. The snapshots also capture handoff documents created while the CPU
jobs ran; those documents were model outputs, not generated by the CPU harness.

The [half-board Flash handoff](evidence/gemini-review-2026-10-26/kqk-half/flash-handoff/manifest.json)
is also retained. Its claimed active-run commit `ced4899` is not the provenance
verified by the coordinator: the actual execution source commit is `166181d`.
The suite has ten controls, including control 4b; earlier coordinator references
to nine were a count error and are corrected here. Frozen prompts and reports
are preserved unchanged. Neither Flash handoff is a final measurement assessment.
Neither Gemini review reached author-code comparison or received author source.

The [consolidated instruction findings](received-review-findings-2026-10-26.md)
separate the five directly received reviews, the iMac coordinator's seven
summary-level reviews, real wording uncertainties, unreachable cases, and
incorrect reviewer/tool claims. They adopt no playing change.
