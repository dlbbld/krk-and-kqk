# Gemini high-level review of KRK quarter-board

Status: corrected v3 verifier frozen and coordinator controls passed;
exhaustive measurement running. Initial text and companion findings are
provisional, not adopted corrections. This is an Argon High review continued
with the approved Flash High fallback after quota exhaustion.

Daniel requested this review on 2026-11-17 after the quick integration check
of the accepted Grok follow-ups. Candidate: `d27452c` on
`codex/post-0.7.0`; runtime source identity: `f22ca3c8c77ccf8d`.
This follows the [high-level procedure](../docs/high-level-review.md), not
the instruction-first publication gate. The source instructions are frozen
for this run; later edits, if any, require a separately identified candidate.

## Inputs

The author graph was regenerated from the candidate's matching release
binary under Ubuntu/WSL. The packet builder checked its identity against
the committed source and prepared 60 input files. The graph remains outside
the reviewer workspace.

The [manifest](evidence/gemini-high-level-krk-quarter-2026-11-17/packet-build/manifest.json)
records the candidate, source hashes, graph identity, packet hashes and
builder identities. The retained packet contains the method document,
explanations, illustrated companion, SVG diagrams and annotated games.
As Daniel approved, its longest-defence section exposes the maximum and
one longest line. The starts and mean remain hidden; the maximum is allowed
only in that section and its game. The prompt discloses this limitation.
No Grok findings, author code, tests or development conversation are supplied.

## Reviewer and isolation

The installed AGY CLI is version 1.4.7. Its current inventory lists
`gemini-4-argon-high`; the launch explicitly requests high effort. The
[provider initialization](evidence/gemini-high-level-krk-quarter-2026-11-17/provider-init.json)
confirms the requested model. No fallback has been used.

A fresh profile receives only the OAuth sign-in token, plus new restrictive
settings. It has no earlier conversations, memories or project data. Only
the input packet and ordinary python-chess 1.11.2 mechanics are supplied in
the isolated workspace. Read-only mounts protect these inputs. Filesystem
and PID namespaces hide Windows mounts, the host home and repository, as
the [probe](evidence/gemini-high-level-krk-quarter-2026-11-17/isolation-probe.json)
confirms. Provider networking remains available; browsing, delegation and
retrieving project material are prohibited. This is not network isolation.
Credentials and private model reasoning are excluded from retained evidence.
The [environment record](evidence/gemini-high-level-krk-quarter-2026-11-17/environment.json)
records the CLI and mechanics hashes.

Local run directory:
`/home/danie/independent-reviews/gemini-high-level-2026-11-17-d27452c-krk-quarter`.
Its `coordinator/status.json` is live; the retained
[status](evidence/gemini-high-level-krk-quarter-2026-11-17/status.json) is a
launch snapshot. The fresh conversation ID is recorded in provider-init.json.

## Execution checkpoints

The [operational prompt](evidence/gemini-high-level-krk-quarter-2026-11-17/launch-prompt.txt)
asks Gemini to save its reading, independent implementation, verification
program, access record, initial text/companion findings and run plan. Bounded
smoke checks and example replay are permitted. It must stop before exhaustive
enumeration so the coordinator can retain exact source with hashes in Git.

The verification requirements include all permitted choices, failure
propagation, both-turn board repetition, fifty-move accounting, audit flags
under cached ancestors, negative controls and incremental progress. These
requirements add no playing instruction and disclose no author results.

After the source freeze and control checks, execute the independent verifier,
freeze its outputs and compare per-start.tsv and reached.tsv with the
author's graph. Obtain Gemini's final assessment from its own frozen results
without supplying the author comparison. Findings remain proposals pending
Daniel's decision.

## Initial checkpoint and verifier audit, 2026-11-17

Gemini finished the first execution at 13:52 UTC (14:52 Zurich), after about
58 minutes. The seven saved artifacts were frozen in commit `b5e8127` before
any exhaustive execution. The
[initial manifest](evidence/gemini-high-level-krk-quarter-2026-11-17/initial-implementation/manifest.json)
records their SHA-256 hashes; every original packet input is unchanged.
The initial access-event record contains tool metadata, not private reasoning.

The coordinator independently reran Gemini's seven self-tests, its companion
checker and its 25-start smoke check in a network-disabled namespace. They
pass: all ten companion games replay, the SVG checker processes all 47
diagrams, and the smoke check caches 8,675 states. These bounded checks do
not establish exhaustive correctness or validate every prose finding.

