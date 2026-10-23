# Release 0.4.0 verification

Release title: **Five methods, clearer instructions**. Checked on 2026-10-23.
**Development release, not yet certified for learners.** The
[publication-readiness gate](../publication-readiness.md) remains pending.

Candidate (measured) commit: `1e95cfc99ac48a830102be9807a7238dbb86eaf4`.
Cargo package and generated lockfile version: **0.4.0**.
Runtime source identity: **`3dff09a0c66ff190`**. This source digest is distinct
from the candidate Git commit and from individual file hashes. The version
change does not change the runtime source digest.

## Results

All five methods and the optional KRK half-board optimization mate from every
legal White-to-move start under every permitted White choice and legal Black
reply. Each length is the longest continuation, counted in White moves.

| Method | Mating / legal starts | Reachable states | Mean longest line | Maximum White moves |
| --- | --- | --- | --- | --- |
| KRK half-board | 175,168 / 175,168 | 241,840 | 21.982188528 | 47 |
| KRK half-board with optional optimization | 175,168 / 175,168 | 241,040 | 16.770574534 | 31 |
| KRK quarter-board | 175,168 / 175,168 | 180,056 | 24.956932773 | 36 |
| KQK knight approach | 144,508 / 144,508 | 193,772 | 15.516566557 | 33 |
| KQK half-board | 144,508 / 144,508 | 202,852 | 19.258089518 | 47 |
| KQK quarter-board | 144,508 / 144,508 | 293,144 | 15.537492734 | 37 |

Means weight each legal starting position once and are rounded to nine decimal
places. Move-clock draw rules are excluded from these theoretical lengths.
The graph check independently verifies legality, complete Black replies,
successor boards, terminal mates and every stored longest-line value. This
release run does not add a full-domain threefold-history audit; retained
scoped history checks remain evidence for their stated source identities.

## Checks and reproducibility

All verification ran natively on Windows, without a WSL fallback or changes
to Smart App Control. Toolchain: cargo and rustc 1.96.1, Python 3.12.10,
python-chess 1.11.2. The committed candidate was clean before verification.

The commands documented in [README.md](../README.md) passed:

- `cargo check --all-targets` and `cargo build --release --bins`;
- `cargo test --all-targets`: **103 Rust tests**;
- `python tests/evidence_harness.py`: its Rust checks and selected **32 Python
  tests**, all six complete exported graphs, and **400 complete game replays
  per variant (2,400 total)**;
- `cargo fmt --all -- --check`;
- `cargo clippy --all-targets -- -D warnings`;
- `python tools/doc_gates.py`;
- all six documented method audits, with zero failing starts.

Additionally, `python -X utf8 -B -m unittest discover -s tests -p 'test_*.py'`
passed the full **59-test Python suite** on the same candidate. The 32 harness
checks are included in those 59 and are not additional distinct tests.

The release preparation extends the harness and validator to the current
KQK quarter-board controller, replacing the stale validator rejection left
from removal of the earlier connected method. It changes no playing rule.
Those tooling changes are included in the measured candidate.

The [execution log](evidence/release-0.4.0-verification.log) retains every
command and exit status, all audit figures, recording-time source and method
file identity checks, and executable SHA-256 observations. Native executable
hashes identify this build; they are not proofs of provenance.

Execution-log SHA-256 (UTF-8 with LF line endings, as stored in Git):
`3fc9d965142019d0ebbadc41d24373b25234cfd3165f56e4560d2754c2c2559e`.
The candidate contains the exact measured source and checking tools; all
runtime files, package files and five method documents were compared with
that commit again when recording these results.

## Release preflight

The authenticated GitHub API reported **zero repository webhooks** and
**zero Actions workflows** before verification. No automatic GitHub-to-Zenodo
archival hook or workflow is configured. Repeat this check immediately before
publishing the GitHub release; no archival deposit is authorized.

After the candidate, only this record, its execution log and release
presentation documentation may change. Before tagging the actual merge
commit, rerun the documentation gate and inspect the candidate-to-merge diff
to confirm no runtime source, method document or package configuration changed.
Merge the release PR without squashing or rebasing, preserving all commits
cited by the evidence records.
