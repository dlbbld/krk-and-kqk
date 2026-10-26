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
| KRK half-board | Frozen; evidence below | Preparation interrupted by API billing error | Pending |
| KRK quarter-board | Pending | Pending | Pending |
| KQK knight approach | Pending | Pending | Pending |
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

The coordinator may execute this exact, committed v4 harness without changing
it, in a separate isolated workspace, to retain useful measurement results while
API access is unavailable. Such an execution is labelled as coordinator-run
measurement of Claude's frozen code, not a completed Claude report or code
comparison. Further Claude review remains dependent on restored API access.
