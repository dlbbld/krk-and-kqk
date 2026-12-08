# Second recheck of the Codex KRK half-board coordinator, 5 December 2026

Audited commit `d91881790e7beff89e0514fdd7f9063d77b854fc` on
`codex/post-0.8.0`. Packet candidate
`ab28d64bb15e685ca68fbb1d95ebd2e226e1cd67`. Chess runtime source identity
`443117dacc17f82e`. Auditor Codex. Coordinator for the planned review
Claude Code.

**Verdict: the three requested repairs pass. Hold the live review on this
commit until the interruption case below is fixed.** This recheck used
the committed files and local stand-ins in Ubuntu WSL on Windows.

## Verified repairs

- **C1a.** Missing, empty, whitespace-only and non-text turn IDs fail
  the final settings check. A wrong effort remains a settings problem
  even when its turn has no ID.
- **C1b.** The stage-two baseline already includes stage one's turn
  before the stage-two request. An interrupted stage with no new
  answered turn cannot be frozen by hand. Removing the baseline also
  prevents the manual freeze and blocks the restart of that stage.
- **C2a.** Incomplete evidence with otherwise valid settings returns
  exit 14. A restart with complete evidence can finish all three stages.
  The existing wrong-model path persists exit 13 and blocks restart
  and manual freeze.

All 114 coordinator controls, 57 pytest cases and 10 subtests passed.
The published iMac preflight passed all 16 sandbox checks and reported
a clean reviewer account. The wrong-model rehearsal recorded zero
requests after the stop, on both restart and manual freeze. The
preparation also reports a successful replay of the earlier real probe
records. The reviewed commit leaves the packet builder, pinned settings,
sandbox profile, shared checkers and chess source unchanged.
[Earlier findings](codex-krk-half-preparation-recheck-2026-12-05.md) ·
[Repairs after the recheck](codex-krk-half-preparation-2026-12-05.md#repairs-after-codexs-recheck) ·
[iMac preflight](evidence/codex-krk-half-shared-2026-12-05/preflight/preflight-output.txt) ·
[Wrong-model rehearsal](evidence/codex-krk-half-shared-2026-12-05/preflight/rehearsal/other-model/driver-output.txt)

## C2b. Interruption before the launch summary hides a recorded settings failure

The driver writes the launch summary after the CLI process exits, but
the CLI writes its session records during that process. The pre-request
and manual-freeze settings gate reads those records only if a launch
summary already exists.

In the local stage-one stand-in, the driver was interrupted after the CLI
session had logged a wrong model, with the stage baseline on disk and
no completed launch summary. A manual freeze returned exit 14 and left
no permanent stop marker. A restart sent one additional stand-in request,
then stopped with exit 13 upon checking the session. Complete
deliverables did not get frozen, but the known wrong-model record
should have stopped the restart before that request.

Read the session records whenever the CLI supports that check, including
when the first request left no launch summary. The non-final check
already accepts an empty store in a fresh review. In an isolated copy of
`d9188179`, the sole change was in `settings_gate()`:

```diff
-    if run.cli.records and any(run.out.glob('*-launch.json')):
+    if run.cli.records:
```

Separate stand-ins then tried restart first and manual freeze first.
Both returned exit 13, wrote the permanent stop marker, sent zero extra
requests and left the stage unfrozen. All 114 coordinator controls also
passed with that one-line change in the disposable copy.
[Settings gate and launch summary](../tools/review_coordinator/run_review.py)

## Audited versions

| File | SHA-256 of LF Git bytes |
| --- | --- |
| `reviewer_cli.py` | `56eb870a8220f60b0f6ce43f1ec8c58dab30ea9c70b8810d3b4d7625923a9426` |
| `run_review.py` | `c3fffcd62f8d9e5c8542672c4ff0452c52291fc64f672c7fec695a9f392f4ed9` |
| `controls.py` | `4a07615fdf99de6fcb15f7d34d7eea86aca23c012e78127f7de66030decd3768` |

The iMac evidence was read from the branch. This audit did not send
a live reviewer request or run a new preflight on the iMac.
