# Stage-Three Code-Aware Comparison Access Log

> Supplements the frozen [access.md](file:///work/access.md), [access-implementation.md](file:///work/access-implementation.md), [access-measurement.md](file:///work/access-measurement.md), and [access-assessment.md](file:///work/access-assessment.md) without modifying any prior frozen file. This is the first author-source disclosure (code-aware comparison stage), NOT another blind reading.

## Observable Model, Environment, and Libraries

- **Date / Timestamp (UTC metadata):** `2026-11-18T13:47:55Z` onward (Stage-3 comparison preparation checkpoint)
- **Agent / Harness:** Antigravity CLI (Google DeepMind)
- **Observable Model / Effort:** Gemini 4 Argon (effort level: High), unchanged from Stages 1–2 (no model switching; exact internal checkpoint/build version unknown).
- **OS / Runtime:** Linux; `Python 3.14.4`; `python-chess 1.11.2`.
- **Tools Used in This Stage:** `read_file`, `write_file`, `edit_file`, `run_command` (sandboxed, no network access, no browsing, no delegation, no Rust rebuild, no independent exhaustive re-measurement, no full comparison run yet).

## Newly Disclosed Author Materials Read in This Stage

1. `/work/author-comparison/03-compare.md` (`sha256: bc34be4fac2086879e6fe2d9e8d35916e1da3ac3a1a1f432eb27b669dd44165e`)
2. `/work/author-comparison/build-identity.json` (`sha256: 0cf148d163d66b57c57697282ee84240938ebcdd0e68c94019e19daff758ec37`):
   - `candidate`: `c9922e39205d9abded8891f7731d46b849c5af11`
   - `runtime`: `f22ca3c8c77ccf8d`
   - `binary_sha256`: `8e31820aa0394a2aeb46c8970db3fae7ed2645a77f55f076862d218feda3b96c`
   - `graph_sha256`: `0f44f67857fd14955a424c9031a88582d46f6ea7f3d3680ea8693b675639d523`
   - `environment`: `Ubuntu WSL; author material outside reviewer mounts`
3. `/work/author-comparison/build.log` (`sha256: f40fcddf93feb200a31445e3e7718865137e5b66c99a29d80b9f6d81e153a8df`)
4. `/work/author-comparison/input-hashes.json`
5. `/work/author-comparison/source/src/krk/quarter.rs` (`sha256: ebf2b22b578e2f91ee722b7d05c0e2796098d1d55b857e4be4b95e57b3b9a16e`)
6. `/work/author-comparison/source/src/bin/support/measurement.rs` (`sha256: 963bdfecb0a03502cfa1b5cb043988ac3f380ca0d9c1e64a36ae79e07b7f4034`)
7. `/work/author-comparison/source/src/bin/krk_daniel.rs` (`sha256: e43a84cb56fae104634eea179f92aab22d2022699c017b393563d31b60ed213d`)
8. `/work/author-comparison/source/src/core.rs` (`sha256: d286161a3520aa28b2142eebb778891f19244cd8cf8e73de717b73246426d8c5`)
9. `/work/author-comparison/author-graph.tsv.gz` (`sha256: 9b664e96855ea5687a1ee09d33639a444b458fa6dc547d4eb7ffb2d12ce88bc4`) — header/first 40 lines inspected and uncompressed SHA-256 verified (`0f44f67857fd14955a424c9031a88582d46f6ea7f3d3680ea8693b675639d523`, exact match to `build-identity.json`).

No prior reviewer reports, external chats, or author explanations outside `/work/author-comparison/` were supplied or read.

## Files Created in This Stage

1. [comparison.py](file:///work/comparison.py) (`sha256: dd439e85cf3147664b445a312596286e5f5c8c7aeeffa89420ab8df1e6d90fac`) — Full paired state-graph comparator between frozen `krk_quarter_board.py` and `author-graph.tsv.gz`.
2. [test_comparison_controls.py](file:///work/test_comparison_controls.py) (`sha256: 7790c65f89b6f6600ea80dc1774000db3697da20167fffcfaa4b1e2c8c42a0a7`) — 10-control positive and negative suite invoking `comparison.run_comparison`.
3. [comparison-controls-output.log](file:///work/comparison-controls-output.log) — Verbatim stdout from `ulimit -v 6291456 && python3 /work/test_comparison_controls.py` (all 10 controls passed, exit status `0`).
4. [comparison-plan.md](file:///work/comparison-plan.md) — Provenance hashes, single full-run command, cross-representation semantic design, equivalence criteria, and control summary with explicit limitations.
5. [access-comparison.md](file:///work/access-comparison.md) — This Stage-3 access addendum.

## Frozen Artifact Integrity & Trace Availability

- Frozen selector [krk_quarter_board.py](file:///work/krk_quarter_board.py) (`sha256: 5d295d08b4e3a2120ea5b628781090ef58c31e0dddd8f8433b74f6131864626d`) and all Stage-1/Stage-2 artifacts remain completely unchanged.
- Verbatim passing control output is saved in `/work/comparison-controls-output.log`. The external Antigravity conversation transcript resides outside `/work` at `/home/reviewer/.gemini/antigravity-cli/brain/fb0e8e54-1a7a-4e6d-b7e4-0b81fc3e277c/.system_generated/logs/`.
