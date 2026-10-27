# Claude instruction review, 2026-10-26 — in progress

Instruction snapshot: `2d007c8`, runtime source identity `228c59ff10688b16`.
Later code-comparison target: `8778492`, runtime source identity
`e4e7d81c5b593e36`. These are development materials, not a readiness verdict.

Daniel requested a fresh Claude review of the written methods, followed by code
comparison. The reviewer is Anthropic's `claude-opus-5-5`, through Claude Code
2.1.310, with effort explicitly set to **high**. Claude previously contributed
to this project; this run uses a fresh process and isolated inputs, rather than
claiming that the model or provider has never seen the project.

## Inputs and isolation

The initial inputs are the committed staged-review builder's `prompt.md` and
`instructions.md`, exported at `2d007c8`. Definitions and playing instructions
are included; explanations, examples, project code, tests, history, earlier
reviews and measurements are not. Each method has a separate empty workspace,
configuration directory and fresh CLI context. No author clarification is
provided. The mandatory order is KRK half-board, KRK quarter-board, KQK knight
approach, KQK half-board, KQK quarter-board.

The Linux CLI runs in a Bubblewrap filesystem and PID namespace under Ubuntu/WSL.
The author checkout, earlier verification checkout and persistent Claude home
are absent. Only operating-system dependencies, the official CLI, a fresh
configuration directory, the review workspace and the generic python-chess
mechanics library are available. Bare/restricted mode disables automatic
project/user instruction loading; MCP and web tools are disabled. The process
shares networking for the Anthropic API: this is not a network-denial sandbox.
The prompt and tool restrictions also prohibit fetching project material.
The original structured conversation/tool trace is retained.

The CLI binary SHA-256 is
`b73676430af12f97316a798b8371f81d640f90a58bdcb8f3ce56a835bb47df56`.
Credentials are forwarded through the process environment; their values are
excluded from retained evidence. Each stage's manifest records raw file hashes.

An initial setup attempt failed on DNS before any reading or model tool use.
After correcting the namespace's resolver mount, the successful first reading
started fresh. The generic chess library was copied into the first method's
workspace during setup because the empty home hid the installed package; its
version and original file hashes are recorded and checked unchanged. Later
methods use a read-only mount of the same generic package. Neither arrangement
supplies method-specific code.

Daniel authorized pulling the test repairs during this review. All five complete
instruction documents and all exported initial-input bytes are unchanged between
`2d007c8` and `8778492`. Runtime-source edits exactly match rustfmt output on
the old files. The later comparison packets therefore target `8778492`; the
original first-reading inputs remain unchanged.

## Progress and retained evidence

| Method | First reading | Full measurement | Author-code comparison |
| --- | --- | --- | --- |
| KRK half-board | Frozen; evidence below | Frozen Pro assessment and independent re-check complete | Complete on reachable domain; 0 mismatches |
| KRK quarter-board | Frozen; five local games mate | Completed local assessment and separate full-domain rechecks frozen | Local comparison running |
| KQK knight approach | Complete, frozen cloud commit and downloaded source bundle | Both independent readings complete; all 144,508 starts mate, maximum 33 | Cloud comparison running |
| KQK half-board | Pending | Pending | Pending |
| KQK quarter-board | Pending | Pending | Pending |

The [KRK half-board snapshot](evidence/claude-review-2026-10-26/krk-half/stage-one/manifest.json)
retains the reading, independent selector, five games, usability predictions,
access account, small checks, exact inputs and complete CLI trace. It was frozen
before measurement or author-code access. The local smoke sample is not
full-domain verification. The reading records unresolved reachability and wording
questions, including a possible B1 stalemate in a constructed phase-one state;
the reviewer explicitly has not established that this state is reachable.
These remain first-reading findings until the later stages establish scope.

No adopted instruction or production controller is changed by this review.
AI usability opinions are predictions, not evidence of actual human learners.

## Interruption during measurement preparation

At 2026-10-26 04:01:56 UTC Anthropic stopped the second CLI process with
`billing_error`: **Credit balance is too low**. The CLI exited 1. There is no
existing subscription login available when the API key is removed from the
Windows CLI's authentication-status check. No repeated paid call was attempted.
The other four methods have not started; this first review is not complete.

