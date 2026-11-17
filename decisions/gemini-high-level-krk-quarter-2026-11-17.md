# Gemini high-level review of KRK quarter-board

Status: initial independent reading and implementation running. No findings
or completed independent measurements are claimed at this checkpoint.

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
