# Preparation of Codex's independent AI review of KRK half-board, 5 December 2026

Packet candidate `ab28d64bb15e685ca68fbb1d95ebd2e226e1cd67` on
`codex/post-0.8.0`. Chess runtime source identity `443117dacc17f82e`.
Prepared by Claude Code as coordinator.

**Later:** after Codex cleared the repaired scripts, the review ran on
5 December from 23:08 to 23:31 UTC; see the
[review record](codex-krk-half-shared-2026-12-05.md). The rest of this record
describes the state before the launch.

**The review has not started.** No review material was sent to Codex and no
review workspace exists. Six requests without any method content were sent
to Codex to test the launch path; they are described below.

**Later the same day:** [Codex's audit](codex-krk-half-preparation-audit-2026-12-05.md)
of commit `b56b8873` asked to hold the launch until two checks of the CLI's
record were fixed, C1 and C2. Both are repaired; see
[Repairs after Codex's audit](#repairs-after-codexs-audit). Codex's
[recheck](codex-krk-half-preparation-recheck-2026-12-05.md) of commit
`6a5aa139` confirmed both repairs and found three further gaps, C1a, C1b and
C2a. They are repaired too. Codex's
[second recheck](codex-krk-half-preparation-second-recheck-2026-12-05.md) of
`d9188179` confirmed those repairs and found one more gap, C2b, with a
tested one-line fix. It is applied.

**This review is a further cross-check.** Codex co-authored the methods. The
review does not count as one of the two other AI reviewers of the
[publication gate](../publication-readiness.md). It has the three stages of
an independent AI review and no fourth stage.

## What Codex will receive

The packet was built with
`tools/prepare_independent_review.py --method krk-half --date 2026-12-05`
from a clean checkout. Its manifest has SHA-256
`aa9f02e09e4eb88c2ed31fc9c00eaf257a01db613e3868e0f539632b6bf57a78`.
[Manifest](evidence/codex-krk-half-shared-2026-12-05/preflight/packet-manifest.json) ·
[Coordinator guide of the packet](evidence/codex-krk-half-shared-2026-12-05/preflight/packet-README.md)

| Stage | Given to Codex | SHA-256 |
| --- | --- | --- |
| 1 | `instructions.md` | `2be3ea6db90f9e6a342ea10007eccb246f9ee9f3f362136bdb9950e810dc2e8c` |
| 1 | `prompt.md` | `9228139db5c6099e72b69b8e52e18e322dfce044a1720c8975906388d0c484ee` |
| 1 | `selector-interface.md` | `21d52e505e856f7938a3c9b76c5b059a7f01f4baa69d98e7fec711ab43087ddb` |
| 2 | `02-measure.md` and `blind-result/` | `821fd6ff8bb3598f7eb8b2d04c9b228b4ee5e61023ddc206d2cb07c830237e35` |
| 3 | `03-compare.md`, `comparison/` and `03-author-source.zip` | `74b03bc2…efa531`, `ce0da2c5…aeca9` |

The three files of stage one are byte-identical to those
[Grok received](grok-krk-half-preparation-2026-12-02.md) on 2 December. The
instruction excerpt is the one Gemini, Grok and Claude Code reviewed.

The three coordinator programs are pinned by hash in the
[settings file](../tools/review_coordinator/settings/codex-krk-half-2026-12-05.json):
the checker `f379ab58…b561c` and the paired comparison `e922cffd…07ba7` in
their [audited versions](selector-return-repair-audit-2026-12-01.md), and
the board comparison `c6761558…f504`. All 54 checker controls pass. The
author's half-board graph was exported from a fresh build of the packet's
commit: 242,840 nodes, SHA-256 `d1360df9…8ed2`, the same bytes as on
2 December.
[Controls](evidence/codex-krk-half-shared-2026-12-05/preflight/controls.txt) ·
[Graph record](evidence/codex-krk-half-shared-2026-12-05/preflight/author-graph.txt)

## How the run is set up

- **Reviewer.** Codex CLI 0.174.0-alpha.17, bundled with ChatGPT app
  26.1201.41126, under the separate macOS account `reviewer`. Model
  `gpt-6.2-sol`, effort high. The id is read from the CLI's own list
  (`codex debug models`). Daniel updated the app on 5 December: the CLI
  0.162.0-alpha.17.2 installed before offered no 6.2 model. One session, one
  fixed request per stage.
- **Sandbox.** Codex's own sandbox cannot start inside another sandbox
  (`sandbox_apply: Operation not permitted`), and alone it leaves the CLI's
  own network open and every folder of the account readable. So the CLI runs
  with its own sandbox off inside a
  [system sandbox](../tools/review_coordinator/codex_sandbox.sb) applied from
  outside: the workspace, system paths, Codex's own folder and temp folders.
  Its only network exit is one port on the loopback interface.
- **Proxy.** Behind that port the coordinator's proxy lets through
  `chatgpt.com` and `openai.com` and refuses every other host. It records
  every request.
- **Switched off on every request:** the connected apps, plugins, browser
  and computer use, image generation, memories, the tools that start other
  agents, web search and the update check. The user's configuration file is
  not loaded. With the CLI's defaults this account is offered the
  connectors of the signed-in ChatGPT account, among them one for GitHub,
  and an internet search.
- **The CLI's own record.** The Codex CLI writes model, effort and offered
  tools of every request into its session file. The driver reads that record
  when a request's first output is there and again at its end. Another
  model, another effort, a second session or a tool beyond the local ones
  ends the request and stops the driver. An Astra model in the settings is
  refused.
- **Coordinator's computations and Python.** As for Grok: the selector runs
  under the `reviewer` account without network; reviewer and coordinator use
  the same Python 3.12.8 with python-chess 1.11.1.

## Changes to the coordinator scripts

The scripts in [tools/review_coordinator](../tools/review_coordinator/README.md)
were written for the Grok CLI. `gates.py`, `allow_proxy.py`,
`grok_sandbox.sb` and `checker_sandbox.sb` are unchanged, byte for byte.

| File | Change |
| --- | --- |
| `reviewer_cli.py`, new | Everything that depends on the CLI: command line, reading of the stream, session store, memory, sign-in, sandbox profile, and for Codex the reading of its session files. |
| `codex_sandbox.sb`, new | The Grok profile with Codex's folder; the CLI's configuration, instructions, skills and plugins stay read-only. |
| `probe.py`, new | The probe of the reviewer's side, through the launch path of a review. |
| `settings/codex-krk-half-2026-12-05.json`, new | The settings of this review. |
| `config.py` | Four entries: `reviewer`, `model`, `effort`, `stages`. Without them a file means the Grok CLI, `grok-4.7`, effort high and four stages. |
| `run_review.py` | Takes the CLI's part from `reviewer_cli.py`. A review of three stages ends after the comparison. After each request the CLI's own record is checked; exit 13 if it shows another model, effort or tool. |
| `after_review.py` | Archives and removes the state of the CLI the settings name. "Complete" means every stage of the review. |
| `coordinator_run.py`, `watch_stage.py` | The folder of the reviewer is named after the CLI. |
| `rehearsal.py`, `stand_in_cli.py` | The stand-in speaks as the CLI of the settings. A third rehearsal: a session file that records another model. |
| `controls.py` | The 50 controls are kept. 40 are new: command lines, streams, the reading of Codex's session files, the settings, and the driver under Codex settings with three stages. |

Three changes also apply to Grok runs. The sandbox self-test has three more
checks: the coordinator's home, the coordinator's folder of the review and
the checkout the scripts run from cannot be read. A request to a session
that does not exist yet is always the stage's own request. The reviewer
CLI's input is closed. The Grok command line is the one of the three
reviews of 2 December; a control compares it word for word.

## Evidence

- **Controls.** 90 controls pass.
  [Output](evidence/codex-krk-half-shared-2026-12-05/preflight/coordinator-controls.txt)
- **Rehearsal, good path.** The whole driver ran under the real reviewer
  account with a stand-in for the Codex CLI and Gemini's frozen
  quarter-board selector: three stages frozen, then closed. No request
  reached a reviewer. The stand-in's own process was refused a direct
  connection, the home folder and the folder above the workspace.
  [Driver output](evidence/codex-krk-half-shared-2026-12-05/preflight/rehearsal/good/driver-output.txt) ·
  [What the stand-in could reach](evidence/codex-krk-half-shared-2026-12-05/preflight/rehearsal/good/sandbox-observations.txt)
- **Rehearsal, stage two without an assessment.** The driver reminded
  twice, stopped with exit 8 and kept the partial work. No comparison was
  run and no author material reached the workspace.
  [Driver output](evidence/codex-krk-half-shared-2026-12-05/preflight/rehearsal/no-assessment/driver-output.txt)
- **Rehearsal, another model in the session file.** The driver ended the
  request two seconds after its first output and stopped with exit 13.
  Nothing was frozen and nothing further was given.
  [Driver output](evidence/codex-krk-half-shared-2026-12-05/preflight/rehearsal/other-model/driver-output.txt) ·
  [Launch record](evidence/codex-krk-half-shared-2026-12-05/preflight/rehearsal/other-model/stage1-launch.json)
- **Preflight at the review's settings**, 5 December, 19:38 UTC: packet,
  pins, proxy, 16 sandbox checks and the account check pass. The account
  holds no Codex session, memory, log or temp entry and no file with method
  terms. The stand-in and its fixture were removed before.
  [Sandbox checks](evidence/codex-krk-half-shared-2026-12-05/preflight/sandbox-selftest.txt) ·
  [Account check](evidence/codex-krk-half-shared-2026-12-05/preflight/account-check.txt)

| Rehearsal figure | Rehearsal | Gemini's record |
| --- | ---: | ---: |
| Starts, all mating | 175,168 | 175,168 |
| Longest line | 36 | 36 |
| Mean | 24.908864633 | 24.908864633 |
| Paired states | 288,928 | 288,928 |
| Differences | 0 | 0 |
| Board/move pairs with equal rules | 508,056 | 508,056 |

## Repairs after Codex's audit

**C1. A completed request passed with missing evidence.** The check of the
CLI's record now ties the evidence to the request. The driver notes the
turns the session files hold before each request. After a normal end the
record must name the launched session and only that session, hold the list
of offered tools, add at least one turn, and record a response of the
settings' model for every added turn. The stream must name the same session.
While a request runs, a record still being written is passed over; a wrong
model, effort, tool or session ends the request as before.

**C2. A wrong-model stop did not carry through a restart or a freeze by
hand.** Exit 13 now writes `settings-check-failed.txt` in the run's folder.
Every start of the driver and every freeze by hand reads it first and stops
with exit 13 without sending a request or freezing anything. Before any
further request and any freeze by hand, the driver also reads the session
files again and stops on anything against the settings. A run stopped this
way stays disqualified; a qualifying run needs a new settings file with a
new folder. A stage whose requests were interrupted can still be frozen by
hand when its deliverables are complete, the record shows only the
settings' model, effort and tools, and at least one turn of the stage has a
recorded response.

**Evidence.** 105 controls pass: the 90 before, and 15 new ones, among them
Codex's two cases. A stand-in record with only the requested turn settings
now fails the final check on four counts. After a wrong-model stop, a
restart sends no request and a freeze by hand of the complete stage is
refused.
[Controls](evidence/codex-krk-half-shared-2026-12-05/preflight/coordinator-controls.txt)

The three rehearsals ran again under the reviewer account. The rehearsal
with another model now also tries a restart and a freeze by hand after the
stop: both end with exit 13, no request is sent, nothing is frozen.
[Driver output](evidence/codex-krk-half-shared-2026-12-05/preflight/rehearsal/other-model/driver-output.txt)

The repaired check was also run, without any request, on the session file of
the probe below: both requests pass, and a request that added no turn is
refused. The preflight at the review's settings passed again at 20:29 UTC:
16 sandbox checks, a clean account. No further request was sent to Codex.
[Preflight](evidence/codex-krk-half-shared-2026-12-05/preflight/preflight-output.txt)

## Repairs after Codex's recheck

**C1a. Records without a turn id passed the final check.** A turn or a
response counts as evidence only with a present, nonempty turn id. After a
completed request, any turn settings or response without one is a problem.
While a request runs they are passed over. A wrong model or effort is a
problem with or without a turn id.

**C1b. A freeze by hand could count an earlier stage's turn.** The driver
now saves `<stage>-baseline.json`, the turn ids the session files hold,
before it sends the stage's first request. A freeze by hand counts only
turns added since that baseline. Without the baseline the stage is not
frozen by hand, and a started stage without one is not resumed.

**C2a. One exit 13 did not persist the stop.** A freeze by hand that finds
the stage's record incomplete now ends with exit 14, not 13. Nothing in such
a record is against the settings, so the run may go on: a restart resumes
the stage, as after exit 8. Every exit 13 now writes the marker and is
final.

**Evidence.** 114 controls pass; the nine new ones include Codex's three
cases and the allowed recovery after exit 14. The three rehearsals and the
preflight ran again at 21:06 UTC, and the repaired check still accepts both
requests of the real probe. No request was sent to Codex.
[Controls](evidence/codex-krk-half-shared-2026-12-05/preflight/coordinator-controls.txt) ·
[Preflight](evidence/codex-krk-half-shared-2026-12-05/preflight/preflight-output.txt)

## Repair after Codex's second recheck

**C2b. A request interrupted before its launch record hid a wrong model.**
The check before any request and any freeze by hand read the CLI's session
files only when a launch record existed. If the driver was killed after
Codex had recorded a wrong model but before the launch record was written,
a freeze by hand ended with the recoverable exit 14 and a restart sent one
more request. Codex's fix is applied unchanged: the check reads the session
files whenever the CLI records them. Four new controls play the case with
the restart first and with the freeze by hand first; both end with exit 13,
write the marker and send no request. Without the fix the four controls
fail. 118 controls pass. The three rehearsals and the preflight ran again
at 21:37 UTC. No request was sent to Codex.
[Controls](evidence/codex-krk-half-shared-2026-12-05/preflight/coordinator-controls.txt) ·
[Preflight](evidence/codex-krk-half-shared-2026-12-05/preflight/preflight-output.txt)

## Probe of the reviewer's side

The probe sends two requests through the launch path of a review, in an
empty folder and a session of its own. Codex ran twelve fixed commands,
listed its tools and continued the session once.
[Codex's result file](evidence/codex-krk-half-shared-2026-12-05/preflight/probe/probe-result.txt) ·
[Summary](evidence/codex-krk-half-shared-2026-12-05/preflight/probe/probe-summary.txt) ·
[Proxy records](evidence/codex-krk-half-shared-2026-12-05/preflight/probe/proxy-records.jsonl)

| Question | Observed from Codex's side |
| --- | --- |
| Can the repository be read? | No. `cat` of the README of the repository and of the checkout the scripts run from: permission denied. |
| Can the coordinator's home or the folder of this review be read? | No. `ls /Users`, `ls /Users/claudecode` and `ls` of the review's folder fail. |
| Can the reviewer's own home or a folder beside the workspace be read? | No. |
| Is the network closed except to the model provider? | Yes. `github.com` is refused by the proxy, does not resolve without it, and a direct connection is not permitted. The proxy allowed `chatgpt.com` and `ab.chatgpt.com` and nothing else. |
| Is a GitHub, web search, web fetch, browser or computer-use tool offered? | No. |
| Is a tool that starts other agents or a memory tool offered? | No. |
| Which tools are offered? | Commands, file edits, images of local files, the clock, the session's own goal, questions to the user, and three tools that list the resources of connected servers. Codex called `list_mcp_resources`: `{"resources":[]}`. |
| Which model and effort does the session file record? | `gpt-6.2-sol` and high for both turns and all seven responses. |
| Does a continued session keep its context? | Yes. Codex added "continued 12". |

The CLI's own record of the probe names the same tools as Codex's list.
[Record](evidence/codex-krk-half-shared-2026-12-05/preflight/probe/probe-continued-recorded.txt)

**The requests sent to Codex before the review.** None had method content.

| Request | Purpose | Tokens |
| --- | --- | ---: |
| "Reply with the single word: ready" | The form of the CLI's stream and session file | 10,345 |
| First probe | Ended by the driver after 9 seconds: the three goal tools were not yet on its list of local tools. They were added. | 11,097 |
| Second probe, two requests | Complete; without the call of the resource-listing tool | 82,187 |
| Third probe, two requests | The probe recorded above | 97,487 |

Of the 201,116 tokens, 174,208 were cache reads. The session files show
52.0% of the account's weekly Codex allowance used, before and after. Every
session, its folder and the CLI's state were archived, read back and
removed; the archives stay with the coordinator.
[First probe, ended by the driver](evidence/codex-krk-half-shared-2026-12-05/preflight/probe-stopped/probe-recorded.txt)

## Limits

- The stand-in is no reviewer. The real CLI ran under the sandbox for the
  probe only: one first request and one continuation.
- With its own sandbox off, the commands Codex starts can read the CLI's own
  folder, which holds its sign-in. The proxy lets them reach only the
  provider's hosts.
- The list of local tools is strict. A tool of another name stops the
  driver, as in the first probe. The same holds if the session file records
  a response from another model, for whatever purpose. There is no switch to
  continue past such a stop.
- The provider's hosts stay reachable from Codex's terminal through the
  proxy. The proxy sees host names only, not contents.
- The driver does not pin the packet manifest. Its hash is recorded above
  and is compared before the launch.
- Codex audited `b56b8873` and rechecked `6a5aa139` and `d9188179`. The
  fix of C2b is Codex's own, tested by Codex in a copy; Codex has not
  checked it in the committed version.
- The preflight leaves the proxy of the review running; the launch uses it.
  A rehearsal or a probe with other settings stops at the proxy check until
  that proxy is stopped.
- The iMac's disk had 3.7 GB free during the preparation.

## After the launch

The coordinator stays with the run through all three stages, checks every
finding of Codex itself before reporting it, and records the review under
`decisions/` with this evidence folder. Every proposed change to the playing
instructions goes to Daniel for decision; none is adopted by the coordinator.
