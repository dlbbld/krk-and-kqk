# Access addendum, stage three

The first-stage `access.md` and the stage-two `access-stage2.md` are unchanged.

- Model: Grok 4.7, as named in the session by xAI. No finer build id was available.
- Provider stack beyond that name: unknown.
- Date: 2026-12-02.

## Additional input

The user asked to read `03-compare.md` and follow it. New inputs were `comparison/paired.json`, `comparison/differences.jsonl`, `comparison/by-board.json`, and `03-author-source.zip`. No further explanation was given.

A continuation summary of the earlier stages was loaded automatically with this turn. The comparison was checked against the pairing files and the author source named below. This note does not certify isolation.

## Source identity

- Archive: `03-author-source.zip`.
- Package: `krk-and-kqk` 0.8.0, edition 2024, from `Cargo.toml`.
- Controller: `src/krk/quarter.rs`.
- Command named in `03-compare.md`: `krk_daniel --quarter`. `src/bin/krk_daniel.rs` passes a method into `cli::run`. `src/bin/support/cli.rs` maps `--quarter` to `Method::Quarter` and prints labels from `quarter::RULES`.
- Build id from `src/lib.rs`, recomputed over the zip's listed sources: `443117dacc17f82e`. That is the graph source in `comparison/paired.json`.
- Pairing program recorded there: `tools/review_paired_compare.py`, SHA-256 `e922cffd327295e574f919f2e9aa721052d2ede8cc906f4851dba963fdc07ba7`. That program was not in the folder and was not read.
- Frozen selector SHA-256: `9909c060fba0c04ff8d6a44703265b8a3e9c09821dbf90a1bd5e5292fd948433`.

## Files read

- `03-compare.md`
- `comparison/paired.json`
- `comparison/by-board.json`
- `comparison/differences.jsonl` (empty)
- From the zip: `Cargo.toml`, `src/lib.rs`, `src/krk.rs`, `src/bin/krk_daniel.rs`, `src/bin/support/cli.rs`, `src/krk/quarter.rs`, `src/core.rs`
- `instructions.md`, for the sentences quoted against the controller

`src/core.rs` was read because `quarter.rs` calls `legal_wtm`, `white_moves`, `corner_frame`, and `from_corner_frame`. The other `quarter_*.rs` modules in the zip were not read. `selector.py`, `reading.md`, `measurement.md`, and the earlier access files were not modified. The Rust program was not compiled.

## Tools

- File read and file write.
- The terminal: `unzip`, `grep`, and `python3`. Python recomputed the documented FNV-1a build id. It did not choose method moves and it did not compare graphs.

## Environment documents

The session listed skill names as available. Those skill files were not opened and were not applied.
