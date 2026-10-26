# Claude cloud trial: KQK knight approach, 2026-10-26

Instruction source: `2d007c8e884efe8bca06291231c2d8e6636bd5e8`.
Corresponding source runtime identity: `228c59ff10688b16` (not supplied to the
reviewer). Later code-comparison target remains `8778492`, runtime identity
`e4e7d81c5b593e36`. This is development review work, not a readiness verdict.

Daniel explicitly requested a new Claude Code **cloud** session for KQK knight
approach while the local subscription session was limited. This changes the
sequence of the ongoing review: the KRK quarter-board assessment and comparison
remain pending, and are not replaced by this trial.

## Inputs and access

The coordinator created a separate Git repository with exactly two tracked files,
`prompt.md` and `instructions.md`, and one input-freeze commit. It has no remote
and no project history. The official CLI uploaded this small repository as a
bundle; it did not upload the author repository. Exact input bytes, their commit
bundle, hashes, launch commands, original logs and browser observations are in
the [launch snapshot](evidence/claude-review-2026-10-26/kqk-knight-approach/cloud-launch/manifest.json).

Existing Pro OAuth authentication was used with API-key variables removed from
the child. Private credential files are excluded from evidence. No new sign-in,
purchase, billing change or project-repository permission grant was needed.

The official local CLI is version 2.1.310. Both the launch request and the cloud
page identify **Opus 5.5, high effort**. The cloud environment is named Default.
Its automatically loaded context, available tools and library identities still
require the reviewer's access audit; local Bubblewrap restrictions must not be
claimed for this cloud run.

## Session and boundary

Session: [KQK knight approach first reading](https://claude.ai/code/session_01JJzA5quodWmgxr3HJWh66t).

The first response says it will read the two inputs and inspect the repository.
The browser's Files panel shows only those two files. The requested deliverables
are the independent selector, reading, three to five complete games, usability
predictions and access account. Exhaustive measurement and author-code access
remain outside this first stage. Freeze the resulting artifacts before either.

The browser displays a five-hour usage-limit banner, reset at 11:10 on 2026-10-26
Europe/Zurich. That banner alone is not proof that cloud execution is blocked.
Daniel reports that his cloud sessions can continue despite it and explicitly
asked the coordinator to send the actual task. The official follow-up interface
accepted both an initial boundary reminder and a direct continue-now request.
Delivery acknowledgment alone does not establish review execution or completion.
After the direct request, the browser shows both follow-ups, completed reads of
the two files, further commands, and Claude's new response that it will derive
its own KQK move generator and audit automatically loaded environment context.
The cloud is therefore executing the review despite the usage banner. The
coordinator's earlier assumption that the banner proved a blocker was incorrect.
Claude subsequently reports that it found no `CLAUDE.md` or memory files, that a
python-chess installation failed, and that it is writing its own mechanics with
self-checks. Source creation at `src/kqk_mechanics.py` is visible. These are
progress observations; the completed access audit and source are still pending.

No completed first-reading report, measurement or code-equivalence verdict is
recorded yet. No playing instruction or production code has changed. Browser
proof hides unrelated session titles before being retained in the repository.
