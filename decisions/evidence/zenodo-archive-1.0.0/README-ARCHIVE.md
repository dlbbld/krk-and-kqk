# Human-Readable Mating Procedures for KRK and KQK: Reference Implementation and Verification Artifacts

Version 1.0.0, 8 December 2026. Author: Daniel Bächli, independent researcher,
Switzerland.

This archive holds the material behind the paper *Human-Readable Mating
Procedures for KRK and KQK with Instruction-Aware Exhaustive Verification*:
the three sets of playing instructions, the programs that play and check
them, the Lean proofs, the records of the independent readings, and the paper
with its build inputs. It lets a reader play the three methods and check the
paper's results independently.

## Identity

| What | Value |
| --- | --- |
| Repository | https://github.com/dlbbld/krk-and-kqk |
| Release tag | `1.0.0` |
| Tagged commit | `625b662fd433221f32df0ffb99b7161a8f4a9bd6` |
| Verified candidate commit | `4bb074e3dd86566a24288e73981113f91c2a4140` |
| Runtime source identity (`krk_daniel build-id`) | `dfb8de021c2f3b69` |
| Earlier measured build, cited by the paper for its comparisons | `443117dacc17f82e`; it exports the same three graphs apart from the identity line |

Every file in this archive except this README and `MANIFEST.sha256` is a file
of the tagged commit, byte for byte, at its repository path. `MANIFEST.sha256`
lists the SHA-256 of every file. Check it from the archive root with
`shasum -a 256 -c MANIFEST.sha256`.

Commits after the verified candidate add the verification record, the
readiness decision, status documents and the release name only. No program,
proof, method document, checker, test, method book, paper source, figure or
PDF differs between the candidate and the tag.

## What is in the archive

| Reader's question | Where |
| --- | --- |
| What are the methods? | `docs/methods/krk-half-board-method.md`, `docs/methods/krk-quarter-board-method.md`, `docs/methods/kqk-knight-follow-method.md`, with example games under `docs/methods/examples/` |
| How do I learn to play them? | The three illustrated method books in `docs/methods/book/`, each as standalone HTML and as an A4 PDF |
| What does the paper say? | `paper/paper.pdf`, with its source `paper/paper.tex`, `paper/references.bib`, the generated appendices in `paper/generated/` and the figures in `paper/figures/` |
| Which programs play and check the methods? | The Rust controller in `src/` (`Cargo.toml`, `Cargo.lock`), the Python tools and checkers in `tools/`, the tests in `tests/` |
| Where are the formal proofs? | `proof/`, with its guide `proof/README.md` |
| What was verified, and with which results? | `decisions/whole-method-verification-1.0.0-2026-12-08.md` and its evidence folder; the earlier runs of 5, 6 and 8 December beside it |
| What did the independent readers do? | The six review records `decisions/gemini-*-shared-*.md` and `decisions/grok-*-shared-*.md`, each with its complete evidence folder under `decisions/evidence/`: the instruction input, the frozen reviewer program, the reports and the recorded comparison. `decisions/shared-review-checker-2026-12-01.md` and its evidence hold the checker that measured them |
| On which evidence was the release declared ready? | `publication-readiness.md` and `decisions/readiness-1.0.0-2026-12-06.md` |
| What changed between versions? | `CHANGELOG.md` |

## How the files were selected

The selection follows the publication plan in
`docs/authorship-and-publication.md`. It contains:

- every tagged file outside `decisions/` and `review-process/`;
- `decisions/development/`, the project's decision log and book requirements;
- the readiness record, the verification records, the six review records and
  the decision records that the reader documents, the paper, the changelog,
  the tools or the tests link to directly;
- the evidence folders of the six reviews, of the shared checker, of the
  verification runs, of the six-review reconciliation and of the
  instruction-model pairings, and the few evidence files the tests read.

It leaves out the review exchange (`review-process/`), the evidence of
superseded review rounds and of experiments that were not adopted, the Git
history and all build output. Some decision records in the archive link to
such files. Those links resolve in the repository at tag `1.0.0`. For the
same reason the repository's documentation gate, `tools/doc_gates.py`, is a
check of the repository and reports those links when run here.

## Reproduce the results

Tools used for the recorded run: Rust 1.97.1, Python 3.12.8 with
python-chess 1.11.1 and pytest 9.2.0, Lean 4.36.0, Tectonic 0.17.0 or
pdfLaTeX 1.40.29 with BibTeX. The run was on macOS 26.6.2 (arm64). Run the
commands from the archive root.

### The mating results (Table 3 of the paper)

