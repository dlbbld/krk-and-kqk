# Current independent-review allocation, 2026-10-26

Instruction candidate: `2d007c8`; associated runtime source identity
`228c59ff10688b16`. Later author-code comparison target: `8778492`, runtime
identity `e4e7d81c5b593e36`. All five written inputs are unchanged between those
commits. This is development review work, not learner-readiness certification.

Daniel revised the allocation after the quota interruption. The current Codex
and Claude review effort covers the two KRK methods and KQK knight approach;
do not start additional Claude reviews of the remaining two queen methods.
For KQK half-board and KQK quarter-board, Daniel requested Gemini and Grok as
the two independent reviewers, one coordinated here and the other by Claude
Code. Each review still requires isolated written derivation, a separately
frozen measurement, and only then author-code comparison.

| Method | Work coordinated in this chat |
| --- | --- |
| KRK half-board | Claude local review fully finished, including code comparison |
| KRK quarter-board | Claude local review fully finished, including code comparison |
| KQK knight approach | Claude cloud review fully finished, including code comparison |
| KQK half-board | Argon first reading frozen; local full measurement running; approved Flash High continuation |
| KQK quarter-board | Argon first reading frozen; local full measurement running; approved Flash High continuation |

The Grok counterpart for the last two rows is assigned to Claude Code under
Daniel's revised plan. No counterpart review has been launched by this chat.
This allocation does not assert that reviews coordinated elsewhere are complete.

## Tool and model clarification

The installed Gemini interface is **Google Antigravity CLI, `agy.exe`**, rather
than a command named `gemini`. Daniel explicitly selected **Gemini 4 Argon with
high effort** for both methods and initially rejected fallback to Flash. Both
first readings use `gemini-4-argon-high`, with high effort explicitly requested.
After Argon returned provider quota HTTP 429 on 2026-10-26, Daniel explicitly
authorized Flash High and asked to retain this fallback in the review
instructions. Both installed CLI versions currently list only
`gemini-3.8-flash-high` for Flash High; his spoken/requested name "F4" is not
listed. Daniel confirmed the available **Gemini 3.8 Flash High** option. The
same-context handoff checks request `gemini-3.8-flash-high` and explicit high effort.
Preserve the existing contexts and document the model switch; it is not another
independent review. The [reusable instructions](../docs/instruction-litmus-test.md)
describe the workflow.

Before Daniel identified `agy.exe`, the coordinator found Grok on PATH and
briefly started a first reading. Daniel then explicitly said to drop that first
reading. Its coordinator and child process were stopped. Its partial material
is excluded from review results and must not be supplied to Gemini or resumed.
No Grok partial finding has been adopted or published as a review result.

## Gemini isolation setup

The installed Windows CLI is version 1.4.6. A fresh Windows HOME/USERPROFILE
successfully reused the existing account sign-in, and file tools denied a
harmless outside-workspace canary. The Windows terminal sandbox was unavailable:
the CLI reported missing process-security-environment support. No Windows
security setting was changed and no unsandboxed method review was started.

The coordinator downloaded the official Linux CLI, version 1.4.7, verified its
published SHA-512, and recorded binary SHA-256
`40349135371a8ed1f1af1e9f8b741de99174ae9fce6380b96c2d1f543480af7a`.
A separate Linux Google sign-in succeeded. Each review uses a fresh profile
containing only its OAuth token and restrictive settings, a new project and a
fresh model context inside a filesystem/PID namespace under WSL. Host home,
Windows files, author checkout, cancelled Grok material and other review
workspaces are absent. The generic probe executed a terminal command and
confirmed `/mnt/c` absent. Its nested terminal sandbox omitted the outer
PYTHONPATH, so the standard python-chess package is supplied read-only inside
the actual review workspace, with source hashes recorded. It supplies chess
mechanics only.

The fresh KQK half-board first reading receives the same two method inputs as
the other independent packets, plus that ordinary mechanics library. No method
implementation, earlier review, author result or explanation is available.
Credential values and authentication codes must not enter retained repository
evidence. First-stage artifacts are still pending; no Gemini verdict is claimed.

Argon's first large turn encountered repeated five-minute stream-idle timeouts
before saving a report. The coordinator preserved its event stream, stopped
that retry loop and resumed the same isolated context on the same model and
effort, splitting first-stage deliverables into smaller turns. The recovery
has saved a partial reading. This is connection recovery, not a Flash fallback
or author-code exposure; the completed first reading is still pending.

After the interruption, both report turns had ended with files saved. Each
coordinator process exited zero while the provider result said `ERROR`; the
exact responses and statuses are preserved, without assuming a cause. Neither
is presented as a completed first-reading review. Following Daniel's restored
usage instruction, both same-context reviews resumed independent source
creation, still with no author code, prior reviews or measured author results.
Their profiles and workspaces are separate from each other.
