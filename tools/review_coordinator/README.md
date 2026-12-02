# Running a reviewer on the iMac

These scripts run one [independent AI review](../../docs/instruction-litmus-test.md)
with the Grok CLI on the project's iMac: they give the reviewer each stage's
material, run the shared checker and the comparison on its frozen selector,
freeze every stage and close the run. They ran Grok's three reviews of
2026-12-02. Until that day they lay in the coordinator's own folder of each
review; Daniel had them moved here.

They need macOS, the separate account `reviewer`, a rule that lets the
coordinator run commands as that account without a password, and the Grok CLI
signed in there. On another machine only `controls.py` runs.

## One settings file per review

Every entry point takes one settings file as its first argument and uses
nothing else. No environment variable and no further option selects another
graph, program, folder or CLI. The file names the coordinator's folder for
the review, the method, the reviewer's workspace, the packet built by
[prepare_independent_review.py](../prepare_independent_review.py), the three
programs with their hashes, the author's graph with its hash and source
identity, and the CLI. [config.py](config.py) lists the entries. The driver
writes the hash of the settings file to its log.

[settings/](settings) holds the files of the three reviews of 2026-12-02.
For a new review, copy one, change every entry and commit it before the run.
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
| Run from the first stage that is not frozen | `python3 run_review.py SETTINGS` |
| Wait for a stage | `python3 watch_stage.py SETTINGS stage1` |
| Record that an access audit was read | `python3 run_review.py SETTINGS --access-reviewed STAGE "why it is no breach"` |
| Close a complete run | `python3 after_review.py SETTINGS --complete` |
| Rehearsal with a stand-in for the CLI | `python3 rehearsal.py SETTINGS good` |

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
| [run_review.py](run_review.py) | The driver: packet check, proxy, sandbox self-test, account check, the four stages, freezing and the access audit. |
| [coordinator_run.py](coordinator_run.py) | Runs the checker and the comparison on the frozen selector, in the reviewer account and a sandbox without network. |
| [gates.py](gates.py) | The checks before anything is frozen or given to the reviewer. |
| [account.py](account.py) | The coordinator's few actions inside the reviewer account. |
| [allow_proxy.py](allow_proxy.py) | The reviewer's only network exit: an allow-list of the model provider's hosts. |
| [grok_sandbox.sb](grok_sandbox.sb), [checker_sandbox.sb](checker_sandbox.sb) | The sandbox of the reviewer CLI and the sandbox of the selector. |
| [after_review.py](after_review.py) | Archives the CLI's state and removes what the run created. |
| [controls.py](controls.py) | Fifty controls of the gates and of the driver's control flow, with stand-ins. |
| [rehearsal.py](rehearsal.py), [stand_in_cli.py](stand_in_cli.py) | A whole run under the real reviewer account without any reviewer. |
| [watch_stage.py](watch_stage.py) | Waits for a stage; reports a frozen stage, an ended driver or 45 minutes without change. |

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

A reviewer is started only when Daniel names the reviewer and the method.
