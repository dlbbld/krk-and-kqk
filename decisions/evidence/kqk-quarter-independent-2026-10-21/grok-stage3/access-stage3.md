# Stage-three access addendum

Date: 2026-10-21. `access.md` and `access-stage2.md` are unchanged.

This stage compares controllers. It is not a new blind reading, and it is not evidence about human learners.

## Model

Grok 4.7, provider xAI. The session did not expose a finer build identifier.

## Tools and libraries

- Workspace file tools and a PowerShell 7 shell.
- Python 3.12 via `py -3`. The harness imports the frozen `kqk.py` and uses the standard library (`json`, `collections`, `time`).
- Rust cargo 1.96.1 (356927216 2026-06-26) and rustc 1.96.1 (31fca3adb 2026-06-26), native Windows. WSL was not used. Smart App Control did not block the release binary.
- No python-chess. No chess engine. No tablebase. No web search. The connected MCP server named `tasks` was not called.

## Files read

Assignment and frozen independent artifacts:

- `C:\temp\kqk-quarter-review-2026-10-21\03-compare.md`
- `C:\temp\grok-kqk-quarter\kqk.py` (imported, not edited)
- `C:\temp\grok-kqk-quarter\reading.md` (the three wording points)
- `C:\temp\grok-kqk-quarter\measurement.md` (rule tallies and the retained longest line)
- `C:\temp\grok-kqk-quarter\measure-summary.json`
- `C:\temp\grok-kqk-quarter\measure_harness.py` (how mate edges and rule tallies were counted)
- `C:\temp\grok-kqk-quarter\access.md` and `access-stage2.md` (format only)
- `C:\Users\danie\.grok\bundled\skills\long-running-background-tasks\SKILL.md`

Author source, after the snapshot below was hashed. Controller under comparison: `src/kqk/quarter.rs`. Also read: `src/kqk/geometry.rs`, `src/kqk/position.rs`, `src/board.rs` (opening), `src/lib.rs`, `src/bin/kqk_daniel.rs`, `src/bin/support/cli.rs`, `src/bin/support/measurement.rs`, `Cargo.toml`. The release graph `author-graph.tsv` was streamed by the harness. Its header was inspected directly.

No other reviewer's results were opened. The stage-1 instruction files were not given a new reading. Their bytes remain the stage-1 hashes.

## Snapshot taken before the author archive was opened

Directory: `C:\temp\grok-kqk-quarter-snapshot-2026-10-21`.

Checked again this stage: the snapshot copies of `kqk.py` and `measurement.md` still match the live frozen hashes below.

## Inputs and identities

| File | SHA-256 |
| --- | --- |
| `03-compare.md` | `DFA221836214E19A04B60A092521B8880234443D6592B1DB717167141DDEE1C0` |
| `03-author-source.zip` | `D4C39A10B35A304C319578B2BE680007A0A5C4B6DB91D0938823F0A25341D1E4` |
| `kqk.py` | `CE97AD5B379CF8304B9D819F7480D4A0FCAE35BE77F9CE3D0EF244B3C632CA50` |
| `reading.md` | `26EB4F725F5BFA7926D35A01D90A60FFB9212EAF8C18608E323C1B2499BF41DE` |
| `measurement.md` | `29C1E7DE27412612AC438200DA54921C0AA310035B2047A97AC927F426AF2260` |
| `access.md` | `BD976F00638D367F4133E3C567F9710FEB0DF8472727B58C124D1DCE5F56C72A` |
| `access-stage2.md` | `FA0D04C3222094C78A4260A2A2C410CF096E6C1EF5B3504F7A0D4ACD09783C0E` |

Author archive extracted to `C:\temp\kqk-quarter-author-2026-10-21`. Crate `krk-and-kqk` 0.3.0. Build id `cb118d80c3a47924`.

Build: `cargo build --release --bins` with `CARGO_TARGET_DIR=C:\temp\kqk-quarter-author-target` and the extracted manifest. Exit 0. Binary: `C:\temp\kqk-quarter-author-target\release\kqk_daniel.exe`.

Commands run on that binary:

- `kqk_daniel --quarter build-id`
- `kqk_daniel --quarter moves` on `1Q5K/8/8/2k5/8/8/8/8 w - - 0 1`
- `kqk_daniel --quarter labels`
- `kqk_daniel --quarter audit`
- `kqk_daniel --quarter graph`, redirected to `C:\temp\kqk-quarter-author-2026-10-21\author-graph.tsv` (144,511,733 bytes)

The author audit text is copied in `comparison.md`. It was not substituted for the independent measurement.

Stage 2 did not save a separate dump of every game. The retained game is the longest line in `measurement.md` and `measure-summary.json`. This stage did not recreate one.

## Comparison artifacts

| File | SHA-256 |
| --- | --- |
| `compare_harness.py` | `9EE5AC1A0D803D27772AED6A20F943D2CA114DF4F4D7557B22D8FCDD27A6A243` |
| `compare-report.json` | `F3DD7BAE9D31F0D415E74FC5622E963C985E5B77365395F03C50604EAEAEBC3B` |
| `comparison.md` | `470DDE10598398B939F9D4DA0A2E98BB5C6C75061B5126837D06A8CA11264BE9` |

Harness command: `py -3 C:\temp\grok-kqk-quarter\compare_harness.py`. Exit 0. Elapsed 280.86 seconds. It calls the frozen `select` and does not write the selector, the reading, or the stage-2 measurement.

A further Python scan, run once and not kept as a second harness, compared `rule_R3` with the author's minimum-over-targets filter on every legal position that has two shrink targets. All 61,824 move sets matched. That count is recorded in `comparison.md`.

## Automatically loaded environment

- Global and workspace memory indexes, both empty. No topic file was opened.
- The prompt's skill-name list. Only the long-running-background-tasks skill body was opened.
- The user rules on direct wording and on verifying web-application changes. This stage did not change a web application.

## Result

The comparison is in `comparison.md`. The independent numbers remain 144,508 starts, maximum 37, sum 2,244,404, mean 561101/36127.