```sh
cargo build --release --bins
target/release/krk_daniel build-id
target/release/krk_daniel --half audit
target/release/krk_daniel --quarter audit
target/release/kqk_daniel --knight-follow audit
```

Expected: `dfb8de021c2f3b69`, and for each method that every legal starting
position mates under every allowed choice and reply:

| Method | Legal starts | Reached states | Longest line, White moves | Mean of the longest lines |
| --- | ---: | ---: | ---: | ---: |
| KRK half-board | 175,168 | 242,840 | 37 | 18.143610705 |
| KRK quarter-board | 175,168 | 176,672 | 36 | 24.908864633 |
| KQK Knight Follow | 144,508 | 195,148 | 31 | 14.381792012 |

### The program tests and the checks against the written instructions

```sh
cargo test --all-targets
python3 -m pytest -q tests
python3 tests/evidence_harness.py
python3 tools/live_checks.py
python3 tools/glossary_gate.py
python3 tools/checks/method_surface_check.py --binary-dir target/release
```

Expected: 73 Rust tests and 200 Python tests pass; the evidence harness
replays every complete graph and 400 longest games of each method; the live
checks pass, among them the instruction-model pairings with 313,984, 289,888
and 288,336 paired states and no difference, and the replay of 111 example
games.

Seven of these checks use Git, which an unpacked archive does not have:

- `method_surface_check.py` and the live checks `krk-half-pairing`,
  `krk-quarter-pairing`, `finishing-tables` and `queen-terminal-choices`
  record the current commit in their receipts. They run here after
  `git init && git add -A && git commit -m archive`; any commit will do.
- The live checks `rule-forms` and `unused-definitions` compare with earlier
  versions of two files in the Git history. They need a clone of the
  repository at tag `1.0.0`.

Without Git, 21 of the 27 live checks pass in the archive; after the three
Git commands above, 25. All 27 pass in a clone of the tag, as the
verification record shows, and its evidence folder holds the receipts of
the pairings at the verified commit.

### The Lean proofs

```sh
cd proof
lake build
```

Expected: all 86 jobs build. The mating and repetition theorems for the three
methods depend on one `native_decide` axiom each. The three witness theorems,
which replay a longest game of 37, 36 and 31 White moves, depend on `propext`,
`Classical.choice` and `Quot.sound` only. `proof/README.md` gives the commands
that compare the Lean rules with the controller's graphs by play.

### The method books against the method

```sh
target/release/krk_daniel --half graph > half-graph.txt
target/release/krk_daniel --quarter graph > quarter-graph.txt
target/release/kqk_daniel --knight-follow graph > kf-graph.txt
python3 tools/checks/krk_half_method_book_html_check.py docs/methods/book/krk-half-board-method-book.html half-graph.txt
python3 tools/checks/krk_quarter_book_html_check.py docs/methods/book/krk-quarter-board-method-book.html quarter-graph.txt
python3 tools/checks/kqk_knight_follow_book_html_check.py docs/methods/book/kqk-knight-follow-method-book.html kf-graph.txt
```

Expected: each ends with `differences: 0`. The exported graphs have the
SHA-256 digests `5b9cd238…`, `14aac702…` and `844d0bc7…` given in full in
the verification record.

### The paper

```sh
python3 paper/tools/instructions_to_tex.py
cd paper
tectonic paper.tex
```

Expected: the first command regenerates the three appendices from the method
documents without changing a byte; the second builds a 33-page PDF with the
page text of `paper/paper.pdf`. For the arXiv route, `paper.tex`,
`references.bib`, `generated/*.tex` and `figures/*.pdf` build with pdfLaTeX
and BibTeX to 33 pages. `paper/README.md` has the details.

## The six independent readings

Gemini and Grok each read the three sets of instructions without access to
the project's programs, wrote a move selector from the text alone, and had it
measured by the shared checker and compared with the author's program on
every paired state. Each review record names its instruction input by
SHA-256, the frozen selector, the blind result and the comparison. The
evidence folders hold these files as they were frozen.

## Licences and citation

The software is licensed under GPL-3.0-only and the written material under
CC BY 4.0. `LICENSE` states the split and names the chess-piece artwork by
Colin M. L. Burnett, which keeps its own licences; `LICENSES/` holds the GPL
text.

Cite this archive as: Daniel Bächli, *Human-Readable Mating Procedures for
KRK and KQK: Reference Implementation and Verification Artifacts*, version
1.0.0, Zenodo, 2026, https://doi.org/10.5281/zenodo.24607246.
