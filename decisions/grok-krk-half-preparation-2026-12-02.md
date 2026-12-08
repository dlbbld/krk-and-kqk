# Preparation of Grok's independent review of KRK half-board, 2 December 2026

Packet candidate `02e32c5af0cc1eb298b31e47ee018de22f553905` on
`codex/post-0.8.0`. Chess runtime source identity `443117dacc17f82e`.
Prepared by Claude Code as coordinator. Revised after
[Codex's audit](grok-krk-half-preparation-audit-2026-12-02.md) of the first
preparation at `f2759d05`.

**Later the same day:** Codex approved the launch and the review ran; see the
[review record](grok-krk-half-shared-2026-12-02.md). The rest of this record
describes the state before the launch.

**The review has not started.** No review request was sent to Grok and no
review workspace exists. One request without any method content was sent to
Grok to test the new sandbox; it is described below. The launch waits for
Codex's check of the repairs. The run is the second independent
instruction-first review of KRK half-board, with the optional fourth stage
on the explanations and the companion, which Daniel requested for this run.

## What Grok will receive

The packet is unchanged since the first preparation. It was built with
`tools/prepare_independent_review.py --method krk-half --date 2026-12-02 --with-companion`.
[Manifest](evidence/grok-krk-half-shared-2026-12-02/preflight/packet-manifest.json) ·
[Coordinator guide of the packet](evidence/grok-krk-half-shared-2026-12-02/preflight/packet-README.md)

| Stage | Given to Grok | SHA-256 |
| --- | --- | --- |
| 1 | `instructions.md` | `2be3ea6db90f9e6a342ea10007eccb246f9ee9f3f362136bdb9950e810dc2e8c` |
| 1 | `prompt.md` | `9228139db5c6099e72b69b8e52e18e322dfce044a1720c8975906388d0c484ee` |
| 1 | `selector-interface.md` | `21d52e505e856f7938a3c9b76c5b059a7f01f4baa69d98e7fec711ab43087ddb` |
| 2 | `02-measure.md` and `blind-result/` | `821fd6ff8bb3598f7eb8b2d04c9b228b4ee5e61023ddc206d2cb07c830237e35` |
| 3 | `03-compare.md`, `comparison/` and `03-author-source.zip` | `74b03bc2…efa531`, `184b9bf8…5e27f` |
| 4 | `04-explanations-and-companion.md` and `04-written-material.zip` | `513400f4…8dac22`, `e93d8b47…8f86a` |

The instruction excerpt is byte-identical to the one Gemini reviewed at
`3323d740`. The three coordinator programs are pinned by hash in
[config.py](evidence/grok-krk-half-shared-2026-12-02/coordinator/config.py):
the checker `f379ab58…b561c` and the paired comparison `e922cffd…07ba7` in
their [audited versions](selector-return-repair-audit-2026-12-01.md), and
the board comparison `674763c5…679e`. All 54 checker controls pass. The
author's half-board graph is pinned as well: 242,840 nodes, 175,168 starts,
SHA-256 `d1360df9…8ed2`.
[Controls](evidence/grok-krk-half-shared-2026-12-02/preflight/controls.txt) ·
[Graph record](evidence/grok-krk-half-shared-2026-12-02/preflight/author-graph.txt)

## How the run is set up

The [coordinator programs](evidence/grok-krk-half-shared-2026-12-02/coordinator)
replace the shell scripts of the first preparation. `run_review.py` is the
driver; `coordinator_run.py` runs the checker and the comparison; `gates.py`
holds every check made before something is frozen or given.

- **Reviewer.** Grok CLI 1.0.67, model `grok-4.7`, effort high, under the
  separate macOS account `reviewer`. Web search and fetch are off; the tool
  list leaves out the X-search tools. One session, one fixed request per
  stage. The only answer to a question is: "No clarification is available;
  record the uncertainty as a finding."
- **Sandbox.** macOS refuses a sandbox inside a sandbox, and Grok's own
  sandbox leaves the network of its commands open. So Grok runs with its own
  sandbox off, inside a
  [system sandbox](evidence/grok-krk-half-shared-2026-12-02/coordinator/grok_sandbox.sb)
  applied from outside. It gives the files of Grok's strict profile: the
  workspace, system paths, Grok's own folder and temp folders. Its only
  network exit is one port on the loopback interface.
- **Proxy.** Behind that port the coordinator's
  [proxy](evidence/grok-krk-half-shared-2026-12-02/coordinator/allow_proxy.py)
  lets through `x.ai` and `grok.com` and refuses every other host. It
  records every request.
- **Coordinator's computations.** The selector runs under the `reviewer`
  account in a second
  [sandbox](evidence/grok-krk-half-shared-2026-12-02/coordinator/checker_sandbox.sb):
  no network, reading only the run folder, writing only the result folder.
- **Python.** Reviewer and coordinator use the same Python 3.12.8 with
  python-chess 1.11.1.

## Repairs after Codex's audit

**G1. Reviewer terminal online.** Repaired by the outer sandbox and the
proxy. Before stage one the driver runs 13 checks in the reviewer's terminal
without any request to Grok and stops if one fails. A direct connection is
refused, a host name does not resolve, the proxy refuses `github.com`, the
provider is reached, nothing outside the workspace is readable or writable.
[Self-test at the review's settings](evidence/grok-krk-half-shared-2026-12-02/preflight/sandbox-selftest.txt)

One probe request with the launch's flags asked Grok to run seven fixed
commands in a neutral folder and to use its own file tools. The model
answered. Its terminal reached neither `github.com` nor a direct address,
and its file tools were refused outside the folder. The proxy let through
`api.x.ai`, `cli-chat-proxy.grok.com` and `grok.com`, and refused
`github.com`, `raw.githubusercontent.com` and `api.mixpanel.com`, the CLI's
usage statistics. The probe used 109,955 tokens, of which 88,704 were cache
reads. Its session, folder and two temp entries were archived and removed.
[Request](evidence/grok-krk-half-shared-2026-12-02/preflight/probe/prompt.txt) ·
[Grok's result file](evidence/grok-krk-half-shared-2026-12-02/preflight/probe/probe-result.txt) ·
[Proxy records](evidence/grok-krk-half-shared-2026-12-02/preflight/probe/proxy.jsonl)

The access audit is now part of the driver. After each freeze it lists
every web address and every absolute path in the stage's run stream and
every host at the proxy. A web address that is not local, a path outside
the workspace and Grok's own folders, or a refused host other than the
usage statistics stops the driver before the next stage. It continues only
after the coordinator has read the audit and recorded why it is no breach.

**G2. Normal end instead of deliverables.** After a normal end the driver
copies the workspace and checks the copy:

| Stage | Required in the copy |
| --- | --- |
| 1 | `reading.md`, `selector.py` with the three functions, `games.md`, `usability.md`, `access.md` |
| 2 | `measurement.md` and a new access addendum |
| 3 | `comparison.md` and a new access addendum |
| 4 | `explanations-review.md`, `companion-review.md` and a new access addendum |

If something is missing, the copy is kept and the same session is resumed
with one sentence that names the missing files, at most twice. Then the
driver stops. Exactly the checked copy is frozen. After four abnormal ends
the driver stops and reports whether the deliverables are complete; the
coordinator can then read them and freeze with a recorded note. A stage
without its deliverables cannot be frozen.

**G3. Files used after a freeze.** Every computation starts in an emptied
run folder filled from the coordinator's frozen files only, and each copy
must arrive byte for byte. Nothing left in the reviewer account is reused.
The inputs are read-only and are hashed again after the run. Before a stage
is given, and after it ends, every earlier deliverable, every selector,
every access record and every supplied input must be unchanged in the
workspace; otherwise the driver stops. The graph's hash, method and source
header and all three program hashes are pinned and checked before every
run. The review's entry points have no switch for another graph or folder.
The result must name the frozen selector and the pinned program.

**G4. Failed board comparison.** Both exits are checked and both results
are parsed before anything is frozen. A completed disagreement is frozen
and given to Grok. A crash, a missing or unreadable result, or an exit that
contradicts its result is a program error: the output is kept under a
`failed` name, nothing is frozen and the driver stops. An incomplete walk
or comparison is frozen as inconclusive and the driver stops. The blind
command is treated the same way.

**G5. Cleanup.** `after_review.py` closes a run only when all four stages
are frozen and intact, or with an explicit partial close and its reason. It
writes both archives, reads them back and compares the file counts before
it removes anything. It removes the run's workspace and run folder, Grok's
session store and memory trace of this run, and reviewer-owned temp entries
that are newer than the stage-one inputs and are in the archive. Any
failure stops it.

**Restart.** The driver can be started again at any point. Frozen stages
and frozen results are verified and reused; nothing is run into an existing
folder.

**Corrected selector.** As before, the driver runs it as a separate result
and stops for a decision. The record of each comparison names the selector
file, its hash and the blind result it used.

## Evidence for the repairs

- **Controls.** 50 controls pass: 35 on the gates and 15 on the driver's
  control flow with local stand-ins. They include Codex's two cases: a
  normal end with a selector only, and a complete paired result without a
  board result. `controls.py` needs no Mac and no reviewer account.
  [Output](evidence/grok-krk-half-shared-2026-12-02/preflight/coordinator-controls.txt) ·
  [Controls](evidence/grok-krk-half-shared-2026-12-02/coordinator/controls.py)
- **Rehearsal, good path.** The whole driver ran under the real reviewer
  account with a
  [stand-in](evidence/grok-krk-half-shared-2026-12-02/coordinator/stand_in_cli.py)
  for the CLI and Gemini's frozen quarter-board selector: four stages
  frozen, then closed. No request reached a reviewer. The stand-in's own
  process was refused a direct connection, the home folder and the folder
  above the workspace.
  [Driver output](evidence/grok-krk-half-shared-2026-12-02/preflight/rehearsal/good/driver-output.txt) ·
  [What the stand-in could reach](evidence/grok-krk-half-shared-2026-12-02/preflight/rehearsal/good/sandbox-observations.txt)
- **Rehearsal, stage two without an assessment.** The driver reminded
  twice, stopped with exit 8 and kept three copies of the partial work. No
  comparison was run and no author material reached the workspace.
  [Driver output](evidence/grok-krk-half-shared-2026-12-02/preflight/rehearsal/no-assessment/driver-output.txt)
- **Preflight at the review's settings**, 2 December, 07:38 UTC: packet,
  pins, proxy, 13 sandbox checks and the account check pass. The account
  holds no Grok session, memory or temp entry and no file with method terms.
  [Account check](evidence/grok-krk-half-shared-2026-12-02/preflight/account-check.txt)

| Rehearsal figure | Rehearsal | Gemini's record |
| --- | ---: | ---: |
| Starts, all mating | 175,168 | 175,168 |
| Longest line | 36 | 36 |
| Mean | 24.908864633 | 24.908864633 |
| Paired states | 288,928 | 288,928 |
| Differences | 0 | 0 |
| Board/move pairs with equal rules | 508,056 | 508,056 |

## Limits

- The stand-in is no reviewer. The real CLI was run once under the new
  sandbox, for the probe. Resuming a session under the new sandbox is not
  yet exercised; a failure there stops the driver with stage one frozen.
- Grok writes scratch files to the shared temp folders, as in earlier
  reviews. The sandbox allows that; the close archives and removes them.
- The provider's hosts stay reachable from Grok's terminal through the
  proxy. The proxy sees host names only, not contents.
- For the rehearsal the stand-in and one selector of another method lay in
  a folder of the coordinator that the sandbox can read. It was removed
  before the preflight above.

## After the launch

The coordinator stays with the run through all four stages, checks every
finding of Grok itself before reporting it, and records the review under
`decisions/` with this evidence folder. Every proposed change to the playing
instructions goes to Daniel for decision; none is adopted by the coordinator.
