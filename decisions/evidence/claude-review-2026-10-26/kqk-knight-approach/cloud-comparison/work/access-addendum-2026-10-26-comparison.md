# Access addendum — code-aware comparison (2026-10-26)

This supplements `access.md`, `access-addendum-2026-10-26.md` and
`access-addendum-2026-10-26-measurement.md`. All earlier records are unchanged.

## Model and run

- **Configured model:** `claude-opus-5-5` (Claude Opus 5.5), effort requested
  "high", Claude Code on the web (remote Linux sandbox, Anthropic). I cannot
  independently verify the serving model.
- **Usage:** no usage limit, rejection, model switch or billing change.
- **Timeline (UTC):**
  - 12:16, inputs received;
  - 12:19, author build;
  - 12:19:56–12:19:58, author CLI runs;
  - 12:21–12:39, comparator runs;
  - 12:40–12:45, adapter validation and reconciliation.

## New inputs (all authorised by the coordinator for this stage)

- `03-author-source.zip`: SHA-256 `5a1b4a2a75ebc464f36c1ec9f5f8e87320e6f33c22f6c5434cb975c11b5f3dd8`.
- `03-compare.md`: `1f125da529edbc56dd9919a06f93b8faf439c0bb9a4f36739b8fb0fd9a51a629`.
- `manifest.json`: `99b53d5ee7b3020fc216ca90081cc9e2641037169d2e806105616d4560d8043b`.
- Both input hashes matched the manifest.
- **Source identity:** commit `8778492432ca0435911caef249572f2a01650d99`,
  runtime identity `e4e7d81c5b593e36`. The built binary reports the same
  `build-id`.
- **The coordinator's message:** it says the measurement is frozen in
  coordinator commit `01393e1c970d7d43a8ebea9bb9a8574b67c119e4` and authorises
  this stage. It states no author method information beyond the attachments.
- **No other input.** No author explanation, test result or expected total was
  supplied. The author code's own doc comments and its `audit` output were seen
  as part of the source and the CLI run.

## Files read

- **Inputs:** the three attachments.
- **Author source:** all 21 extracted files were hashed. I read these:
  - `Cargo.toml`, `Cargo.lock`;
  - `src/lib.rs`, `src/kqk.rs`;
  - `src/kqk/knight_approach.rs`, `src/kqk/position.rs`, `src/kqk/geometry.rs`;
  - `src/board.rs`;
  - `src/bin/kqk_daniel.rs`, `src/bin/support/cli.rs`,
    `src/bin/support/measurement.rs`.
- **Not opened:** the KRK modules, `src/kqk/half.rs`, `src/kqk/quarter.rs`,
  `src/core.rs` and the other binaries were compiled but not read.
- **My files:** frozen stage-two results and harness. No frozen file was
  changed: the 143 preparation hashes were re-verified.
- **Environment:** the session transcript, for the continuation export (see
  below).

## Tools

- **Rust:** rustc 1.97.0 (2d8144b78 2026-07-07), cargo 1.97.0 (c980f4866
  2026-06-30).
  - Author build: `--release --bins --locked --offline` with
    `CARGO_TARGET_DIR=/home/user/author-build`.
  - Adapter build: `CARGO_TARGET_DIR=/home/user/adapter-build`.
  - No network was needed (no dependencies).
- **Python:** 3.13.17 standard library.
- **Other:** git; the Bash, Read, Write and SendUserFile tools.
- **Not used:** chess libraries, engines, tablebases and web access.

## Automatically loaded context

- System reminders: task-tool nudges, file-change notices, working-directory
  changes, tool-availability changes.
- No skill, CLAUDE.md or memory file was used.

## Transcript

- A redacted continuation of the session transcript is supplied separately,
  using the same redaction script and rules as before.
- The private original remains unmodified on the session platform.
- The archive records the snapshot time and the hashes of the private
  snapshot.
