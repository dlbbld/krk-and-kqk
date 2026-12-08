# Whole-method verification, 2026-12-06

Measured commit: **`0bc5bba0e9a0d7c808f8631dc005ffd05d7ae371`** on
`codex/post-0.8.0`. Runtime source identity: **`443117dacc17f82e`**.
Cargo package version at that commit: 1.0.0.
Git commits, runtime digests and raw file hashes are distinct identities.

Daniel asked on 2026-12-06 for the final verification run of the 1.0.0
candidate, after the pre-release review of the paper and its corrections.
This record holds its results. It is technical verification for the
[publication gate](../publication-readiness.md), not a readiness decision,
and the gate's status is unchanged.

One check, the method surface check, failed on the measured commit because
it still expected an older wording of the header comment in the paper's
generated appendices. Commit `c637bd1460176fcf9d1d64f94ea19571bf842bea`
corrected that one line of the check; it changes no other file. The check
then passed on the same clean checkout at that commit. Every other result
below is from the measured commit and applies unchanged to `c637bd14`.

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

These are the figures of the result table in the [paper](../paper/paper.tex):
37, 36 and 31 White moves, means of 18.14, 24.91 and 14.38, and the same
counts of starts and graph nodes.

The KRK half-board optional optimization, which is not part of the
instructions, also mates from all 175,168 starts: 241,040 states, longest
line 31, mean 16.771076909.

## What ran

Every command ran on a clean detached worktree of the measured commit,
apart from the working checkout. `git status` was empty after the runs.

- **Program tests.** All 75 Rust tests and all 196 Python tests (with 301
  subtests) pass. Formatting and Clippy with warnings denied pass.
- **Evidence harness.** It replays every complete graph with python-chess:
  legal White moves, complete Black reply sets, successor boards, terminal
  mates and longest-line values. The 400 longest-line sample games of each
  method replay legally to mate.
- **Audits.** The four audit commands report the figures above, and the
  build-id command prints `443117dacc17f82e`.
- **Live checks.** All 27 pass: the instruction-model pairings of KRK
  half-board and KRK quarter-board and the Knight Follow document model,
  continuations, rule forms, unused definitions, move-choice markers,
  finishing tables, queen terminal choices, the half-board optional
  optimization, example games, and for each method exit states, rule
  priority, mating rules and the claims in the Notes, and board history on
  both turns. The example games check replays 111 games: the 108 example
  files and the three complete games of the paper's Appendix D, with the
  side line of D.1 and the rule labels of the three move tables.
- **Documents.** The documentation gate, the glossary gate and the method
  surface check (after the correction above) pass.

These are code-aware checks, not independent AI reviews.

## Lean proofs

The same checkout built the [Lean proofs](../proof/README.md) with Lean
4.36.0: all 86 jobs passed. For the three methods they state mate within 37,
36 and 31 White moves from every legal start and exclude threefold
repetition. The kernel replays a longest game of each method, 37, 36 and 31
White moves, without a native computation axiom. The theorems over all
starts depend on one `native_decide` axiom each and so trust Lean's
compiler.

The Lean rules were then compared with the graphs exported by the programs
of the measured commit, by play from every start and without state labels.

| Method | Graph nodes | Graph edges | Pairs compared | Differences |
| --- | ---: | ---: | ---: | ---: |
| KRK half-board | 242,840 | 1,100,320 | 313,984 | 0 |
| KRK quarter-board | 176,672 | 2,611,664 | 289,888 | 0 |
| KQK Knight Follow | 195,148 | 1,774,864 | 288,336 | 0 |

Each comparison ended with its four negative controls reported. The
label-based half-board script gives the same 313,984 states with 1,405,240
edges and no difference.

## Agreement with the printed instructions and the reviews

The instruction excerpts of the three method documents have these SHA-256
digests, the ones recorded in the paper's three generated appendices.
Regenerating the appendices from the method documents changed no byte.

| Method | Excerpt SHA-256 |
| --- | --- |
| KRK half-board | `faa5a4dbcffbc6c11c1e66d1d3b4a99a0a559da42f052f1986d416131c0aa46b` |
| KRK quarter-board | `c16562f50f61695f334b2485b70c1b19ebe65cd4ac9c7335706edb38f8193efd` |
| KQK Knight Follow | `8759a97d727cdb644a9d93b1ce11310393b0370cdc216a91cae72a135b809a12` |