The [partial measurement-preparation snapshot](evidence/claude-review-2026-10-26/krk-half/measure-prepare/manifest.json)
preserves all files and the original trace, including earlier failed controls
and successive harness versions. The frozen selector remains byte-identical.
The latest harness is v4, raw SHA-256
`7cc28b63fb385b7400408658d0da0da15824105bb6d07e5ce9653dec021f530a`.
Its control source is
`29b722cc56f1954f3b6d81aa86daf3f60a225b1f73b3b78c0104940ff6a0f65e`.
The retained v3 and v4 control runs pass 121 checks; the v4 command-line smoke
runs also end successfully. These are harness controls, not full-domain results.
Claude did not finish the requested measurement plan or access addendum before
the billing interruption. The process metadata and tool trace retain the actual
access evidence; they do not turn this interrupted stage into a completed review.

## Coordinator execution of the frozen independent harness

After preserving the interrupted preparation in `e2c788f`, the coordinator ran
that exact v4 harness and selector without changes, under Ubuntu/WSL, from
04:06:29 to 04:07:20 UTC on 2026-10-26. The separate filesystem/PID namespace
also had networking disabled and no author-code or previous-build mount.
All supplied files were mounted read-only and verified unchanged afterwards.
There was no further AI call. This is coordinator-run measurement of Claude's
frozen independent code, not Claude's completed measurement report or comparison.

| Indicator reported by frozen v4 | Result |
| --- | --- |
| Legal starts, independently enumerated geometrically and with python-chess | 175,168; identical sets |
| Starts mating under every permitted White choice and Black reply | 175,168 |
| Longest permitted line | 47 White moves |
| Mean of per-start longest lines | 21.982188527584945 |
| Sum of per-start longest lines | 3,850,576 |
| Board-and-memory states / edges | 382,496 / 640,464 |
| Gaps, empty choices, selector errors, illegal moves | 0 affected starts |
| Stalemate, rook loss, cycle, threefold, fifty-move failure | 0 affected starts |
| Terminal/continuation mismatch, non-mating mate claim | 0 affected starts |
| Starred-rule zero/multiple-move violation | 0 affected starts |
| Witness-generation errors | 0 |

The [measurement snapshot](evidence/claude-review-2026-10-26/krk-half/coordinator-measure/manifest.json)
retains original summary/findings JSON, per-start CSV, witness report, raw
stdout/stderr, command and execution metadata. The longest PGN is extracted
verbatim from the original summary, with that derivation recorded. The original
in-memory graph was not saved by the harness; it can be reproduced by the
recorded command. The exact source, controls and launcher are retained alongside
the first-stage evidence; this is not an attempt to recreate an original log.

The run uses Python 3.14.4 and python-chess 1.11.2. It covers actual board-history
repetition on both turns, keeping distinct method memories, and a half-move clock
starting at zero. It reports no possible second or third board occurrence on a
permitted path. The earlier constructed B1 stalemate is not encountered by this
full-domain run of the frozen interpretation. Original wording and alternative
reading questions are preserved rather than declared resolved from mating alone.

Claude had not assessed these results or compared its selector with the author
code when this run was recorded. The next methods remained unstarted. No
readiness verdict is made.

## Resumed using Claude Pro

Later on 2026-10-26 Daniel clarified that his Claude Pro allowance was available.
The earlier API-key billing rejection did not establish that his subscription
allowance was exhausted. A fresh minimal request with the existing API key still
received the same low-credit response; the two billing routes must be kept
distinct.

Daniel completed the normal Claude Code subscription sign-in. With the API key
removed from the child process, the official CLI now reports `authMethod:
claude.ai` and `subscriptionType: pro`. An isolated, tool-free Opus 5.5 probe
successfully returned `OK` through that login. No credit purchase or persistent
API-key setting change was made.

Further review stages use the Pro login at high effort, with a separate empty
workspace and credential-only configuration for each stage. The child environment
is cleared, so the API key is unavailable. `--bare` is omitted because it ignores
subscription OAuth; restricted mode, empty settings sources, disabled auto-memory,
empty home, no prior project/history mounts and disabled MCP/web tools preserve
the input boundary. Authentication material is excluded from all evidence.
The original API-authenticated inputs, reports, sources and interruption remain
unchanged. CLI cost fields in subscription traces are not a statement of separate
pay-as-you-go charges.

