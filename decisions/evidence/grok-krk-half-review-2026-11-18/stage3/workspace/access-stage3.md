# Access addendum, stage three

Date: 2026-11-18. This file is the stage-three access record. `access.md` is the frozen first-stage record and was not edited. `access-stage2.md` was not edited.

## Model

The session text identifies the model as Grok 4.7, released by xAI. No separate build hash or snapshot id was available.

This stage resumed after an earlier portion ran out of context. An automatic compaction summary was part of the message that resumed the work. That summary is a record of this task. It was used to resume. It is not an author explanation of the method. The summary named session segment files under `/Users/reviewer/.grok/sessions/%2FUsers%2Freviewer%2Fgate-2026-11-18%2Fgrok%2Fkrk-half/f063155d-a1cf-401b-85f7-c175d747bcd1/compaction/`. Those files were not read.

## Source identity

Author archive `03-author-source.zip`, SHA-256 `1721bb31a5d4194dffafd37888c960cce8ef6740d0e1b99cd17e8b3d38b16ca8`.

Extracted to `author-workspace/` before this continuation's comparison run. Package `krk-and-kqk` version 0.7.0, edition 2024, no dependencies. Controller compared: `src/krk/half.rs` through `Play::new`, `Play::moves`, and `Play::advance`. CLI compared: `krk_daniel --half`. `--half-optimized` was not compared.

`krk_daniel --half build-id` printed `f22ca3c8c77ccf8d`. That value is the author's FNV-1a over the 22 sources listed in `src/lib.rs`. The release binary used for the CLI spot checks is `author-workspace/target/release/krk_daniel`, SHA-256 `dd692ac2c73a94f900683e3c946388ec6a8c2aa65e2ee5462ddee936ad2cd696`.

The independent snapshot `snapshot-independent/` was already on disk, taken before the zip was extracted. During this stage these live files were re-hashed and still match that snapshot: `krk_half.py` `72fd5b6adf9cb41338223d5da71b90c89b47d40d3bcaad80e281684d15c450d4`, `access.md` `7c1b9979064281841df69a5070d24a8c450740f84b92db5fc05a372a512bead3`, `reading.md` `8a0acbe29446d5f2205d3b7afd44c3715d3d56087fe9f83ee6dad87e0da714eb`, `measurement.md` `0a5270bd6780ab78ff510dd662b3e76d6d4ccbe562c816669f91c3dc879afdf0`. `krk_half.py` was not modified.

## Tools and environment

- Session tools: file read, search, directory listing, file edit, file create, and the shell.
- macOS, zsh. This is not Windows. Smart App Control and WSL were not used. No separate `CARGO_TARGET_DIR` was required. The author binary was built in `author-workspace/target`. The comparison query crate was built in `compare-harness/target`.
- `rustc 1.97.1 (8bab26f4f 2026-07-14)`, `cargo 1.97.1 (c980f4866 2026-06-30)`.
- Python 3.12.8.
- python-chess 1.11.1, already used by the frozen selector and the stage-two harness for legality. It did not choose method moves. No chess engine and no tablebase was called.
- No browser and no web search.

Commands:

- `cargo build --release --bins` in `author-workspace`. Exit 0. Two earlier invocations that omitted the directory change failed immediately with "could not find Cargo.toml" and were not used.
- `cargo build --release` in `compare-harness`, producing `krk-half-compare`.
- `krk_daniel --half build-id`.
- `krk_daniel --half moves` on `k7/1R6/K7/8/8/8/8/8 w - - 0 1` and `8/8/8/8/8/R7/2k5/K7 w - - 0 1`.
- A direct stdin probe of `krk-half-compare` on those same placements.
- `PYTHONPATH=/Users/reviewer/gate-2026-11-18/grok/krk-half python3 -u compare_krk.py sample 8`, writing only under `/tmp/krk-compare-sample/`. That sample is not the verdict.
- The domain command recorded in `comparison.md` and `comparison-summary.json`.
- A post-run scan of `comparison-states.jsonl` for mismatch records, rule ids, and memory-layout pairs.

## Files read

- `03-compare.md` (the stage instructions, in full).
- `compare_krk.py` and `compare-harness/src/main.rs` (the comparison harness, edited before the domain run and then hashed by that run).
- `author-workspace/src/krk/half.rs` (rule labels, `Play`, phase advance, phase zero, phase one, and the cage driver).
- `author-workspace/src/core.rs` (`black_moves` and `rook_safe`).
- `author-workspace/src/lib.rs` (`build_id` and the source list).
- `author-workspace/src/bin/support/cli.rs` and `measurement.rs` (how `--half moves` chooses `Play::new` and prints labels).
- `author-workspace/Cargo.toml` (package name, version, edition).
- `krk_half.py` (memory modes, `select`, phase zero, phase one, and the axis rules), not modified.
- `measure_krk.py` (start enumeration, packing, Black replies, and the stage-two length definition), not modified.
- `access-stage2.md` (format of the previous addendum).
- `snapshot-independent/SNAPSHOT.txt`.
- `comparison-summary.json`, `comparison_run.log`, and records from `comparison-states.jsonl` after the run.
- The long-running-background-tasks skill, only for how to wait on the domain process.

## Files written this stage

- `compare-harness/Cargo.toml` and `compare-harness/src/main.rs` (query process; does not change the author method).
- `compare_krk.py` (comparison harness).
- `comparison_run.log`, `comparison-states.jsonl`, `comparison-summary.json` (domain command).
- `comparison.md`.
- `access-stage3.md`.

`access.md`, `reading.md`, `krk_half.py`, the stage-two measurement artifacts, and the author sources were not edited.

## Environment text that was loaded and not used as chess input

The session listed skill and workflow names and paths. Only `long-running-background-tasks/SKILL.md` was opened, and only for how to wait on the domain process. The other names were not opened.

User settings required direct wording and, for web applications, a browser check. This stage does not change a web application. Operating-system information said macOS and zsh. The agent instructions for software work were in force. None of that is a source for the chess rules.

No saved memory of this method was disclosed beyond the continuation summary described above. Identity of any human author is not inferred.
