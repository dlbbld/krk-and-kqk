# Release 0.5.0 verification

Release title: **Refined methods, consistent definitions**. Checked on 2026-10-27.
**Development release, not yet certified for learners.** The
[publication-readiness gate](../publication-readiness.md) remains pending.

Candidate (measured) commit: `0be6991bc10c5aeabf4ba83ca3dd58efa3757f76`.
Cargo package and generated lockfile version: **0.5.0**.
Runtime source identity: **`953328dc714a97dc`**. This digest is distinct
from the candidate Git commit, executable hashes and individual file hashes.

## Results

All five methods and the optional KRK half-board optimization mate from every
legal White-to-move start under every permitted White choice and legal Black
reply. Lengths count White moves along the longest permitted continuation.

| Method | Mating / legal starts | Reachable states | Mean longest line | Maximum White moves |
| --- | --- | --- | --- | --- |
| KRK half-board | 175,168 / 175,168 | 241,840 | 21.982188528 | 47 |
| KRK half-board with optional optimization | 175,168 / 175,168 | 241,040 | 16.770574534 | 31 |
| KRK quarter-board | 175,168 / 175,168 | 177,480 | 25.041605773 | 36 |
| KQK knight approach | 144,508 / 144,508 | 171,044 | 15.517175520 | 33 |
| KQK half-board | 144,508 / 144,508 | 202,356 | 19.298059623 | 47 |
| KQK quarter-board | 144,508 / 144,508 | 293,464 | 15.555208016 | 37 |

Means weight each legal start once. Theoretical lengths exclude move-clock draw
rules. The independent graph replay verifies chess legality, complete Black
replies, successor boards, terminal mates and every stored longest-line value.
The current full-domain board-history checks found no path reaching a third
occurrence of a board with the same side to move, for either turn in all six
variants. This is computational evidence for the specified controllers and
starting domain, not evidence of human usability or a completed readiness review.

## Checks and reproducibility

Validation ran under Ubuntu/WSL in an isolated checkout, using
rustc 1.96.0 (ac68faa20 2026-05-25), cargo 1.96.0 (30a34c682 2026-05-25),
Python 3.14.4 and python-chess 1.11.2. Windows Git supplied Git
operations for the Windows-managed worktree. Smart App Control and other Windows
security settings were unchanged. Native Windows executable validation is not
claimed for this release run; existing Windows build artifacts were preserved.

All commands documented in [README.md](../README.md) passed:

- `cargo check --all-targets` and `cargo build --release --bins`;
- `cargo test --all-targets`: **105 Rust tests**;
- `python tests/evidence_harness.py`: its Rust and Python checks, six complete
  graph replays and 400 complete game replays per variant (2,400 total);
- `cargo fmt --all -- --check` and `cargo clippy --all-targets -- -D warnings`;
- `python tools/doc_gates.py`;
- all six method audits, with zero failing starts;
- `python tools/live_checks.py`: **28 of 28 checks**, including the document
  models, continuations, finishing tables, example games, phase exit states,
  skipped conditions, optional optimization and full-domain board histories.

The additional full Python discovery run passed **75 tests**. Harness
Python tests are included in that total, not additional distinct tests.

The candidate includes Claude's three final commits through `968d540`, the
example generator's correction to select a direction after B1 and Black's reply,
and code-style repairs. The L3 condition checker now uses the current one-line
cage's finishing-table row while the queen approaches its lock square. The
optional-optimization checker writes its PGNs beside the requested result receipt,
preserving historical evidence. All 40 existing rook half-board example files and their
document headings match the generated examples. No new playing instruction was
introduced by these release repairs.

The [execution log](evidence/release-0.5.0-verification.log) retains commands,
exit statuses, audit figures, live checker results and tool versions. Its SHA-256
(UTF-8 with LF line endings, as stored in Git) is `fe34104d74a435c48d17ff861545817c74835a82feb627f4988bc7d6e9b6db2a`.
The [manifest](evidence/release-0.5.0-manifest.json) records the exact candidate,
method SHA-256 values with LF normalization, executable SHA-256 observations and
the reconstructed runtime source identity. Executable hashes identify this Linux
build; they are not proofs of provenance.

The checkout was clean before and after verification. At recording time all
runtime source files were reconstructed from the candidate's committed blobs,
matched against the measured files and rehashed to the measured runtime identity.
All five method documents were likewise compared against their committed blobs
and their pre-run hashes. Source, method documents, package files, tests and
checking tools still match the candidate in the release branch.

## Release preflight

Before verification and again at recording time, the authenticated GitHub API
reported zero repository webhooks and zero Actions workflows. The latter
observation and its timestamp are retained in the manifest. Repeat immediately before publishing to
confirm automatic GitHub-to-Zenodo archiving remains off. No archival deposit is
authorized. After the candidate, only evidence and release presentation documents
may change. Rerun the documentation gate on the final merge commit and compare
the candidate-to-merge diff before tagging. Merge without squashing or rebasing
so all cited evidence commits remain reachable.
