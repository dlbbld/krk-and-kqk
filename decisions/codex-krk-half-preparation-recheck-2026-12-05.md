# Recheck of the Codex KRK half-board review coordinator, 5 December 2026

Audited commit `6a5aa13940fc8176b0c3b7e6614052897a8ce673` on
`codex/post-0.8.0`. Packet candidate
`ab28d64bb15e685ca68fbb1d95ebd2e226e1cd67`. Chess runtime source
identity `443117dacc17f82e`. Auditor Codex. Coordinator for the planned
review Claude Code.

**Verdict: hold the live run on this commit.** The two original audit
cases are fixed. Three further local controls found that incomplete
evidence can still pass or be treated inconsistently. They tested
session records and stage control flow with stand-ins on Windows
under Ubuntu WSL.

## Verified repairs

- **C1, original case.** A normal completion with turn settings but
  without session, response and tool evidence now fails. Stale
  responses for earlier turns do not satisfy a new turn with a valid
  ID. The published preparation reports that the repaired parser
  accepted both requests in the earlier real Codex probe. The local
  recheck reproduced the controls with the committed stand-in.
- **C2, original case.** A detected wrong model now writes
  `settings-check-failed.txt`. A restart sends zero requests and a
  manual freeze refuses otherwise-complete deliverables. The local
  control and the published iMac rehearsal agree.
  [Wrong-model rehearsal](evidence/codex-krk-half-shared-2026-12-05/preflight/rehearsal/other-model/driver-output.txt)

All 105 coordinator controls and 57 pytest cases with 10 subtests
passed. The documented iMac preflight passed all 16 sandbox checks and
reported a clean reviewer account. The candidate instructions, chess
source, shared checkers and live settings are byte-identical to the
prior audit. This recheck made no live request and did not run the
iMac preflight.
[Original audit](codex-krk-half-preparation-audit-2026-12-05.md) ·
[Repairs and evidence](codex-krk-half-preparation-2026-12-05.md#repairs-after-codexs-audit) ·
[iMac preflight](evidence/codex-krk-half-shared-2026-12-05/preflight/preflight-output.txt)

## Remaining findings

### C1a. The final check accepts two records with no turn identifier

In a copy of the valid stand-in session, omit the turn ID in both its
turn context and its response usage record. The final check reports
no problems and lists `None` as the turn added by the request.
The parser converts absent IDs to the same string, so the response
appears to match a turn even though neither identifies it.

Require a present, nonempty turn identifier in the evidence used by
the final check. A partial record can wait during a running request.
An unidentifiable turn or response must not satisfy the completed
request.
[Session parser](../tools/review_coordinator/reviewer_cli.py)

### C1b. Manual freeze can use an earlier stage's response

In the local flow stand-in, finish and freeze stage one. At stage two,
simulate interruption with the stage-two deliverables present but
without its launch record or a recorded turn. The real manual-freeze
path returns 0 and freezes stage two. The audit line says that
`turn-1`, the stage-one turn, was added by stage two. The stage-two
proxy offset exists before any launch and is the only required marker
of a started stage. With no launch record, the manual freeze defaults
to an empty baseline and counts the earlier turn.

Require a saved baseline for the requested stage before using an
answered turn as evidence for that stage. For an interrupted launch
to be recoverable, save the baseline before the CLI starts.
[Manual freeze](../tools/review_coordinator/run_review.py)

### C2a. One exit 13 does not persist the stop

In the stand-in case covered by the new manual-freeze control,
interrupted requests leave complete deliverables and no recorded
response. Manual freeze refuses with exit 13, but this branch calls
`stop(13, ...)` without recording the failure marker. A restart of
the same stand-in run sends four more requests and exits 8. This
contradicts the documented guarantee that exit 13 is final. The
original wrong-model failure path does persist its marker.

Use the persistent disqualification path for exit 13. If recovery
from incomplete evidence is intentional, give it a distinct exit
status and document and test the allowed recovery.
[Driver failure handling](../tools/review_coordinator/run_review.py)

## Audited versions

| File | SHA-256 of LF Git bytes |
| --- | --- |
| `reviewer_cli.py` | `f29cc6ea6464329812f1e237046c26aa0c3397e18ee93d56bfc3998881e58331` |
| `run_review.py` | `59f57c9becde4720a760c7d223ba04113c0328835d46ecda0353209595aaefdd` |
| `controls.py` | `df74d41c3919b747d8f171f13aa74f0148b2e9aadaa6696527944a8333cfdcb1` |
