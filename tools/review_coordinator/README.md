# Running a reviewer on the iMac

These scripts run one [independent AI review](../../docs/instruction-litmus-test.md)
with the Grok CLI or the Codex CLI on the project's iMac: they give the
reviewer each stage's material, run the shared checker and the comparison on
its frozen selector, freeze every stage and close the run. They ran Grok's
three reviews of 2026-12-02. Until that day they lay in the coordinator's own
folder of each review; Daniel had them moved here. The Codex CLI was added on
2026-12-05.

They need macOS, the separate account `reviewer`, a rule that lets the
coordinator run commands as that account without a password, and the
reviewer's CLI signed in there. On another machine only `controls.py` runs.

## One settings file per review

Every entry point takes one settings file as its first argument and uses
nothing else. No environment variable and no further option selects another
graph, program, folder or CLI. The file names the coordinator's folder for
the review, the method, the reviewer's workspace, the packet built by
[prepare_independent_review.py](../prepare_independent_review.py), the three
programs with their hashes, the author's graph with its hash and source
identity, and the CLI. Four entries were added on 2026-12-05: `reviewer`
(`grok` or `codex`), `model`, `effort` and `stages` (3, or 4 with the optional
fourth stage). A file without them means the Grok CLI, `grok-4.7`, effort
high and four stages, as the three reviews of 2026-12-02 ran.
[config.py](config.py) lists the entries. The driver writes the hash of the
settings file to its log.

[settings/](settings) holds the files of the three reviews of 2026-12-02 and
of Codex's review of 2026-12-05. For a new review, copy one, change every
entry and commit it before the run. Take the model's id from the CLI's own
list (`codex debug models` for the Codex CLI), never from memory.
The three programs are `review_checker.py`, `review_paired_compare.py` and
`review_board_compare.py`. Until 2026-12-02 the third was
`high_level_review_compare.py`. The three files here name it so, as it ran,
and the driver of today refuses them at its first check. They record those
runs; the driver at commit `77b2cf94` verifies the three complete runs from
them. In a copy for a new review, give the third program its present name.

## Commands

Run them from a clean checkout and record its commit. Do not change a script
while a run is open.

| Step | Command |
| --- | --- |
| Controls, no reviewer account | `python3 controls.py` |
| Checks before a run, no request to the reviewer | `python3 run_review.py SETTINGS --preflight` |
| Probe of the reviewer's side: two requests without review material | `python3 probe.py SETTINGS` |
| Run from the first stage that is not frozen | `python3 run_review.py SETTINGS` |
| Wait for a stage | `python3 watch_stage.py SETTINGS stage1` |
| Record that an access audit was read | `python3 run_review.py SETTINGS --access-reviewed STAGE "why it is no breach"` |
| Close a complete run | `python3 after_review.py SETTINGS --complete` |
| Rehearsal with a stand-in for the CLI | `python3 rehearsal.py SETTINGS good`, also `no-assessment` and, for Codex, `other-model` |

A review takes about two hours. Start the driver in the background from the
coordinator's folder, with its output in `run_review.log` and its process
number in `driver.pid`; `watch_stage.py` reads both:

```sh
nohup python3 run_review.py SETTINGS >> ROOT/run_review.log 2>&1 &
echo $! > ROOT/driver.pid
```

`ROOT` is the `root` entry of the settings file. The driver stops, starts
nothing further and says why when a stage lacks a deliverable, a frozen file
changed or an access audit has a point to read. It can be started again at
any time: frozen stages are verified and reused.

## Files

| File | What it does |
| --- | --- |
| [run_review.py](run_review.py) | The driver: packet check, proxy, sandbox self-test, account check, the stages, freezing and the access audit. |
| [reviewer_cli.py](reviewer_cli.py) | What depends on the reviewer CLI: command line, reading of its stream, session store, memory, sign-in, and for Codex the reading of its session files. |
| [coordinator_run.py](coordinator_run.py) | Runs the checker and the comparison on the frozen selector, in the reviewer account and a sandbox without network. |
| [gates.py](gates.py) | The checks before anything is frozen or given to the reviewer. |
| [account.py](account.py) | The coordinator's few actions inside the reviewer account. |
| [allow_proxy.py](allow_proxy.py) | The reviewer's only network exit: an allow-list of the model provider's hosts. |
| [grok_sandbox.sb](grok_sandbox.sb), [codex_sandbox.sb](codex_sandbox.sb), [checker_sandbox.sb](checker_sandbox.sb) | The sandbox of each reviewer CLI and the sandbox of the selector. |
| [probe.py](probe.py) | Before a launch: the reviewer runs fixed commands and names its tools, through the launch path of a review, in an empty folder. |
| [after_review.py](after_review.py) | Archives the CLI's state and removes what the run created. |
| [controls.py](controls.py) | 118 controls of the gates, of the driver's control flow and of what depends on the CLI, with stand-ins. |
| [rehearsal.py](rehearsal.py), [stand_in_cli.py](stand_in_cli.py) | A whole run under the real reviewer account without any reviewer. |
| [watch_stage.py](watch_stage.py) | Waits for a stage; reports a frozen stage, an ended driver or 45 minutes without change. |

