# Release 0.8.0 verification

Release title: **Knight-follow and lean proofs**. Date: **2026-11-25**.
This is a **development release**.
The [scientific publication gate](../publication-readiness.md) remains pending.
No archival deposit is authorized.

Measured candidate: **`c89cf4e9458bc766a3c9e4a2811ada09f5d8d01e`**.
Cargo package and lockfile version: **0.8.0**.
Runtime source identity: **`c2ae5cb5aed561e8`**.
Git commits, runtime digests and raw file hashes are distinct identities.

## Scope and results

All six methods and the retained KRK half-board axis-switch experiment mate
from every legal White-to-move starting position, under every permitted White
choice and every legal Black reply. The starting halfmove clock is zero. Both
KRK methods assume no castling rights. Lengths are in White moves; the mean
averages each starting position's longest permitted continuation. It is not
optimal chess distance or average human play.

| Method / variant | Mating / legal starts | Reached states | Maximum White moves | Mean per-start longest line |
| --- | ---: | ---: | ---: | ---: |
| KRK half-board | 175,168 / 175,168 | 242,840 | 37 | 18.143610705 |
| KRK half-board axis-switch experiment | 175,168 / 175,168 | 241,040 | 31 | 16.770574534 |
| KRK quarter-board | 175,168 / 175,168 | 176,672 | 36 | 24.908864633 |
| KQK Knight Follow | 144,508 / 144,508 | 195,172 | 31 | 14.382788496 |
| KQK half-board | 144,508 / 144,508 | 202,508 | 26 | 11.771251419 |
| KQK quarter-board | 144,508 / 144,508 | 279,368 | 30 | 13.694660503 |
| KQK Knight Push | 144,508 / 144,508 | 293,968 | 30 | 13.021673541 |

Only the KQK Knight Follow row differs from release 0.7.0. The three
non-article queen methods remain frozen; `FROZEN.md` of this release holds
their state. They were removed from the repository on 2026-11-30.

## Fresh technical verification

The commands are those in [README.md](../README.md), run in that order on the
candidate.

- All **143 Rust tests** and **142 Python tests** pass.
- Formatting, Clippy with warnings denied and the documentation gate pass.
- The evidence harness replays all seven complete graphs with python-chess:
  legal White moves, complete Black reply sets, successor boards, terminal
  mates and longest-line values. All **2,800 complete sample games** replay
  to mate.
- All seven public audit commands pass with the figures above.
- All **34 live checks** pass.

These are code-aware checks, not independent instruction-first reviews.

## Lean proofs

The same checkout then built the [Lean proofs](../proof/README.md) with Lean
4.36.0: all 83 jobs passed. For KRK half-board, KRK quarter-board and KQK
Knight Follow they state mate within 37, 36 and 31 White moves from every
legal start and exclude threefold repetition. The theorems over all starts
depend on one `native_decide` axiom each and so trust Lean's compiler.

The Lean rules were then compared with the graphs exported by the candidate's
programs, by play from every start and without state labels.

| Method | Graph nodes | Graph edges | Pairs compared | Differences |
| --- | ---: | ---: | ---: | ---: |
| KRK half-board | 242,840 | 1,100,296 | 313,336 | 0 |
| KQK Knight Follow | 195,172 | 1,775,312 | 288,744 | 0 |
| KRK quarter-board | 176,672 | 2,611,664 | 289,888 | 0 |

Each comparison ended with its four negative controls reported. The Lean
build and the comparisons are not among the README's verification commands;
they are recorded here because the release names the proofs.

## Reproducibility

Verification used a clean detached checkout of the candidate on a cloud Linux
machine, separate from the working checkout. `git status` was empty after the
README commands and again after the Lean runs.

The [summary](evidence/release-0.8.0/summary.txt) lists every command with its
exit code and duration. The
[log archive](evidence/release-0.8.0/verification-logs.zip) holds the complete
output of each command. Its raw SHA-256 is
`3ddc8cae2208af5cbfa07887a5dbf2d9501e67fbc1179a0308f1029ace2e461a`.

Environment: rustc 1.97.0 (2d8144b78 2026-07-07); cargo 1.97.0;
Python 3.13.18; python-chess 1.11.2; Lean 4.36.0; Linux 6.18.44.
This is Linux validation, not native Windows executable validation.

The record is lighter than that of 0.7.0: it keeps the commands, their output
and the candidate's identities, and no per-input manifest.

## What changed before the candidate

A dry run of the suite on the preceding commit `cdd979e` failed in one Python
test: the generated-example inventory of KRK half-board counted the two
method-book games as unexpected files. The candidate excludes them from that
inventory; `tests/test_krk_half_method_book.py` compares them with the book.
No runtime source or method document changed. The dry run was stopped during
its live checks and none of its results is used here.

## Paper PDF

The verifying machine has no LaTeX and rebuilt no PDF. After the candidate,
commit `e09a5a7` refreshed `output/pdf/paper-draft.pdf` from the current LaTeX
draft on Daniel's computer; the LaTeX source did not change. The paper reports
the Lean proof for KRK half-board, and its coverage of the other two proofs is
an open task in [TASKS.md](../TASKS.md).

## Release preflight

The GitHub API reported zero Actions workflows for the repository on
2026-11-25. Repository webhooks and Zenodo settings could not be read from the
verifying session. On 2026-11-25, before the merge, Daniel confirmed that
automatic GitHub-to-Zenodo archiving is off. No archival deposit is authorized.

After this candidate, only release evidence and documentation may change.
Before tagging, rerun the documentation gate on the final merge commit and
confirm the candidate-to-final diff contains no runtime source, method document
or package configuration change. Merge without squash or rebase, preserving
all cited research and measurement commits.
