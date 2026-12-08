# Whole-method verification of the 1.0.0 candidate, 2026-12-08

Measured commit: **`2764c062f7ab8bc6e8b59edc7e83a2e84fbdc486`** on
`codex/post-0.8.0`. Runtime source identity: **`dfb8de021c2f3b69`**.
Cargo package version at that commit: 1.0.0.
Git commits, runtime digests and raw file hashes are distinct identities.

Daniel asked on 2026-12-08 for the full check of the exact release
candidate, after his visual check of the method books and the paper. This
record holds its results. It is technical verification for the
[publication gate](../publication-readiness.md), not a readiness decision,
and the gate's status is unchanged.

Every check passed. The [run of 6 December](whole-method-verification-2026-12-06.md)
measured the earlier build `443117dacc17f82e`. This run measures the build
that Table 3 of the paper cites.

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
and of the run of 6 December.

The KRK half-board optional optimization, which is not part of the
instructions, also mates from all 175,168 starts: 241,040 states, longest
line 31, mean 16.771076909.

## What ran

Every command ran on a clean detached worktree of the measured commit,
apart from the working checkout. `git status` was empty after each group of
runs.

- **Program tests.** All 73 Rust tests and all 200 Python tests (with 308
  subtests) pass. Formatting and Clippy with warnings denied pass.
- **Evidence harness.** It replays every complete graph with python-chess:
  legal White moves, complete Black reply sets, successor boards, terminal
  mates and longest-line values. The 400 longest-line sample games of each
  method replay legally to mate.
- **Audits.** The four audit commands report the figures above, and the
  build-id command prints `dfb8de021c2f3b69`.
- **Live checks.** All 27 pass: the instruction-model pairings of KRK
  half-board and KRK quarter-board and the Knight Follow document model,
  continuations, rule forms, unused definitions, move-choice markers,
  finishing tables, queen terminal choices, the half-board optional
  optimization, example games, and for each method exit states, skipped
  conditions, mating rules and the claims in the Notes, and board history
  on both turns. The example games check replays 111 games: the 108 example
  files and the three complete games of the paper's Appendix B. The shading
  marks of Appendix B agree with the graphs: 8 of 56 Black replies are
  marked.
- **Documents.** The documentation gate, the glossary gate and the method
  surface check pass.

These are code-aware checks, not independent AI reviews.

## Lean proofs

The same checkout built the [Lean proofs](../proof/README.md) with Lean
4.36.0: all 86 jobs passed. The Lean rules were then compared with the
graphs exported by the programs of the measured commit, by play from every
start and without state labels.

| Method | Graph nodes | Graph edges | Pairs compared | Differences |
| --- | ---: | ---: | ---: | ---: |
| KRK half-board | 242,840 | 1,100,320 | 313,984 | 0 |
| KRK quarter-board | 176,672 | 2,611,664 | 289,888 | 0 |
| KQK Knight Follow | 195,148 | 1,774,864 | 288,336 | 0 |

Each comparison ended with its four negative controls reported. The
label-based half-board script gives the same 313,984 states with 1,405,240
edges and no difference.

## The same graphs as on 6 December

The exported graphs have these raw SHA-256 digests, with LF line endings:

| Method | Graph SHA-256 |
| --- | --- |
| KRK half-board | `5b9cd238a85a0990991f8172d41c7f261ef38d41381bf86dc284af2941ae8b5e` |
| KRK quarter-board | `14aac70260e2f19a93371a804de4ad0743fc70bbf6e35c5d429fe16f2384b0ae` |
| KQK Knight Follow | `844d0bc7c6503517889d04f03d94001ef714d7b8e6f2c3049a0f0318a0b88de2` |

Each graph's first line names the runtime source identity. With that line
replaced by the identity of the earlier build, `443117dacc17f82e`, the three
files have exactly the digests recorded on 6 December (`d1360df9…`,
`822dac9f…` and `b3e333c2…`). The graphs of the two builds are therefore
byte for byte the same apart from the identity line. The six paired
comparisons of the independent AI reviews, which used those graphs, apply to
the measured program unchanged.

The instruction excerpts of the three method documents have the SHA-256
digests recorded on 6 December (`faa5a4db…`, `c16562f5…` and `8759a97d…`).
Regenerating the paper's three appendices from the method documents changed
no byte.

## Instruction-model pairings

The live checks of this run kept their receipts. The three pairings ran at
the measured commit and identity:

| Method | Paired states | Differences |
| --- | ---: | ---: |
| KRK half-board | 313,984 | 0 |
| KRK quarter-board | 289,888 | 0 |
| KQK Knight Follow | 288,336 | 0 |

The receipts are in the [evidence folder](evidence/whole-method-verification-2026-12-08/).

## Method books, examples and paper

- **Books against the method.** The quotations in the three books match
  the method documents. The three book checkers compare the HTML books with
  the program graphs and report no difference. That includes the
  half-board edge-case boards of phase zero, the full mating lines of the
  quarter-board mates and the Knight Follow longest defence, which equals
  the example in the explanations.
- **Examples.** The 34 half-board examples and the three complete games in
  the half-board explanations verify.
- **Print editions.** The three book PDFs are the Windows builds of this
  commit. They have 86, 72 and 53 pages and 129, 121 and 82 bookmarks. The
  bookmark check finds no malformed title. All 1,541 internal links resolve.
  All 11 complete PGNs of the HTML editions are whole in the PDF text. Each
  cover shows the edition line of 8 December 2026 and the copyright line.
- **Paper figures.** All 15 figure sources equal the output of the book
  renderers.
- **Paper builds.** A Tectonic build of the tracked sources has 33 pages and
  the same page text as the committed `paper/paper.pdf`. A ZIP of the 20
  arXiv inputs, extracted into an empty directory, builds with pdfLaTeX and
  BibTeX to 33 pages, with 24 bibliography entries, no undefined reference
  and no BibTeX warning. One line of the Ströhlein reference is underfull.

## Reproducibility

The [summary](evidence/whole-method-verification-2026-12-08/summary.txt)
lists every command with its exit code and duration. The
[log archive](evidence/whole-method-verification-2026-12-08/verification-logs.zip)
holds the complete output of each command. Its raw SHA-256 is
`a05a896baea2ea717c97b20da7ef188ac8bc25800cc8bdb471f5f40e8920565f`.

Environment: rustc 1.97.1 (8bab26f4f 2026-07-14); cargo 1.97.1;
Python 3.12.8; python-chess 1.11.1; pytest 9.2.0; Lean 4.36.0;
Tectonic 0.17.0; pdfTeX 1.40.29 (TeX Live 2026); Poppler 26.07.0;
pypdf 7.3.0; Google Chrome 158.0.8127.108 with Playwright 1.65.3 for the
figure sources; macOS 26.6.2 on arm64. This is macOS validation, not Linux
or native Windows validation. The Rust and Lean runs shared the machine, so
the durations are not benchmarks.

## What this run does not cover

- **PDFs.** Codex built the paper PDF and the three book PDFs on Windows.
  This run read them and rebuilt the paper for comparison. It did not
  rebuild the books.
- **Reviews.** The independent AI reviews were not repeated. They rest on
  the graphs shown above to be unchanged.
- **Later commits.** Commits after the measured one may add records only.
  Before tagging, confirm with `git diff --stat 2764c062 <release commit>`
  that no runtime source, method document, checker, method book, paper
  source, figure or PDF, or package configuration changed.