## The Codex CLI

The gates are the same for both CLIs: [gates.py](gates.py) and
[coordinator_run.py](coordinator_run.py) do not know which CLI runs. What
differs is in [reviewer_cli.py](reviewer_cli.py).

- **Command line.** `codex exec` for the first request and
  `codex exec resume` with the session's id for every later one. The CLI names
  the session; the driver reads the id from the first stream. Every request
  names the model and the effort.
- **Sandbox.** Codex's own sandbox cannot start inside another sandbox and
  leaves the CLI's own network open. So the CLI runs with its own sandbox off
  inside [codex_sandbox.sb](codex_sandbox.sb), which gives the files and the
  network of the Grok profile, with Codex's folder in place of Grok's.
- **Switched off on every request:** the connected apps, plugins, browser and
  computer use, image generation, memories, the tools that start other
  agents, web search and the update check. The user's configuration file is
  not loaded. With the defaults, the reviewer account is offered the
  connectors of the signed-in account, among them one for GitHub, and an
  internet search.
- **The CLI's own record.** The Codex CLI writes the model, the effort and
  the offered tools of every request into its session file. The driver reads
  that record as soon as a request's first output is there and again when the
  request has ended. Another model, another effort, a second session or a
  tool beyond the local ones ends the request and stops the driver with exit
  13. After a normal end the record must also be complete: the launched
  session, the list of offered tools, and a response for every turn the
  request added. Nothing is frozen and nothing further is given. An exit 13
  is final: `settings-check-failed.txt` keeps every later start and every
  freeze by hand of that run from going on. The record is frozen with each
  stage as `<stage>-recorded.txt`.
- **Proxy.** The allow-list is `chatgpt.com` and `openai.com`.
- **Model.** The settings name it. An Astra model is refused: Daniel has
  excluded Astra for reviews.

## State of the checks

Codex audited these scripts before the first run and approved them with
three limits ([audit](../../decisions/grok-krk-half-preparation-audit-2026-12-02.md),
[second audit](../../decisions/grok-krk-half-preparation-reaudit-2026-12-02.md)).
The limits still hold:

1. The driver checks every packet file against the packet's manifest and
   does not pin the manifest itself. Compare the manifest's hash with the
   prepared one before the launch.
2. `--freeze-reviewed` accepts a stage in which a protected file changed.
   Use it only when no protected file changed.
3. `after_review.py` selects the reviewer's entries in the shared temp
   folders by owner and time. Check that list before it removes anything,
   or close by hand.

The move changed four things: the settings come from a file and no longer
from a module of the review's folder, every entry point takes that file as
its first argument, the waiting script is Python and reads the same file,
and the comparison by board is called `review_board_compare.py`. Nothing
else differs from the
[scripts of the three runs](../../decisions/evidence/grok-krk-half-shared-2026-12-02/coordinator),
which were the same for all three.
After the move the controls pass. Before the comparison by board was
renamed, the driver verified the three complete runs of 2026-12-02 again
from their settings files: every freeze intact, every access gate passed, no
request sent. By the project's rule that Claude
Code and Codex check each other's review programs, Codex checks this version
before the next live run.

On 2026-12-05 Claude Code added the Codex CLI, the three-stage review and the
probe. `gates.py`, `allow_proxy.py`, `grok_sandbox.sb` and
`checker_sandbox.sb` are unchanged, byte for byte. Three things changed for
Grok runs as well:

1. The sandbox self-test has three more checks: the coordinator's home, the
   coordinator's folder of the review and the checkout the scripts run from
   cannot be read.
2. A request to a session that does not exist yet is always the stage's own
   request. Before, a first request that failed without any output was
   followed by the sentence for an interrupted run, in a new session.
3. The reviewer CLI's input is closed. Before, it was the driver's own.

The Grok command line is the one of the three reviews; a control compares it
word for word. The ninety controls passed. Three rehearsals under the reviewer
account passed with a stand-in for the Codex CLI: three stages frozen and
closed; a second stage without its assessment; a session file that records
another model. The [preparation record](../../decisions/codex-krk-half-preparation-2026-12-05.md)
has the evidence and the probe of the real Codex CLI.

Codex audited that version and asked for two repairs
([audit](../../decisions/codex-krk-half-preparation-audit-2026-12-05.md)):
the check of the CLI's record now requires the evidence of each completed
request, and an exit 13 is final for the run, also at a restart and for a
freeze by hand. Codex's [recheck](../../decisions/codex-krk-half-preparation-recheck-2026-12-05.md)
found three more gaps: records without a turn id, a freeze by hand without
the stage's own baseline, and a refusal with exit 13 that was not final.
Each stage now saves its baseline before its first request, and a freeze by
hand that finds the record incomplete ends with exit 14, after which the run
may go on. Codex's [second recheck](../../decisions/codex-krk-half-preparation-second-recheck-2026-12-05.md)
confirmed these repairs and found that the check before a request skipped
the session files when an interrupted request had left no launch record; its
one-line fix is applied. 118 controls pass; the three rehearsals ran again.

A reviewer is started only when Daniel names the reviewer and the method.
