# Access addendum: stage three (comparison with the author's program)

Date: 2026-12-05, per the environment. The first-stage `access.md` and the
second-stage `access-stage2.md` are kept unchanged.

## Model and harness

- **Model:** Claude Opus 5.5, model ID `claude-opus-5-5`, provider Anthropic.
  This comes from the environment description, not self-verified.
- **Harness:** the same Claude Agent SDK session as stages one and two, on
  Windows (win32), in the same temporary workspace.

## Tools

- **Tools I used:** Glob (workspace listing), Read, Grep and Write.
  - I used no shell, no web access and no build.
  - I executed no Python or Rust.
  - I did not open `03-author-source.zip` directly. I read the coordinator's
    unpacked copy in `author-source/`.

## Source identities (as supplied)

| Item | Identity |
|---|---|
| Author commit | `d10c686dd9c6eecfe97698f1930fc01ef740e329` |
| Runtime source identity | `443117dacc17f82e`; it matches `graph.source` in `comparison/paired.json` |
| `03-author-source.zip` | SHA-256 `ce0da2c5324cf2a06042a152aa2d646ffcc27bc1a831f65d81d0f34f241aeca9` |
| Comparing program | `tools/review_paired_compare.py`, SHA-256 `e922cffd327295e574f919f2e9aa721052d2ede8cc906f4851dba963fdc07ba7`; not seen |
| My compared selector | `selector.py`, SHA-256 `dd422f22eaa4e5dc804814d876a71962cf480b7d473e30aa1978c0be8db6bf5a` |

I did not compute any hash myself. All come from `author-source-identity.txt`,
`paired.json` and `frozen-input-sha256.txt`.

## Files read this stage

**Coordinator inputs:**
- `03-compare.md`
- `comparison/paired.json`
- `comparison/by-board.json`
- `comparison/differences.jsonl` (empty)
- `author-source-identity.txt`

**Author source:**
- `author-source/src/krk/half.rs`, in full.
- By Grep with context, the helpers it calls:
  - `src/board.rs`: `adjacent`, `knight_distance`, `corner_opposition`,
    `north_frame`, `from_north_frame`, `half_board_cage`, `is_corner`,
    `empty_edge_line`, plus partial context lines;
  - `src/core.rs`: `legal_wtm`, `legal_btm`, `white_moves`, `rook_safe`,
    `corner_frame`, `from_corner_frame`.
- Grep matches in `src/kqk/position.rs` (`legal_wtm`, `legal_btm`,
  `white_moves`) and `src/bin/support/measurement.rs`. They were returned by
  the same search; they are not part of the KRK controller and I did not use
  them.
- `author-source/src/bin/krk_daniel.rs`, in full.
- Grep lines from `src/bin/support/cli.rs` and
  `src/bin/support/measurement.rs`, to confirm that `--half` uses
  `half::Play::new` (non-optimized).

**Listed by Glob but not read:** `Cargo.toml`, `Cargo.lock`, `lib.rs`,
`krk.rs`, `half_one_strip.rs`, the `quarter*.rs` and `kqk*.rs` modules, and
the other binaries.

**My own frozen artifacts** (`reading.md`, `selector.py`, `measurement.md`):
I did not re-read them this stage. I relied on their contents as written
earlier in this session, and none was modified.

## Author explanations encountered

- The doc comments and inline comments in `half.rs` and the helpers. For
  example: "Phase zero comes first, whether or not a half cage exists", "The
  written KRK half-board depth includes the rook line and is this value + 1",
  "FR0/FF0 are the experimental rank/file switch, not part of the written
  instructions", and "No fallback outside the prescribed refusal geometry".
- The `half.rs` header refers to
  `docs/methods/krk-half-board-method.md#playing-instructions`. That document
  was not supplied and I did not read it.
- No other author explanation, measurement or review was received.

## Additional inputs this stage

1. A coordinator message to follow `03-compare.md`; save the verdict and
   differences in `comparison.md` first, then complete the controller audit
   and save this addendum; keep earlier artifacts frozen; close with any
   proposed changes to the playing instructions, kept separate from the
   checked method; make no change to either method or selector.
2. The files listed above.

## Files written this stage

| File | Content |
|---|---|
| `comparison.md` | The verdict, differences, controller audit and proposals |
| `access-stage3.md` | This addendum |

No first- or second-stage artifact was modified. That includes both
selectors, `reading.md`, `measurement.md` and both access records.

## Context loaded automatically

- The same system prompt as before.
- The automatically attached account-context block with the user's email
  address. It was not used and is not reproduced.
- No memories or skills.

## Limits

- I cannot verify the comparing program, or that the unpacked
  `author-source/` matches the zip byte for byte. I rely on the coordinator's
  identities.
- Stage three is code-aware. Its findings are not a blind reading and are not
  evidence about human learners.
