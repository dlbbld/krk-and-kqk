# Access addendum, stage three

Date: 2026-11-18.

This addendum covers the comparison stage. `access.md` and `access-stage2.md` are unchanged. The independent reading, selector, access record, measurement harness, results, logs, and games were copied into `independent-snapshot/` and hashed before the author archive was opened. This file does not certify that the workspace was isolated, and it does not confirm the written instructions in full. The comparison verdict is in `comparison.md`.

## Model and session

The session prompt identifies the model as Grok 4.7, released by xAI. That is the identity given in this session. It is not an independent certification of the serving model.

The date in the session's user information is 2026-11-18. The operating system is macOS and the shell is zsh. The workspace path is `/Users/reviewer/gate-2026-11-18/grok/kqk-knight-follow`. This writing pass is the same session after earlier compaction. The compaction summary is a record of this session, not an author document.

## Tools and libraries

- The session's file and shell tools: read files, search file contents, list directories, write files, edit files, and run shell commands.
- Python 3.12 and `python-chess` 1.11.1, used for the frozen selector and for legal-move and terminal checks.
- rustc 1.97.1 and cargo 1.97.1. The author bins were built with `cargo build --release --bins` in `author-workspace`. The build finished in that environment. Smart App Control and WSL were not involved.
- The comparison dump binary `comparison-harness/target/release/author_policy_dump` calls the author `Play` API. It does not change the author source.
- No chess engine, tablebase, or network lookup was used.
- No browser was used.
- No MCP tool was called.

## User inputs

Three user messages, and no further clarification:

1. "Read prompt.md and instructions.md in this folder, then follow prompt.md."
2. "Your first-stage artifacts are saved. Read 02-measure.md in this folder and follow it."
3. "Your first two stages are complete. Read 03-compare.md in this folder and follow it."

## New inputs

- `03-compare.md`, SHA-256 `c0692337380605df9c15799455652a50292edd9490908fc328ce563b3aa72a52`
- `03-author-source.zip`, SHA-256 `1721bb31a5d4194dffafd37888c960cce8ef6740d0e1b99cd17e8b3d38b16ca8`, opened only after `independent-snapshot/SHA256SUMS` was written
- The zip extracted to `author-workspace/`

Author source identity used for the controller: package `krk-and-kqk` 0.7.0, `build_id` `f22ca3c8c77ccf8d`. `knight_follow.rs` SHA-256 `d2b29e0d1e16d3524b92d5343411702d68a26b9e4e3bfc939e9a8891a92ddeae`.

## Files read

Stage task and frozen independent files:

- `03-compare.md`
- `kqk_knight_follow.py` (phase entry, cages, target squares, rules 4.1 and 4.2, `select`)
- `comparison-summary.json`, `comparison-states.jsonl` (one representation example), `comparison-full.log`, `comparison-harness.sha256`
- `independent-snapshot/` was written as byte copies; the hashes were checked against the live tree before the zip was opened

Author files read after the snapshot:

- `author-workspace/Cargo.toml`
- `author-workspace/src/lib.rs`
- `author-workspace/src/kqk.rs`
- `author-workspace/src/kqk/knight_follow.rs` (whole file)
- `author-workspace/src/kqk/geometry.rs` (whole file)
- `author-workspace/src/kqk/position.rs` (whole file)
- `author-workspace/src/board.rs` (square indexing, `adjacent`, `knight_distance`, `empty_edge_line`, FEN parse)
- `author-workspace/src/bin/kqk_daniel.rs`
- `author-workspace/src/bin/support/cli.rs` (command dispatch through the queen labels)
- `author-workspace/src/bin/support/measurement.rs` (how `Method::Queen` calls `Play::moves` and `advance`, and the `moves` / `longest_line` CLI). The author's `audit` and `graph` commands were not run, and their statistics were not taken as a result.

The long-running-background-tasks skill body was opened before the release build and the full comparison. The other skill and workflow names were listed in the session prompt and were not opened. None of them is the KQK method.

## Commands

- `cargo build --release --bins` in `author-workspace` (exit 0)
- `kqk_daniel --knight-follow build-id` and `kqk_daniel --knight-follow moves` on `8/8/8/8/8/7Q/2k5/K7 w - - 0 1`
- `cargo run --release -- author-policy.txt` in `comparison-harness`
- `python3 comparison-harness/compare_kqk.py dev 2` (not a complete result; summary kept as `comparison-dev-2.json`)
- `python3 comparison-harness/compare_kqk.py full`, logged in `comparison-full.log`, exit 0
- One earlier full walk was killed because the queue stored duplicate states. Its partial stdout is `comparison-aborted-queue.log`. The partial `comparison-states.jsonl` from that walk was deleted and was not a result. The corrected harness has the hash above.
- After the official run, `kqk_daniel --knight-follow finish-squares` was piped every legal start and compared with `target_cages`. That check is described in `comparison.md`. It is not part of the hashed harness.

## Automatically loaded environment text

- The session system prompt, including the Grok 4.7 / xAI identity, tool instructions, and communication rules.
- The user information block and the user rules.
- The skill and workflow name list. Only the long-running-background-tasks body was opened.
- The compaction summary of the earlier part of this same session.

No project-specific memory or skill about KQK knight follow was loaded. No author result document beyond the source archive itself was read.

## Conversation trace

The original conversation and tool trace of this session is available. Turns before the stage-two addendum are in the compaction segments under `/Users/reviewer/.grok/sessions/%2FUsers%2Freviewer%2Fgate-2026-11-18%2Fgrok%2Fkqk-knight-follow/28cc3521-a58c-4b23-9b9c-65494b5cdbc2/compaction/`. This comparison stage is the live continuation and is not copied into a segment file by this addendum. `comparison-full.log` is the original stdout of the official comparison. It was not rewritten.
