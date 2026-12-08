# Whole-method verification, 2026-12-05

Measured commit: **`d1ed7c9a94c81bd5d96089c2b293d1b968209a8f`** on
`codex/post-0.8.0`. Runtime source identity: **`443117dacc17f82e`**.
Cargo package version at that commit: 0.8.0.
Git commits, runtime digests and raw file hashes are distinct identities.

Daniel asked on 2026-12-05 for the tests that do not depend on the running
paper review. This record holds their results. It is technical verification
for the [publication gate](../publication-readiness.md), not a readiness
decision, and the gate's status is unchanged.

## Results

All three article methods mate from every legal White-to-move starting
position, under every permitted White choice and every legal Black reply.
The starting halfmove clock is zero, and both KRK methods assume no castling
rights. Lengths are in White moves. The mean averages each starting
position's longest permitted line.

| Method | Mating / legal starts | Reached states | Longest | Mean per-start longest line | Sum of longest lines |
| --- | ---: | ---: | ---: | ---: | ---: |
| KRK half-board | 175,168 / 175,168 | 242,840 | 37 | 18.143610705 | 3,178,180 |
| KRK quarter-board | 175,168 / 175,168 | 176,672 | 36 | 24.908864633 | 4,363,236 |
| KQK Knight Follow | 144,508 / 144,508 | 195,148 | 31 | 14.381792012 | 2,078,284 |

These are the figures of the result table in the [paper](../paper/paper.tex)
at the measured commit: 37, 36 and 31 White moves, means of 18.14, 24.91 and
14.38, and the same counts of starts and graph nodes. The paper names the
earlier measurement commits `9bce7c72`, `b18c781` and `2db6041f` for its
three rows. This run repeats each row on the later source.

The KRK half-board optional optimization, which is not part of the
instructions, also mates from all 175,168 starts: 241,040 states, longest
line 31, mean 16.771076909.

## What ran

Every command ran on a clean detached checkout of the measured commit, apart
from the working checkout. `git status` was empty after the runs.

- **Program tests.** All 75 Rust tests and all 165 Python tests (with 301
  subtests) pass. Formatting and Clippy with warnings denied pass.
- **Evidence harness.** It replays every complete graph with python-chess:
  legal White moves, complete Black reply sets, successor boards, terminal
  mates and longest-line values. The 400 longest-line sample games of each
  method replay legally to mate.
- **Audits.** The four audit commands report the figures above.
- **Live checks.** All 20 pass: the Knight Follow document model, the
  quarter-board pairing, continuations, rule forms, unused definitions,
  move-choice markers, finishing tables, queen terminal choices, the
  half-board optional optimization, example games, exit states and skipped
  conditions for each method, and board history on both turns for each
  method.
- **Documents.** The documentation gate, the glossary gate and the method
  surface check pass.

These are code-aware checks, not independent instruction-first reviews.

## Lean proofs

The same checkout built the [Lean proofs](../proof/README.md) with Lean
4.36.0: all 83 jobs passed. For the three methods they state mate within 37,
36 and 31 White moves from every legal start and exclude threefold
repetition. The half-board and Knight Follow witnesses attain 37 and 31
without a native computation axiom. The theorems over all starts depend on
one `native_decide` axiom each and so trust Lean's compiler.

The Lean rules were then compared with the graphs exported by the programs
of the measured commit, by play from every start and without state labels.

| Method | Graph nodes | Graph edges | Pairs compared | Differences |
| --- | ---: | ---: | ---: | ---: |
| KRK half-board | 242,840 | 1,100,320 | 313,984 | 0 |
| KRK quarter-board | 176,672 | 2,611,664 | 289,888 | 0 |
| KQK Knight Follow | 195,148 | 1,774,864 | 288,336 | 0 |

Each comparison ended with its four negative controls reported. The
label-based half-board script gives the same 313,984 states with 1,405,240
edges and no difference. The proof notes still say in their Knight Follow
section that the play-based script compares 313,336 pairs on the half-board
files. That figure is from an earlier method version and is an open task.

## Agreement with the reviewed instructions and reviews

The instruction excerpts of the three method documents have the SHA-256
digests of both independent AI reviews:

| Method | Excerpt SHA-256 |
| --- | --- |
| KRK half-board | `2be3ea6db90f9e6a342ea10007eccb246f9ee9f3f362136bdb9950e810dc2e8c` |
| KRK quarter-board | `55b00c597dcf2bd807a68f2779e827535ce62a57a45ea95de8cd220f55789c9d` |
| KQK Knight Follow | `3ae6200cd84cb068bdbd4c0638775f43c6193909f6ec18f28a0b2ee4129f12e0` |

Regenerating the paper's three instruction appendices from the method
documents changed no byte.

The exported graphs have these raw SHA-256 digests, with LF line endings:

| Method | Graph SHA-256 |
| --- | --- |
| KRK half-board | `d1360df93efb45070bf6165fac7969617e90042449f3f6f16f8af69697ae8ed2` |
| KRK quarter-board | `822dac9f753971651078f91aac29661d06830546fd42dd225bd7db3688f51912` |
| KQK Knight Follow | `b3e333c2d21738c2bf6622cbd18b204c6f88bfb272dac601f6485e71990c0ca4` |

They are the graphs of the paired comparisons in the December reviews:
[Grok half-board](grok-krk-half-shared-2026-12-02.md),
[Gemini quarter-board](gemini-krk-quarter-shared-2026-12-02.md),
[Grok quarter-board](grok-krk-quarter-shared-2026-12-02.md),
[Gemini Knight Follow](gemini-knight-follow-shared-2026-12-02.md) and
[Grok Knight Follow](grok-knight-follow-shared-2026-12-02.md).
[Gemini's half-board review](gemini-krk-half-instruction-first-2026-12-01.md)
ran before the comment correction of 2026-12-01, at runtime identity
`d3244f69d707d36c`. Its graph has the digest
`a34dcc8c84ff5c33989a0ec2fa839196ea64a7eb04ae15ec4f8480d519b023a5`. The
half-board graph of this run gives the same digest once the identity in its
first line is replaced by that earlier one. The six comparisons therefore
apply to the measured program unchanged.

## Method books and examples

The quotations in the half-board, quarter-board and Knight Follow books
match the method documents. The three book checkers compare the books with
the program graphs and report no difference. The 34 half-board examples and
the three complete games in the half-board explanations verify.

## Reproducibility

The [summary](evidence/whole-method-verification-2026-12-05/summary.txt)
lists every command with its exit code and duration. The
[log archive](evidence/whole-method-verification-2026-12-05/verification-logs.zip)
holds the complete output of each command. Its raw SHA-256 is
`4b41b05d3f6764f7a4eb13df03814336b1b7df8a133a0bde359ba2fd06160f50`.

Environment: rustc 1.97.1 (8bab26f4f 2026-07-14); cargo 1.97.1;
Python 3.12.8; python-chess 1.11.1; Lean 4.36.0; macOS 26.6.2 on arm64.
This is macOS validation, not Linux or native Windows validation. The Rust
and Lean runs shared the machine, so the durations are not benchmarks.

## What this run does not cover

- The package version was 0.8.0. The release changes it to 1.0.0.
  `Cargo.toml` is not among the 17 files of the runtime source identity.
- The paper was under review during the run and may change afterwards.
- Before the release, either repeat this run on the final commit or show
  that the diff from the measured commit contains no runtime source and no
  method document, and that the instruction excerpts keep their digests.