KRK half-board's measurement assessment has resumed in a fresh Pro-authenticated
context using only its own frozen reading, selector, harness and coordinator-run
outputs. Author code is still withheld until this assessment is frozen.

## KRK half-board assessment frozen before comparison

The [Pro assessment](evidence/claude-review-2026-10-26/krk-half/pro-measure-assess/work/measurement.md)
and [stage-two access addendum](evidence/claude-review-2026-10-26/krk-half/pro-measure-assess/work/access-stage2.md)
are frozen in `1d77d27`, with all scripts, data, logs, exact inputs and CLI trace.
Claude verified all 273 supplied files unchanged. It added a separate graph
builder and different cycle/repetition algorithms, independently enumerated
starts a third way, and reproduced v4. The separate re-check agrees on every
per-start row: 175,168 successes, maximum 47, mean 21.982188527584945, no failure,
continuation or per-rule starred-move violation. Its optional alternative-reading
analyses are separate from this frozen method and are not adopted changes.

The report retains wording questions rather than claiming instruction confirmation.
In particular it leaves an alternative reading of the wait rule's "inward"
unmeasured. The original first reading remains the source for distinguishing
actual interpretation difficulty from possibilities listed for completeness.
No code-equivalence verdict has yet been made.

The coordinator omitted the original run's stdout/stderr, derivation manifest
and interrupted preparation trace from the assessment workspace. The report
therefore describes them as unretained or unknown. They were actually retained
in the earlier permanent snapshots; that is an input omission, not lost evidence.
Those original files are now supplied as explicitly labelled additional
provenance inputs for a separate reconciliation during comparison. The frozen
assessment is preserved unchanged. The manifest identifies the coordinator's
verbatim extraction of `longest.pgn` from `summary.json`.

Only after this freeze did the comparison stage receive the author source at
`8778492`. Comparison is now running through Pro at high effort. Remaining methods
have not started, preserving the agreed order.

## KRK half-board comparison completed

The [comparison report](evidence/claude-review-2026-10-26/krk-half/pro-compare/work/comparison.md),
[machine-readable summary](evidence/claude-review-2026-10-26/krk-half/pro-compare/work/comparison/comparison-summary.json),
access addendum, original logs, source versions, controls and full per-state file
are frozen before the second method starts. The large per-state file and graphs
are retained as lossless gzip, with original and stored hashes in the snapshot
manifest. Reproducible build outputs and authentication material are excluded.

The comparison reports complete equivalence from all 175,168 legal starts over
382,496 paired states: 312,368 White candidate sets, 358,128 paired White choices,
70,128 Black reply sets, 282,336 replies and 282,840 successor memories including
terminal mates. All per-start longest lines agree. Mismatch count is zero. An
adapter using only the author's public API agrees with the unmodified compiled
CLI graph over all 241,840 author states and 1,097,816 exported edges; the runtime
source identity is `e4e7d81c5b593e36`. All eight deliberate-fault controls pass.
The source and all supplied files were checked unchanged. Build validation was
under Ubuntu/WSL, not native Windows. An explicit gcc linker overcame the sandbox's
missing `cc` alternative; no source change was required.

This is equivalence on histories permitted by the method from legal starts,
not on arbitrary manually constructed method memories. The report preserves
latent differences outside that domain and identifies the original first-stage
uncertainties separately from alternatives listed for completeness. There is no
new reachable playing defect. Its wording/usability questions remain discussion
items; code agreement does not establish human usability or one possible reading.
No instruction or controller is changed.

The [provenance reconciliation](evidence/claude-review-2026-10-26/krk-half/pro-compare/work/provenance-reconciliation.md)
records that the original run logs and interrupted trace were retained but omitted
from the assessment workspace, and identifies the coordinator's longest-PGN
extraction. The frozen earlier assessment remains unchanged.

KRK quarter-board's first reading has now started in a fresh Pro-authenticated
workspace containing only its two initial input files. It cannot access this
first method's code, reports, results or author source.

## KRK quarter-board first reading frozen

The [first reading](evidence/claude-review-2026-10-26/krk-quarter/pro-reading/work/reading.md),
independent source, five games, usability predictions, access report, exact
inputs and full trace are frozen in `8c2ef44`. Its local games mate in 24, 16,
4, 8 and 3 White moves. These are examples, not a full-domain result.

