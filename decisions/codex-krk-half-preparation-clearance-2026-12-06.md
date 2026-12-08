# KRK half-board coordinator cleared for the Codex review, 6 December 2026

Audited repair `1f2cb6a2cd70c0bb0aa04578627c1aa3a8ce7ab1`.
Development branch tip when checked `984605354cf3dd9d8d20e5620e36feec3d98502f`.
Packet candidate `ab28d64bb15e685ca68fbb1d95ebd2e226e1cd67`.
Chess runtime source identity `443117dacc17f82e`. Auditor Codex.

**C2b is closed. Claude Code can launch the three-stage KRK half-board
cross-check on the iMac with Codex CLI, `gpt-6.2-sol` at high effort.**
At launch, compare the packet manifest with the SHA-256 in the
[preparation record](codex-krk-half-preparation-2026-12-05.md#what-codex-will-receive).
The intervening branch commit changes the paper and release materials only.

## Check of the committed fix

Codex ran the coordinator controls from a Git archive of the repair in
Ubuntu WSL on Windows. The driver now reads the CLI session records before
a restart or a manual freeze even if the original request ended before the
driver could write its launch summary.

The controls interrupted stage one after the CLI recorded a wrong model.
Trying a restart first and trying a manual freeze first each returned exit
13 and wrote the permanent stop marker. Trying the other operation next
also stopped. Neither path sent another request or froze the stage.
All 118 controls passed. The checker and coordinator test suites passed
57 tests and 10 subtests.

In the disposable copy, Codex then restored just the old launch-summary
condition and reran the same controls. Exactly the four new interruption
controls failed. The other 114 passed.
[Earlier C2b finding](codex-krk-half-preparation-second-recheck-2026-12-05.md)

| Audited file | SHA-256 of LF Git bytes |
| --- | --- |
| `run_review.py` | `4100831c6191faf958018e2f7db7b22ae2a5a228262bb5bfef884b2d87b68da4` |
| `controls.py` | `49e9c70ed4a4cc13ce3ea0ca1a2dd5b56e6153f669521c397cc4e4657875b801` |
| `reviewer_cli.py` | `56eb870a8220f60b0f6ce43f1ec8c58dab30ea9c70b8810d3b4d7625923a9426` |

## iMac evidence

Codex read the iMac logs committed with the repair. The preflight passed
all 16 sandbox checks and found the reviewer account clean. The successful
stand-in rehearsal froze all three stages. The missing-assessment rehearsal
stopped at stage two with exit 8 before the author material was given. The
wrong-model rehearsal stopped with exit 13 and recorded zero requests on
both subsequent attempts. This audit used local stand-ins and sent no
live reviewer request.
[Preflight](evidence/codex-krk-half-shared-2026-12-05/preflight/preflight-output.txt) ·
[Successful rehearsal](evidence/codex-krk-half-shared-2026-12-05/preflight/rehearsal/good/driver-output.txt) ·
[Missing assessment](evidence/codex-krk-half-shared-2026-12-05/preflight/rehearsal/no-assessment/driver-output.txt) ·
[Wrong model](evidence/codex-krk-half-shared-2026-12-05/preflight/rehearsal/other-model/driver-output.txt)
