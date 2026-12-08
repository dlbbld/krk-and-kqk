# Access addendum, stage three

Dated 2026-12-02. `access.md` and `access-stage2.md` are unchanged. `selector.py`, `reading.md`, and `measurement.md` are unchanged.

- Model: Grok 4.7, released by xAI, as named in the session instructions.
- Provider and version: xAI, Grok 4.7. No finer build id was given.
- New input: `03-compare.md`, `comparison/paired.json`, `comparison/by-board.json`, `comparison/differences.jsonl`, and `03-author-source.zip`. No further clarification.

## Source identity

- Archive: `03-author-source.zip`.
- Controller read: `src/krk/half.rs`.
- Command named by the stage instructions: `krk_daniel --half`.
- Graph source in `paired.json`: `443117dacc17f82e`.
- The same 16 hex digits are the FNV-1a `build_id` in `src/lib.rs`, recomputed over the zip's listed runtime files with carriage returns before newlines skipped. The Rust project was not built.

`Play::new` and `Play::moves` are the path `Method::Half` uses in `src/bin/support/measurement.rs`. `SwitchPolicy::Never` is the production policy. `--half-optimized` and the one-strip experiment were not the compared method.

## Tools and files

- Read the stage instruction, the three comparison files, and the controller.
- Also read, to identify the production path and the cage primitive the controller calls: `src/lib.rs`, `src/board.rs` (`half_board_cage`, `north_frame`), `src/core.rs` (`legal_wtm`, `rook_safe`, `corner_frame`), `src/bin/support/measurement.rs`, `src/bin/support/cli.rs`, and `src/bin/krk_daniel.rs`.
- Unzip and a short Python hash. No browser, no web search, no network fetch, no engine, and no comparing program written or saved.
- The selector was not run. `differences.jsonl` has no record to reproduce.

## Environment loaded automatically

The session already held the first-stage and measurement-stage conversation. The system reminder listed skill documents. Their files were not opened and they were not used.