The report records F1–F13. It has no reached continuation mismatch or instruction
gap in its local checks. Its open questions concern a repeated B4 lookup after
the pieces cease sharing a line, a constructed C2 stalemate, one-line cage
classification, second steps and phase preconditions, plus the interpretation
and player burden of the delegated mate-within-three task. Reachability and
full-domain outcomes have not yet been established. The original source and
findings remain unchanged while a generic exhaustive harness is prepared.
Author code is still unavailable to this reviewer.

## Pro session limit during KRK quarter-board measurement preparation

On 2026-10-26 the Pro-authenticated process returned:
`You've hit your session limit · resets 10:10am (UTC)`. This is the subscription
session limit, distinct from the earlier API-key credit rejection. The announced
reset is 11:10 on 2026-10-26 in Daniel's Europe/Zurich timezone. No API billing
fallback or credit purchase was attempted.

The [interrupted measurement snapshot](evidence/claude-review-2026-10-26/krk-quarter/pro-measurement-interrupted/manifest.json)
retains the exact source, controls, limited smoke outputs, original inputs and
full trace. Claude had not written its ready-to-commit checkpoint, measurement
plan, final measurement report or access addendum before the limit. No full run
had started. Controls report success; smoke runs cover only the five example
starts and another 48 starts. Their results must not be presented as exhaustive.

The coordinator will retain this exact harness in Git before executing it locally
without changes, as a separately labelled coordinator run. That can produce
measurement evidence without another AI call. Claude's assessment, code comparison
and the remaining three methods still require subscription access to resume.

## KRK quarter-board local full run completed

The coordinator executed the exact source retained in `5d7d846` without changes,
using four worker processes in a separate network-isolated WSL workspace. The
independent geometric start count and the harness's python-chess enumeration both
give 175,168. The full command has no `--limit-starts` option.

| Indicator reported by frozen harness | Result |
| --- | --- |
| Starts examined | 175,168 |
| Starts mating under every allowed choice and reply | 175,168 |
| Maximum per-start longest line | 36 White moves |
| Mean per-start longest line | 24.956932773109244 |
| Completion / limited-run flags | Complete / not limited |
| Chess failures, third occurrence, fifty-move failure | None reported |
| Continuation, exit-state, starred-rule or instruction-gap labels | None reported |

Second board occurrences are possible: the harness reports 166,632 affected starts
on White's turn and 166,248 on Black's turn. A second occurrence is not itself a
draw; no third-occurrence failure is reported. Keep that distinction when reusing
these results.

The [local-run snapshot](evidence/claude-review-2026-10-26/krk-quarter/coordinator-measure/manifest.json)
retains per-start data, chunk statistics, witnesses, original summary, original
stdout/stderr for the independent count and full run, exact commands, timestamps
and source hashes. The coordinator's extraction of the longest PGN is identified.
The original harness discards each chunk's in-memory graph after analysis; those
graphs were not retained, and the recorded command reconstructs them. All supplied
files were verified unchanged after the run. This is a coordinator execution of
Claude's frozen code, not Claude's completed assessment or a code-equivalence
verdict. No author code was supplied to this stage.

## Exact continuation after the Pro reset

Claude's Pro session limit is the current external blocker. Resume its quarter-board
assessment using its own frozen artifacts and the original local-run provenance;
then freeze the assessment before revealing author code. Complete its full paired
comparison before starting KQK knight approach, KQK half-board and KQK quarter-board
in that order, each with fresh first-reading inputs. The retained Pro coordinator
supports this continuation; it must not fall back to API-key billing.

Daniel subsequently requested an out-of-order KQK knight-approach cloud trial.
Its [separate record](claude-cloud-knight-review-2026-10-26.md) identifies the
two-file input bundle, session, model and follow-up attempts. The KRK quarter-board
assessment/comparison remains pending; the other two KQK methods have not started.
No release or learner-readiness claim is authorized or implied.

## Scope after Daniel's reset clarification

Daniel subsequently authorized finishing only the two current assignments:
KRK quarter-board locally and KQK knight approach in the cloud. The latter's
first reading is frozen in `870c07b`; measurement preparation has started.
Local quarter-board assessment has resumed from its own frozen inputs and the
saved coordinator-run evidence. KRK half-board remains fully finished. Do not
start or schedule the unstarted KQK half-board or KQK quarter-board methods.

