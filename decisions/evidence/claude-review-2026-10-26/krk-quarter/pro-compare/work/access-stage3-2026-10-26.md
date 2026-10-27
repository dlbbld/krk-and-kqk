# Stage-three access addendum (dated 2026-10-26)

This adds to the frozen `access.md` (`450834a4…6433385`) and
`access-stage2-2026-10-26.md` (`23646da7…dcb5`). Both are unchanged.

## Model, date, environment

- Claude, model ID `claude-opus-5-5` (Opus 5.5), as reported by the environment, running
  as an agent in Claude Code. I cannot verify the serving build or weights. This is a
  fresh context: I knew stages one and two only from their retained files.
- Date 2026-10-26. The work ran from the pre-access snapshot at 12:14:17Z to the end of
  writing, around 12:39Z (UTC; the last frozen-file re-check ran at 12:38:48Z).
- Linux on WSL2 (`/work`, read-only `/author`), 12 CPUs, 7 GB RAM. Python 3.14.4,
  python-chess 1.11.2. rustc and cargo 1.96.0 (2026-05-25). Writable `CARGO_TARGET_DIR`
  was preconfigured as `/work/author-build`. The oracle crate used a separate target
  directory, `/work/stage3/oracle-target`.

## Order of access

1. Read my frozen artifacts: `03-compare.md`, `prompt.md`, `instructions.md`,
   `reading.md`, `measurement.md`, `02-measure.md`, both access records,
   `comparison-packet-manifest.json`, `src/krk_method.py` and
   `stage2/harness/krk_adapter.py`. Also the stage-two summaries
   (`full-v1/summary.json`, `independent-v1/summary.json`) and the first records of
   `full-v1/per_start.jsonl` and `chunks.jsonl`.
2. **Before opening any author file:** hashed all 76 files in `/work`
   (`stage3/hashes/work-sha256-before-author-access.txt`, 12:14:17Z). They match the
   earlier freeze lists. A plain `ls` of `/author` (names only) had already been run at
   the start of this session.
3. Read `coordinator-provenance/*`: both access JSON files (by script), the count and
   full logs (head and tail), the manifest, and the trace `measurement-stream.jsonl`
   (by script: Write/Bash tool calls and the final result).
4. Hashed `/author` (12:14:45Z). All 21 files match `comparison_source_sha256_raw` in
   the packet manifest.
5. Author files read in full with `cat`: `Cargo.toml`, `Cargo.lock`, `src/lib.rs`,
   `src/krk.rs`, `src/krk/quarter.rs`, `src/board.rs`, `src/core.rs`,
   `src/bin/krk_daniel.rs`, `src/bin/support/cli.rs` and
   `src/bin/support/measurement.rs`. The Read tool is confined to `/work`, so I used
   `cat`, which is read-only.
6. Partly seen: one `grep -rn empty_edge_line /author/src`, which printed single lines of
   `krk/half.rs`, `kqk/half.rs`, `kqk/quarter.rs` and `kqk/knight_approach.rs`. Those
   files were not otherwise read. Not read at all: `krk/half.rs`,
   `krk/half_one_strip.rs`, `kqk*` and the other binaries, beyond their compilation.

## New inputs, tools and source identities

| Input | Identity |
|---|---|
| Author source tree `/author` | 21 files, SHA-256 per `stage3/hashes/author-source-sha256.txt` (= packet manifest); `source_commit` 8778492… per the manifest (not verifiable here: no git metadata, and git was not used) |
| Author build | `cargo build --release --bins --manifest-path /author/Cargo.toml`, exit 0, 12:18:21–12:18:31Z; `krk_daniel` `eb53dd1d…44c6`; build-id `e4e7d81c5b593e36` (= manifest `runtime_source_identity`) |
| Author CLI output | `krk_daniel --quarter build-id`, `labels`, `audit` (12:18:36–38Z) and `graph` (12:18:46–49Z, gzip-retained) |
| Comparison oracle | `stage3/oracle` (`main.rs` `4123fd9c…`, `Cargo.toml` `4211f201…`, `Cargo.lock` `454cd0b0…`), binary `9a9387b0…`; links `/author` read-only by path |
| Comparison and analysis scripts | `stage3/harness/*.py`, `stage3/controls/*`; every hash recorded before its run in `stage3/hashes/` |

No author documentation, explanation, test, measurement file or prior review was
provided or used. The comparison packet's `03-author-source.zip` was not present; the
same content was mounted at `/author`, and the hashes match. No clarification was
received. No web or project retrieval was used, and nothing was downloaded.

## User instruction for this stage

One message. It told me to:

- read my own frozen artifacts and `03-compare.md`, and only then compare with
  `/author`;
- build with the given cargo command;
- compare every candidate, reply and successor memory from every legal start;
- preserve all originals;
- add the comparison harnesses and the three comparison files;
- record hashes before execution, raw logs, commands and this addendum;
- reconcile any `coordinator-provenance/` missing-evidence claims separately;
- distinguish uncertainties actually encountered from alternatives listed for
  completeness;
- repair neither selector nor method.

It also said no playing clarification or web retrieval is available.

## Automatically loaded context

The harness system prompt: generic agent instructions plus date, platform and model ID.
It also attached the user's e-mail address and a git-attribution reminder; neither was
used in any artifact. I saw no project memories, skills, CLAUDE.md or AGENTS.md.

## Denied or failed actions (retained, not hidden)

- My first build command, which combined `df`, the build and `git -C /author status`,
  was denied by the permission layer. I reran it without git. Git was never used.
- The Read tool refused `/author/...` paths because it is confined to the working
  directory, so I used `cat`.
- Verifier v1 (`verify_states.py`) had a list-order bug (130,382 false flags). It is
  retained with its output. v2 is a separate file with its own hash.
- Reconstruction v1 kept only final versions. v2 adds snapshots; both are retained.
- Control m1 was inconclusive on 40 starts. I reran it on 5 dedicated starts; both
  results are retained.

## Workspace side effects

- New: `stage3/`, `author-build/` (cargo target), `comparison.md`,
  `comparison-summary.json`, `comparison-states.jsonl` (a hard link to
  `stage3/runs/full-v1/comparison-states.jsonl`) and this file.
- No pre-existing file in `/work` was modified. `/author` is unchanged; its hashes were
  re-checked after both cargo builds.
- Scratch trees `stage3/runs/rerun-smoke-controls/` and
  `stage3/runs/reconstructed-smoke-versions*/` hold copies, not the originals in
  `stage2/`.

## Trace

No conversation or tool trace file is available to me inside the workspace for this
session. The actions are documented by the retained scripts, the logs in `stage3/logs/`
and the hash files in `stage3/hashes/`.