They differ from the digests the independent AI reviewers received only in
the sentence that names the starting phase; the
[candidate record](readiness-1.0.0-2026-12-06.md#reviewed-playing-instructions)
shows this and why the reviews still apply.

The exported graphs have these raw SHA-256 digests, with LF line endings:

| Method | Graph SHA-256 |
| --- | --- |
| KRK half-board | `d1360df93efb45070bf6165fac7969617e90042449f3f6f16f8af69697ae8ed2` |
| KRK quarter-board | `822dac9f753971651078f91aac29661d06830546fd42dd225bd7db3688f51912` |
| KQK Knight Follow | `b3e333c2d21738c2bf6622cbd18b204c6f88bfb272dac601f6485e71990c0ca4` |

They are byte for byte the graphs of the
[run of 5 December](whole-method-verification-2026-12-05.md) and of the
paired comparisons in the December reviews:
[Gemini half-board](gemini-krk-half-shared-2026-12-06.md),
[Grok half-board](grok-krk-half-shared-2026-12-02.md),
[Gemini quarter-board](gemini-krk-quarter-shared-2026-12-02.md),
[Grok quarter-board](grok-krk-quarter-shared-2026-12-02.md),
[Gemini Knight Follow](gemini-knight-follow-shared-2026-12-02.md) and
[Grok Knight Follow](grok-knight-follow-shared-2026-12-02.md). The six
comparisons therefore apply to the measured program unchanged.

## Method books and examples

The quotations in the half-board, quarter-board and Knight Follow books
match the method documents. The three book checkers compare the HTML books
with the program graphs and report no difference. The 34 half-board
examples and the three complete games in the half-board explanations
verify.

## Reproducibility

The [summary](evidence/whole-method-verification-2026-12-06/summary.txt)
lists every command with its exit code and duration. The
[log archive](evidence/whole-method-verification-2026-12-06/verification-logs.zip)
holds the complete output of each command, including the rerun of the
method surface check. Its raw SHA-256 is
`37f65ca75cde64ccfa753fb85158c1fb3a256f7e3a0aece3d87b442b55066116`.

Environment: rustc 1.97.1 (8bab26f4f 2026-07-14); cargo 1.97.1;
Python 3.12.8; python-chess 1.11.1; pytest 9.2.0; Lean 4.36.0;
macOS 26.6.2 on arm64. This is macOS validation, not Linux or native
Windows validation. The Rust and Lean runs shared the machine, so the
durations are not benchmarks.

## Instruction-model pair counts, 7 December

The live checks above report their pairings only as passed. To record the
counts that Section 6 of the paper cites, the three pairing checks were run
again on 7 December on a clean checkout of
`d0f9bcd61d034c03f0abc38dd3b4231ade08ddb0`, runtime source identity
`443117dacc17f82e`, with `python3 tools/live_checks.py --only
krk-half-pairing krk-quarter-pairing knight-document-model`. All three pass:

| Method | Paired states | Differences |
| --- | ---: | ---: |
| KRK half-board | 313,984 | 0 |
| KRK quarter-board | 289,888 | 0 |
| KQK Knight Follow | 288,336 | 0 |

The [receipts](evidence/instruction-model-pairings-2026-12-07/) are kept
apart from this run's hashed log archive. No checker or runtime source
changed between `c637bd14` and that commit.

## What this run does not cover

- The print editions of the method books are PDFs built from the HTML on
  Windows. The checks above read the HTML. The quarter-board HTML gained a
  tip in `bb00c549`, after its print edition was built. Codex rebuilt that
  PDF in `c5601fd6`; all three are rebuilt again with the release date
  before tagging.
- Later commits that change only documents, the paper or records leave
  the program, graph and Lean results in force. The example games check
  and the document gates read the paper and documents; the release-branch
  verification (RELEASING.md step 5) repeats them. Before tagging, confirm with
  `git diff --stat c637bd14 <release commit>` that no runtime source, method
  document, checker or package configuration changed.
