# Codex instruction review, 2026-10-26 — in progress

Instruction snapshot: `2d007c8`, runtime source identity `228c59ff10688b16`,
the same snapshot and exported inputs as the
[Claude review of the same date](claude-review-2026-10-26.md). These are
development materials, not a readiness verdict.

Daniel requested an independent review of KQK knight approach by OpenAI's
Codex, using GPT-6.1-Sol at reasoning effort **high** through his ChatGPT
login. The reviewer is model `gpt-6.1-sol` (Codex catalog display name
GPT-6.1-Sol) through Codex CLI 0.164.0. The CLI does not report a server-side
model build. Codex previously contributed to this project; this run uses a
fresh process and isolated inputs, rather than claiming that the model or
provider has never seen the project.

Daniel asked for KQK knight approach directly. The standing order of
2026-10-23 puts KRK half-board and KRK quarter-board first, and Codex has not
reviewed them in this round. Whether Codex should review those first was asked
and has not been answered; the departure is recorded here so that it is visible.

## Inputs and isolation

The initial inputs are the committed staged-review builder's `prompt.md` and
`instructions.md` for KQK knight approach, exported at `2d007c8`. Their LF
SHA-256 hashes are
`fe569cb5e64459cbf246dbf419cc26c32c7d43cfdde0596c05efed88dc85fee1` and
`be1d2187c0061b4fc1656d13bcf038059c8777e4c3fa03026f3bde70ce0f2977`, identical to the
[packet manifest](evidence/codex-review-2026-10-26/kqk-knight-approach/setup/packet-manifest.json).
Definitions and playing instructions are included; explanations, examples,
project code, tests, history, earlier reviews and measurements are not. No
author clarification was provided.

The coordinator is Claude Code in a cloud container. The reviewer ran inside a
Bubblewrap 0.9.0 filesystem, PID, IPC and UTS namespace containing only `/usr`,
selected `/etc` files, the native Codex binary, a fresh credential-only
`CODEX_HOME`, an empty home directory, the review workspace and a read-only copy
of python-chess 1.11.2 (sdist SHA-256
`a8b43e5678fdb3000695bdaa573117ad683761e5ca38e591c4826eba6d25bb39`). The
repository checkout, its history, the coordinator's home and every earlier
review workspace were absent. Codex web search, plugins, apps, browser,
computer use, memories, hooks and sub-agents were disabled.

The Codex process reached OpenAI through the session's egress proxy. Model
shell commands ran in Codex's own workspace-write sandbox with network access
disabled and a cleared environment; an isolation check showed that a direct
HTTPS request from a model command fails at name resolution, `/work` is
writable and the chess library is read-only. The fresh `CODEX_HOME`, which the
CLI must read, contained the login file; the model was not asked to read it.

Codex adds its standard system prompt, its environment description and a list
of its bundled generic skills (imagegen, openai-docs, skill-creator,
skill-installer). No `AGENTS.md`, memory or project material was loaded. The
environment description names `/work/.git`, `/work/.agents`, `/work/.codex` and
`/work/.aws` as protected paths; these are Codex defaults and the directories
did not exist.

The launcher went through four retained versions in the
[coordinator folder](evidence/codex-review-2026-10-26/coordinator/). Version 1
was used only for a tool-free probe, which returned `OK`; its trace retention
stopped at a credential guard that found the ChatGPT account identifier in
Codex's local state database. Version 2 retains only the session rollout,
`config.toml` and last message, with account and user identifiers redacted
and both hashes recorded. Version 3 mounts `/etc/alternatives` so `python3`
resolves. Version 4 enables the network-disabled command sandbox and ran the
first reading. The probe and isolation checks are retained under
[setup](evidence/codex-review-2026-10-26/kqk-knight-approach/setup/).
Credentials, account identifiers, local state databases and the installation
id are excluded from all evidence.

## KQK knight approach first reading frozen

The run lasted from 08:23:59 to 08:50:44 UTC. It then stopped with
`turn.failed`: **You've hit your usage limit … try again at 11:10 AM**, the
ChatGPT plan limit, and the CLI exited 1. By then Codex had written every
requested deliverable. Its `access.md` dates from 08:27 and says that a final
file and command inventory would be appended after the checks; that addendum
was not written. The original structured event log and redacted rollout retain
the actual commands and access.

The [first-reading snapshot](evidence/codex-review-2026-10-26/kqk-knight-approach/reading/manifest.json)
retains the [reading](evidence/codex-review-2026-10-26/kqk-knight-approach/reading/work/reading.md),
independent selector `method.py`, local checks, five games, usability
predictions, access report, exact inputs and full trace. It was frozen before
any measurement or author-code access.

Its five local games mate in 17, 9, 10, 7 and 1 White moves; these are examples,
not a full-domain result. It reports no **DEEP RED — INSTRUCTION/CONTINUATION
MISMATCH**, no observed starred-rule zero or multiple-move case, and no
operational instruction gap in the performed checks. It records two findings:

- **U1:** a 2×2 cage is both a one-rank and a one-file cage, so the cage lock
  square lookup has two prescriptions. The witness is already mate under ZB1,
  so no reached K3 failure is shown; reachability is unmeasured.
- **U2:** F2 does not say which edge is meant when the queen is on a board
  corner. This is a diagnostic state imposed by the reviewer, not a
  demonstrated reached state; the reviewer argues a valid cage already
  excludes it.

These remain first-reading findings until measurement establishes their scope.
No adopted instruction or production controller is changed by this review.
AI usability opinions are predictions, not evidence of actual human learners.

## Exact continuation

The ChatGPT usage limit is the current external blocker; it announced a reset
at 11:10 (time zone as displayed by ChatGPT). After the reset, run the
measurement stage in a fresh isolated context that receives only this frozen
first reading, its own selector and `02-measure.md` from the packet. Freeze
that stage before supplying `03-compare.md` and the author source. No other
method has been started with Codex. No release or
learner-readiness claim is authorized or implied.