Inspection found a verification defect and related accounting gaps before
the full run. The retained
[cache control](evidence/gemini-high-level-krk-quarter-2026-11-17/cache-control.json)
uses the six-move position from Gemini's own self-test. Evaluating it with
48 White moves already spent correctly fails the fifty-move bound; then
evaluating it as a fresh start with the same cache incorrectly fails with
no failure category, while a fresh verifier succeeds with length six. This
is a verifier-cache defect, not a finding against the chess method.

The coordinator also identified that global repetition findings were not
fed back into per-start success/exports, empty-choice reached boards could
be omitted, and witness FENs could name a reached position while their move
prefix began at another root. The
[follow-up prompt](evidence/gemini-high-level-krk-quarter-2026-11-17/verification-followup-prompt.txt)
requests a separate v2 verifier and controls addressing these issues.
Gemini must preserve its original artifacts and method selector, and stop
before exhaustive execution for another source freeze. No author results,
Grok findings or intended method resolutions were supplied in this follow-up.

## Quota interruption and approved fallback

The Argon follow-up stopped with provider `RESOURCE_EXHAUSTED` / HTTP 429 at
15:33 UTC (16:33 Zurich), before controls or a readiness report. It left a
partial `verify_krk_v2.py`. That source, the quota error, access events and
hashes are retained in the
[partial snapshot](evidence/gemini-high-level-krk-quarter-2026-11-17/argon-partial-v2/manifest.json),
committed as `54292ec`. All seven original artifacts remained unchanged.
The partial verifier has not produced accepted exhaustive results.

Daniel's standing instruction in the instruction-review procedure approves
Flash High when Argon's quota is exhausted. The installed inventory was
rechecked and still lists `gemini-3.8-flash-high`. At 16:01 UTC (17:01 Zurich)
the same isolated conversation resumed with that model and explicit high
effort; the [provider initialization](evidence/gemini-high-level-krk-quarter-2026-11-17/flash-handoff/flash-provider-init.json)
confirms the switch. The
[handoff prompt](evidence/gemini-high-level-krk-quarter-2026-11-17/flash-handoff/flash-followup-prompt.txt)
preserves the original selector and partial verifier and requests a separate
v3 verifier, controls and source-freeze checkpoint. The author-code boundary
is unchanged. This is one review with a model change, not two independent
reviews or a restarted reading.

Daniel also authorized a fresh Gemini high-level review of KQK Knight Follow
after this quarter-board review is complete. That third-method review has
not started.

## Corrected verifier and exhaustive launch

Flash finished the follow-up at 16:16 UTC (17:16 Zurich). The CLI process
exited successfully and saved a complete checkpoint response. Its cumulative
result object still contains the prior Argon quota error and `ERROR` status;
preserve that metadata rather than treating it as a clean provider status.
The actual v3 files and their controls were independently checked.

The [v3 snapshot](evidence/gemini-high-level-krk-quarter-2026-11-17/verification-v3/manifest.json)
was committed as `9719634` before exhaustive execution. All original packet
files, the initial selector and reports, and Argon's partial v2 remain
byte-identical. The coordinator reconstructed the measured Python sources
from that Git commit and required exact byte equality with the live files.

The [coordinator control replay](evidence/gemini-high-level-krk-quarter-2026-11-17/verification-v3/coordinator-controls.json)
passes all 13 standalone controls, the companion replay and 25-start smoke
check in a network-disabled namespace. Controls exercise both cache orders,
exact fifty-move boundaries, cached/uncached equivalence, cached audit flags,
both-turn cross-memory repetition affecting per-start exports/statistics,
empty-choice exports, incomplete-run statistics and replayable witnesses.

The exhaustive coordinator execution started at 17:11 UTC (18:11 Zurich),
using the unchanged v3 verifier and initial selector, networking disabled,
reduced CPU priority and a 5.5 GiB address-space limit. Its live status is
`full-v3/status.json` under the local run directory. No complete measurement
or final assessment is claimed at this launch checkpoint.

The one-shot [continuation coordinator](evidence/gemini-high-level-krk-quarter-2026-11-17/verification-v3/finish-and-request-assessment.py),
committed as `284cfcb`, waits for successful exhaustive execution, verifies
the source hashes, freezes the independent outputs locally, and supplies
only those outputs read-only to the same Gemini Flash High conversation
for final assessment. It stops on a failed/incomplete run and does not
publish a verdict or start another method. Its live status is
`coordinator/assessment-pipeline-status.json` under the run directory.
