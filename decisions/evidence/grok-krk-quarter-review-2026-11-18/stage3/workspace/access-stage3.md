# Access, stage three

Date: 2026-11-18.

Model and provider: Grok 4.7, released by xAI. That is the identity given for this session. No finer build id was supplied.

This file is the stage-three addendum. `access.md` and `access-stage2.md` were not edited.

The session is the continuation of the workspace session that wrote the first-stage and second-stage files. A compacted summary of the earlier part was in the continuation prompt. The pre-compaction tool trace under `/Users/reviewer/.grok/sessions/%2FUsers%2Freviewer%2Fgate-2026-11-18%2Fgrok%2Fkrk-quarter/9ba6cdc7-1ddc-4176-9ad7-a5f43a8b9b4a/compaction/` was not opened in this stage.

User input in this stage: one request, to read `03-compare.md` and follow it.

## Snapshot before the author archive was opened

The independent snapshot was already on disk at `independent-snapshot/`, time `2026-11-18T01:51:53Z` in `SNAPSHOT_TIME.txt`. This stage checked `SHA256SUMS` (33 files) against the workspace copies before extraction. The check passed. The author zip was still unopened at that check. Its SHA-256, in `independent-snapshot/author-zip.sha256` and recomputed this stage, is `1721bb31a5d4194dffafd37888c960cce8ef6740d0e1b99cd17e8b3d38b16ca8`.

Frozen inputs re-hashed after the comparison and unchanged: `krk_quarter.py` `f7fa2a5f53c6cfe8eb11c97b1bb0d6f2eaf1ece29d5461d80adb97ee0d616eac`, `measure_krk.py` `b6243104c5df4be65e3fb2ebc2ece79ff9879ea0d78c7b8f4bdaee51b5067200`, `instructions.md` `ed640189a0682ddbdabb0221e85f4185ef89e6502c014c2f76710376f297455a`, `reading.md` `bdab46cb9e8898f9359db18c8b01c8367c2fa9944589f0819e93d564e4fdee86`, `access.md` `242ffe765ede79f2c63b0f398fb7481a78f698e6157782fd8bd18a2881a6b5d1`, `access-stage2.md` `3152969efd1fe4a8efb774d2398c8aace45cdcaa30d11bdad7aa3899f20ce83b`, `measurement.md` `73348ea13d829b2d424687d0896f33b41c0ec34cdfe91c2b9ec672892bf94f3d`.

## Author source

Extracted to `author-workspace/` inside this workspace. A sibling directory outside the workspace was not writable from this session. The archive was not unpacked into `independent-snapshot/`.

Identity: package `krk-and-kqk` version 0.7.0, edition 2024. Controller `author-workspace/src/krk/quarter.rs`, SHA-256 `ebf2b22b578e2f91ee722b7d05c0e2796098d1d55b857e4be4b95e57b3b9a16e`. CLI `krk_daniel --quarter`. Author `build_id` printed by the binary: `f22ca3c8c77ccf8d`.

Build, on this machine, not under WSL: `cargo build --release --bins` in `author-workspace`. `rustc` 1.97.1 (`8bab26f4f 2026-07-14`), `cargo` 1.97.1 (`c980f4866 2026-06-30`), Darwin arm64. The release build finished in 8.66s, exit 0. Binary `author-workspace/target/release/krk_daniel`, SHA-256 `6b559adbf4c449e730f1c1b6ac0f15af8544a0ef0af1af177809dd9dae7a6bf9`. No Smart App Control prompt occurred. Security settings were not changed.

Graph command, exit 0, 2026-11-18T02:09:44Z to 2026-11-18T02:09:45Z:

```
author-workspace/target/release/krk_daniel --quarter graph
```

Stdout: `compare-logs/author-quarter-graph.tsv`, SHA-256 `0f44f67857fd14955a424c9031a88582d46f6ea7f3d3680ea8693b675639d523`. Run notes: `compare-logs/author-graph-run.txt`. Stderr was empty.

## Files read this stage

`03-compare.md`. `independent-snapshot/SHA256SUMS` via the hash check. Portions of frozen `krk_quarter.py` (memory, selection, phase entry, corner task, rules 3.2 through 5) and `measure_krk.py` (the legal-start test and `fen` helper), read and not modified. `access-stage2.md` was read while writing this addendum.

Author files read: `Cargo.toml`, `src/lib.rs`, `src/krk.rs`, `src/krk/quarter.rs` (the controller, entire file), `src/bin/krk_daniel.rs`, `src/bin/support/cli.rs`, `src/bin/support/measurement.rs` (state, choices, graph, lengths, and `print_moves`), `src/board.rs` (square and FEN encoding), `src/core.rs` (legality and move generation). The other method modules (half-board, KQK, and the quarter experiments) were not used in the comparison and were not read.

Environment loaded with the prompt: general communication and task-conduct rules, and the list of bundled skill and workflow names. This stage opened `/Users/reviewer/.grok/bundled/skills/long-running-background-tasks/SKILL.md` before the build and the comparison run. The other listed skill and workflow files were not opened.

## Tools and the comparison harness

Tools: the workspace shell, file read, file write, and search. Python 3 with python-chess, the same library the stage-two measurement used for boards, legal moves, and terminal detection. It did not choose method moves. The author binary supplied the author move lists, labels, replies, successor states, and per-start lengths.

Harness `compare_krk.py`, SHA-256 `1e04515b5a40dbd224b8e8575fd424ad2dae6094853821209ab79245e6328f72`. The digest was written to `compare-logs/harness-compare.sha256` before the process that produced `comparison-summary.json`. That process ran from 2026-11-18T02:11:02Z to 2026-11-18T02:12:27Z, exit 0. Log: `compare-logs/compare-run.log`. Outputs: `comparison-summary.json` and `comparison-states.jsonl` (empty mismatch file). Report: `comparison.md`.

This stage is a comparison of two programs. It is not a blind reading and it is not evidence about human learners.
