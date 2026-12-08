# Access addendum, stage three

Date: 2026-12-02. `access.md` and `access-stage2.md` were not changed. `selector.py`, `reading.md` and `measurement.md` were not changed.

Model and provider, as stated in this session's system prompt: Grok 4.7, released by xAI. That identity is not certified from the prompt alone.

New inputs:

- `03-compare.md`
- `comparison/paired.json` (SHA-256 `a6a224a7f2de104f072772d899d3a9d7b8488c166a7596b9f0c9c524b9c91016`)
- `comparison/by-board.json` (SHA-256 `61b9cc575bba1f52476b0cf97fbde5491fbd906c63b2730b6771dbeb964be91d`)
- `comparison/differences.jsonl`, empty (SHA-256 `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855`)
- `03-author-source.zip` (SHA-256 `184b9bf84f6495747848a2059f5dabdcba467738574098b22e3025222ba5e27f`)

Source identity from those inputs: graph `"source": "443117dacc17f82e"`, method `"KQK knight follow method"`, comparer `tools/review_paired_compare.py` with SHA-256 `e922cffd327295e574f919f2e9aa721052d2ede8cc906f4851dba963fdc07ba7`. The controller read is `src/kqk/knight_follow.rs` (SHA-256 `6c6dbc4793b02cb0e4efa79b51340abac888a872386698d98dedf59451187ceb`). The command line in the zip, `src/bin/kqk_daniel.rs`, only starts the queen method. Helpers read because the controller calls them: `src/kqk/geometry.rs`, `src/kqk/position.rs`, `src/kqk.rs`, and the `adjacent`, `knight_distance`, `is_corner`, `file_of` and `rank_of` definitions in `src/board.rs`. The KRK sources and the measurement driver were not read. The Rust was not compiled.

Tools: the file reader, the shell, and `unzip` to extract those members. No engine, no tablebase, no comparing program, no network search.

Automatically loaded environment: the system prompt's list of bundled skill and workflow paths. Those files were not opened. No clarification and no other input.
