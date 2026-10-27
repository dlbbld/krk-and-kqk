# provenance-reconciliation.md: coordinator provenance vs. the frozen stage-two record (dated 2026-10-26)

This is a separate addendum. `measurement.md` and `access-stage2.md` are frozen and **unchanged**
(hash check in `comparison/logs/originals_sha256_after.txt`). It reconciles their statements about
missing evidence with the files in `coordinator-provenance/`. Those files were first made available
to me in this stage-three session. I read them **after** freezing the earlier stages and
**before** writing this note. The frozen assessment (results, findings, verdicts) is not revised.
Only the evidence status of the listed items changes.

Check script: `comparison/harness/provenance_check.py` (v2, sha256
`1c48441cb2c3ba54b3116c9c57e74ad1f2d255e17d0fab1fe38e581e0b0e18d2`; v1 `03ea049f…` kept in
`comparison/harness/versions/`). Log: `comparison/logs/provenance_check.log`. The v1 log is kept as
`provenance_check.run1-v1-misaligned-line-compare.log`. Its section 3 compared the two stdout logs line
by line without alignment and so reported "0 identical"; that was an artefact of my script, and v2 corrects it.

## Hash verification

- Each of the 6 `full-v4/*` hashes and the 3 coordinator trace hashes in `coordinator-provenance/manifest.json`
  matches the file present.
- The coordinator's run record (`coordinator-measure-access.json`) lists 267 input files with hashes.
  All 267 are identical to the files now in `/work`.
- The record states harness `7cc28b63…`, selector `769c0a51…`, `--unshare-net` in the sandbox command,
  "Unshared; no network interface or author-code mount", "modifications: None to selector or
  measurement harness", exit 0 and 51.2 s.

## Item-by-item reconciliation

| Frozen statement (where) | What the provenance shows | Status now |
|---|---|---|
| "**Not retained:** the stdout/progress log of the full run" (measurement.md §2; also §7.8). The access addendum says the same. | `coordinator-measure-stdout.log` (sha256 `8efc15c7…`, hash in manifest) is the original stdout. stderr is 0 bytes. It reports 382,496 nodes and 640,464 edges, 0 cycles, P=0 Q=0 repetition, witness errors 0 and "end exit status 0". Timestamps run 04:06:29Z to 04:07:20Z. After timestamps and timings are removed, it differs from my reproduction log (`stage2-analysis/repro-v4-by-reviewer/stdout.txt`) only in the `--out` path, the start time and my reproduction's own header/footer lines. | **Now available** as a coordinator-supplied original. The frozen statement was accurate for the files I had then. I did not recreate this log; the coordinator supplied it. |
| "Who made `longest.pgn` and when is not recorded"; "I assume the coordinator extracted it" (measurement.md §2, §7.8) | manifest `derived_artifacts`: "Extracted verbatim PGN value from original summary.json". `longest.pgn` hash matches the manifest. | **Resolved by the coordinator's statement.** The assumption in measurement.md is consistent with it. No time is given. |
| "I cannot see the coordinator's commit of v4: there is no git repository" (measurement.md §2) | manifest `committed_harness: e2c788f`; the run record gives `committed_inputs: e2c788f`. | **Stated but still unverifiable here.** No git repository is available. The commit id is the coordinator's claim. The input hashes it lists do match. |
| "I have no conversation trace of the interrupted preparation" (measurement.md §7.8; access-stage2.md table) | `measure-prepare-stream.jsonl` (980 lines) and `measure-prepare-access.json`. The session started 03:41:01Z and finished 04:01:57Z, exit 1, after 28 turns. The result is `is_error: true`, `terminal_reason: api_error`, "Credit balance is too low". The init model is `claude-opus-5-5` (62 assistant messages from that model id, 1 `<synthetic>`). Claude Code CLI 2.1.310. API-key authentication, with the key "never recorded". There were no Write/Edit tool calls: `harness/krk_harness.py` and `harness/harness_controls.py` were written through Bash redirection. The hashes of harness v4, controls v2 and the selector appear in its tool results. One permission denial was recorded (a compound `git status` listing). | **Trace now available.** The billing interruption described by the coordinator is confirmed by the trace. The trace was supplied as a provenance input. It is not my memory, and I have still not "remembered" that session. |
| "According to the coordinator it was interrupted by a billing error"; "API-authenticated" (access-stage2.md) | As above: "Credit balance is too low"; `apiKeySource: ANTHROPIC_API_KEY`. | **Confirmed by the trace.** |
| Model of the preparation session "cannot verify" (access-stage2.md) | The trace's init record and message metadata name `claude-opus-5-5`. | **Recorded in the trace.** I report what the trace states and have not verified it independently. The first-stage model in `access.md` remains **unknown**: no provenance for stage one was supplied. |
| The preparation launcher asked for `measurement-plan.md` | No such file exists in `/work`, and the trace shows no write of it before the billing stop. | **Newly noted gap.** That deliverable of the interrupted session was never produced. The later stage-two documents (`measurement.md`, `access-stage2.md`) do not claim it exists. |
| "graph … not retained" (implicit in measurement.md: only outputs were kept) | manifest `graph_retention`: "In-memory graph was not saved by the original harness; reproduce with recorded command". | Consistent. My stage-two reproduction and the stage-three paired graph regenerate it (382,496 states). |

## What this does not change

- The figures in `measurement.md` (175,168 starts, all succeeding, max L 47, mean L 21.982188527584945, RED 0,
  (*) 0, gaps 0) and the open interpretation points there (F7, F5, F8 and combinations) are unchanged.
- Nothing in the provenance supplies a playing instruction, an intended reading or an author result.