## Resumed assessments and revised allocation

The [local quarter-board assessment](evidence/claude-review-2026-10-26/krk-quarter/pro-measure-assess/work/measurement.md)
is complete. Its separate full-domain traversal and reachability checks agree
with the saved run: all 175,168 starts mate, maximum 36, mean 23,759/952;
second occurrences are possible but no third occurrence. It preserves wording
uncertainties and process limitations, including the interrupted preparation's
missing plan/ready file and incomplete original control-version provenance.
The assessment was privately frozen before author code was supplied, then
retained in `e2b9f10`. Its local comparison is running against `8778492`.

The cloud knight-approach measurements are frozen in `01393e1`, including both
original runs, all 174 tracked files, the exact Git bundle, raw-results archive
and redacted transcript. Both readings report all 144,508 starts mating,
maximum 33, mean 80,081/5,161, with no reached draw or instruction-compliance
failure. The per-start results are byte-identical. K1 is evaluated after Black
has already brought the queen to knight distance at 3,528 reachable positions
(from 37,520 starts); the literal reading always supplies one move, but the
alternative early-exit reading remains unmeasured. That wording concern stays
open. Only after the measurement freeze did the cloud receive the author source
and start its code-aware comparison. See the [cloud record](claude-cloud-knight-review-2026-10-26.md).

Daniel later revised the other two queen methods' allocation; the
[current allocation](review-allocation-2026-10-26.md) supersedes the earlier
restriction for that new work. Gemini 4 Argon High is coordinated here; Grok
is assigned to Claude Code. The briefly started Grok reading here was explicitly
cancelled and is excluded. No production method has changed.

## KRK quarter-board comparison completed

The [code-aware comparison](evidence/claude-review-2026-10-26/krk-quarter/pro-compare/work/comparison.md)
is complete against committed author source `8778492`, runtime identity
`e4e7d81c5b593e36`. The local Opus 5.5 High process exited successfully before
the coordinator froze its 237 files and structured trace. All 76 pre-comparison
files, including the independent selector and earlier findings, are unchanged.

Every one of the 175,168 starts was explored. The paired traversal contains
461,412 states: 297,960 White states and 163,452 Black states. It compares
705,416 White candidates, 802,824 replies and 1,508,240 successor memories,
including 3,616 finishing-target memory pairs. All mismatch counts are zero.
The per-start longest lines agree between the independent measurement, author
CLI graph and paired traversal: maximum 36, mean 23,759/952. The complete
489,872,193-byte state file is retained losslessly as gzip; the manifest records
its raw hash, stored hash and byte count. A separate verifier re-derives the
comparisons and graph closure from that file. The earlier verifier's list-order
bug and original failed output are retained alongside its corrected successor.
Deliberately changed candidate sets, labels, successor memories, target memories
and gap behavior all produce the expected comparator failures. One initial
control sample was inconclusive and its focused replacement is identified.

The verdict concerns method-reachable histories. Twenty boards with a manually
constructed ordinary memory expose the already reported double-family cage
ambiguity; none is reached from a legal start. The report also identifies inert
code departures from the wording, including omission of the same-corner test in
R2's second step. None changes a reached move. No method correction is adopted.
The original wording and player-burden questions remain discussion items.

Earlier smoke-source versions were reconstructed byte-exactly from retained
tool payloads, and their original control result was reproduced byte-for-byte.
This supplements the frozen assessment's earlier hash-only provenance rather
than rewriting it. Its missing plan/ready file and discarded stage-two graphs
remain explicit limitations. The reviewer's statement that no stage-three
trace was available refers to its own workspace: the coordinator retained the
full structured stream outside that boundary and includes it in this snapshot.
Build and execution validation used Ubuntu/WSL, not native Windows.

Both local KRK reviews are now finished. The Claude cloud knight-approach
comparison and the separately authorized Gemini work remain in progress under
the current allocation. No release was prepared.

## Claude allocation finished

The [cloud knight-approach comparison](claude-cloud-knight-review-2026-10-26.md)
is also complete and retained: both readings compare all 144,508 starts over
405,332 paired states, with zero mismatches. Both local KRK reviews and the
cloud KQK knight-approach assignment are finished. The separately authorized
Gemini reviews of KQK half-board and quarter-board continue, using Argon High
with no Flash fallback and no exposure to these Claude results.
