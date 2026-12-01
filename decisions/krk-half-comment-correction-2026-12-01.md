# KRK half-board: comment correction after Gemini's review, 1 December 2026

**Follow-up verification note.** It records a comment-only correction made
after [Gemini's instruction-first review of KRK half-board](gemini-krk-half-instruction-first-2026-12-01.md)
and shows that no program behaviour changed. Gemini's review stays pinned to
the version it examined. Verification by Claude Code.

| | Commit | Runtime source identity |
| --- | --- | --- |
| Version Gemini reviewed | `3323d740f0835c6ad8e8fd0fa4632f35b09937cf` | `d3244f69d707d36c` |
| Comment correction | `ed5d54f3ad7ddaee01e0b3cc56b780905743cc3e` | `aea0023ce999e372` |

## The correction

Finding H1 of the review: two comments beside `trap_moves` in
`src/krk/half.rs` named the phase-zero rules the wrong way round. They now
read as the instructions and the executable labels do: rule 0.1 applies when
the kings share a file, rule 0.2 when they share a rank.

| Line | Before | After |
| --- | --- | --- |
| 234 | "that case is rule 0.1, kings sharing a file is 0.2" | "that case is rule 0.2, kings sharing a file is 0.1" |
| 253 | "it shares the corner's file (0.2) or rank (0.1)" | "it shares the corner's file (0.1) or rank (0.2)" |

Between the two commits these two comment lines are the only change to
`src/`, `Cargo.toml` and `Cargo.lock`. The runtime source identity is a hash
of the source text, comments included, so it changes with them.

## Exported graphs

The three graphs were exported from the binaries of each version with
`krk_daniel --half graph`, `krk_daniel --quarter graph` and
`kqk_daniel --knight-follow graph`, and compared with only the first line,
the source header, left out.

| Method | Lines | Bytes | Every byte after the source header |
| --- | ---: | ---: | --- |
| KRK half-board | 1,343,162 | 83,778,233 | matches |
| KRK quarter-board | 2,788,338 | 181,249,610 | matches |
| KQK Knight Follow | 1,970,014 | 122,740,096 | matches |

No difference was found in any method. The
[receipt](evidence/krk-half-comment-correction-2026-12-01/graph-comparison.json)
holds the SHA-256 sums of each file, with and without the header.

## What followed the new identity

The 50 illustrated games name the source they were checked against. They
were pinned to the corrected source in commit `ea9f24b4`: each now carries
identity `aea0023ce999e372` and source commit `ed5d54f3`. No move, comment or
diagram of a game changed. The quarter-board companion prints the source
line, which changed with it; the three companion PDFs keep their text.

Checked at `ea9f24b4`:

- the five illustrated-game checks, `longest_pgn_exports.py`,
  `method_surface_check.py` and `doc_gates.py` pass;
- the Python tests (97 passed) and `cargo test --release` pass;
- `tools/live_checks.py` passes 20 of 20 checks.

Before the re-pin, at `ed5d54f3`, the five illustrated-game checks failed
because the games still named the earlier identity. That is the expected
effect of a source change and not a finding about the program.

## Scope

Gemini's review, its frozen evidence and its comparison refer to
`3323d740` and `d3244f69d707d36c` and are not altered. This note makes no
claim that Gemini reviewed the later commit. It records that the later
program is the reviewed program with two corrected comments.
