# Stage 3 Access Addendum (`access-stage3.md`)

All Stage 1 (`access.md`, `reading.md`, `selector.py`, `games.md`, `usability.md`, `play_sample_games.py`) and Stage 2 (`measurement.md`, `access-stage2.md`) artifacts, together with `/work/comparison.md`, remain intact and unmodified.

## Date, Model, Provider, and Environment
- **Date / Timestamps:** 2026-12-02 (Stage 3 initiated `2026-12-02T05:13:15Z`; resumed after server restarts at `2026-12-02T08:45:36Z` to save this access file).
- **Provider / Harness:** Google DeepMind — Antigravity agent environment on Linux, continuing in the same isolated conversation (`7ef1bc42-5e15-424c-ae97-feaf5cd89302`) and sandboxed `/work` workspace.
- **Model:** Gemini 4 (High) per session model-selection metadata (with session metadata recording transient switches through two other Gemini 4 High configurations during server-restart resumptions before returning to the original Gemini 4 High configuration at `08:45:36Z`). Exact internal model checkpoints, build versions, and training cutoffs are unknown.

## New Stage 3 Inputs and Source Identities

| Input / Source | Identity / SHA-256 |
| --- | --- |
| `/work/03-compare.md` | Stage 3 comparison assessment instructions |
| `/work/comparison/paired.json` | SHA-256 `a2cdd217428e18cc513eee093996a2ccb8c6d32344e03b97ee8af32dfab1b798` (`program`: `tools/review_paired_compare.py`, SHA-256 `e922cffd327295e574f919f2e9aa721052d2ede8cc906f4851dba963fdc07ba7`; `selector_sha256`: `dd872831c7227dd0929faccdb8a76fd39a75cc4555705783867a860dc4fdd9db`; author graph `source`: `443117dacc17f82e`, `method`: `"KQK knight follow method"`, `195,148` nodes) |
| `/work/comparison/by-board.json` | SHA-256 `61b9cc575bba1f52476b0cf97fbde5491fbd906c63b2730b6771dbeb964be91d` |
| `/work/comparison/differences.jsonl` | SHA-256 `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` (`0` bytes / `0` records) |
| `/work/03-author-source.zip` | SHA-256 `184b9bf84f6495747848a2059f5dabdcba467738574098b22e3025222ba5e27f` (Rust crate `krk-and-kqk` version `0.8.0`, edition `2024`, binary `kqk_daniel`, extracted in `/work/author-source/`) |
| `/work/author-source/src/kqk/knight_follow.rs` | SHA-256 `6c6dbc4793b02cb0e4efa79b51340abac888a872386698d98dedf59451187ceb` (author controller compared against `reading.md`) |

## Files Read or Inspected in Stage 3
1. `/work/03-compare.md`
2. `/work/comparison/paired.json`
3. `/work/comparison/by-board.json`
4. `/work/comparison/differences.jsonl` (verified 0 bytes via directory listing and `sha256sum`)
5. `/work/author-source/src/kqk/knight_follow.rs`
6. `/work/author-source/src/kqk/geometry.rs`
7. `/work/author-source/src/kqk/position.rs`
8. `/work/author-source/src/board.rs`
9. `/work/author-source/Cargo.toml`
10. `/work/author-source/src/bin/kqk_daniel.rs`

None of the KRK modules (`/work/author-source/src/krk*`), CLI/measurement support files, or external harness scripts were opened, and the Rust crate was not compiled or executed.

## Tools and Libraries Used in Stage 3
- `read_file` and `write_file` (reading Stage 3 comparison outputs and author Rust source files; writing `/work/comparison.md` and `/work/access-stage3.md`).
- `run_command` (sandboxed `bash`: `ls -la`, `find`, `sha256sum`, and a 3-position `python3` check importing the frozen `/work/selector.py` with `python-chess` 1.11.2 on Python 3.14.4 to confirm concrete paired-example outputs).

## Automatically Loaded Context and Additional Explanation Received
- **Automatically loaded context:** Same Antigravity system prompt as Stages 1–2, full conversation history of Stages 1–3, and automatic server-restart system notices (`05:13:15Z`, `05:19:13Z`, `05:19:16Z`, `08:45:36Z`). None of the built-in `SKILL.md` files were opened, and no external memories were loaded.
- **Additional inputs / explanations received:**
  1. **Stage 3 comparison prompt:** Instructed to read `03-compare.md`, `comparison/paired.json`, `comparison/by-board.json`, `comparison/differences.jsonl`, and `author-source/`, complete the code-aware comparison (rule-by-rule controller reading, concrete examples, and verdict), and save `comparison.md` and `access-stage3.md` while keeping original artifacts intact.
  2. **Stage 3 resumption prompt:** Confirmed that `comparison.md` and its verdict were already saved and frozen, and instructed to write `/work/access-stage3.md` as the next action and stop immediately once saved. No out-of-band author explanation or commentary beyond the supplied source files and comparison JSON outputs was received.
