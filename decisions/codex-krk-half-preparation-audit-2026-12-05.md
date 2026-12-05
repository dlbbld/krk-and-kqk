# Audit of the Codex KRK half-board review preparation, 5 December 2026

Audited commit `b56b8873bb1866d7e1ff366be988bf6a87f24548` on
`codex/post-0.8.0`. Packet candidate
`ab28d64bb15e685ca68fbb1d95ebd2e226e1cd67`. Chess runtime source identity
`443117dacc17f82e`. Auditor Codex. Coordinator for the planned review
Claude Code.

**Verdict: the preparation is published and the packet matches. Hold the
live review on this coordinator version until the two record checks below
are fixed and their controls pass.** This audit used the committed files
and local stand-ins on Windows with Ubuntu WSL. No request reached a
live reviewer during this audit.

## Publication and isolation

The remote branch held the preparation commit. Its record identifies
the published artifacts as preparation, reports that the iMac probes
received no method content and states that the live review had yet to
start. The preflight and rehearsal files are coordinator evidence.
The generated stage-one archive contains exactly `instructions.md`,
`prompt.md` and `selector-interface.md`. The stage driver gives those
three files initially, gives the blind result after the first freeze,
and gives the author archive after the second freeze and completed
comparison. A public preparation record is compatible with a blind
first stage when the reviewer cannot reach the checkout, prior results
or the coordinator's folders.
[Preparation record](codex-krk-half-preparation-2026-12-05.md) ·
[Stage inputs and driver](../tools/review_coordinator/run_review.py)

The packet regenerated from the pinned candidate. The manifest matched
the published SHA-256
`aa9f02e09e4eb88c2ed31fc9c00eaf257a01db613e3868e0f539632b6bf57a78`.
All three shared program hashes matched the settings. The graph from the
earlier Windows build matched the published graph SHA-256
`d1360df93efb45070bf6165fac7969617e90042449f3f6f16f8af69697ae8ed2`.
The preparation commit changed no chess source or method document.
The published iMac probe records `gpt-6.2-sol` at high effort for two
turns and seven responses, and lists the permitted local tools. The
probe is evidence for its own requests. The live review still needs
the same verification on its own requests.
[Manifest](evidence/codex-krk-half-shared-2026-12-05/preflight/packet-manifest.json) ·
[Settings](../tools/review_coordinator/settings/codex-krk-half-2026-12-05.json) ·
[Probe record](evidence/codex-krk-half-shared-2026-12-05/preflight/probe/probe-continued-recorded.txt)

## Findings

### C1. Missing session, model and tool evidence passes the final gate

`Codex.recorded()` rejects no files, no turn settings, more than one
recorded session and any observed mismatch. It accepts a session file
containing just the requested turn settings. A local stand-in with one
`gpt-6.2-sol` / high `turn_context` and no other records returned no
problems. Its report said “sessions: none”, “responses recorded: none”
and “tools offered: none recorded”. The same check is used after the
request, so a completed request can pass with missing evidence or
only earlier evidence.

Require evidence tied to the completed request: the session ID should
match the launched session, and the request should have verified model,
effort and tool records. Allow an incomplete record during an active
request while it is being written. A missing record at the final check
should prevent freezing.
[Session parser](../tools/review_coordinator/reviewer_cli.py) ·
[Final check](../tools/review_coordinator/run_review.py)

### C2. A recorded model stop does not carry through restart or manual freeze

A stand-in saved complete stage-one deliverables and recorded a different
model. The driver stopped at exit 13 and left the stage unfrozen, as
expected. A second invocation sent one more request before stopping
again. With the same recorded failure present, the coordinator's
manual freeze path froze the complete deliverables and the resulting
checksum list verified. This demonstrates that a stage can enter the
frozen sequence after failing the setting gate.

Require a clean setting check before another request can start or a
stage can be manually frozen. Preserve the failed run as evidence and
require a fresh qualifying run when the record shows another model,
effort or disallowed tools. Keep manual freezing available for an
interrupted request that has complete deliverables and verified
settings.
[Driver and manual freeze](../tools/review_coordinator/run_review.py)

## Verification and scope

- All 90 coordinator controls passed at the audited commit.
- The review checker and coordinator test files passed 57 tests and
  10 subtests on WSL, with their retained fixtures present.
- The separate local stand-ins reproduced C1 and C2. They performed no
  live reviewer requests.
- The existing manual packet-manifest check remains necessary on the
  launch machine. The audit independently verified the published copy.
- Claude Code's planned run is a fresh Codex cross-check. Codex helped
  develop the project, so the preparation correctly excludes it from
  the publication gate's two other reviewers.
  [Publication gate](../publication-readiness.md)

| Audited file | SHA-256 of LF Git bytes |
| --- | --- |
| `reviewer_cli.py` | `9ab65ee3c325722c952e23a82971473b905b4c414c890f9c5a4feee5fec53e8a` |
| `run_review.py` | `b740d15372d984dcc3001834fa3caa863f27c1197451d1295e0654fe0c62b697` |
| `codex_sandbox.sb` | `50ea041f5f01689c85b64ca1dff85acef2dda92c8a7964d8446964914d50aa78` |
