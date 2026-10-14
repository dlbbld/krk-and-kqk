# Release 0.3.0 verification

Release title: **Method refinements**. Checked on 2026-10-14.
**Development release, not yet certified for learners**, under Daniel's
development-release decision of 2026-10-14 in [PROJECT_DNA.md](../PROJECT_DNA.md).
This technical verification is not a publication-readiness review: the
[gate](../publication-readiness.md) still requires two independent AI reviews
and recorded human practice, and remains pending.

Candidate (measured) commit: `416a63e56509eae872507e9283c43464d7751f37`.
Cargo package and lockfile version: **0.3.0**.
Complete runtime source identity: `4034ef255d2957b4`, the same as the
development commits since `a0796dd`; the package version is not part of it.

## Result

All three methods mate from every legal White-to-move starting position under
**every permitted White choice and every legal Black reply**. There are zero
failing starts. Each measured length is the longest continuation, counted in
White moves.

| Method | Mating / legal starts | Reachable states | Mean longest line | Maximum White moves |
| --- | --- | --- | --- | --- |
| KRK half-board | 175,168 / 175,168 | 241,840 | 21.982188528 | 47 |
| Half-board with optional optimization | 175,168 / 175,168 | 241,040 | 16.770574534 | 31 |
| KRK quarter-board | 175,168 / 175,168 | 180,048 | 24.956658750 | 36 |
| KQK cage method | 144,508 / 144,508 | 193,772 | 14.722672793 | 32 |

Move-clock draw rules are excluded from these theoretical method lengths.

## Checks

Run on a clean detached worktree of the measured commit:

- `tests/evidence_harness.py` exits 0: **61 Rust tests**, **32 Python tests**
  (9 + 2 + 12 + 9), independent complete-graph verification of all four
  variants, and **400** complete longest-line game replays per variant
  (**1,600** in total).
- `cargo fmt --all -- --check` and
  `cargo clippy --all-targets -- -D warnings` pass.
- The four audits report the figures above; both executables report
  `4034ef255d2957b4`.
- `tools/checks/kqk_current_rule_check.py` passes: the controller and the
  independent Python model agree on all 193,772 states, 520,928 White choices
  and 1,765,008 reply edges, writing only to ignored `target/`.
- The worktree had no tracked changes after the run.
- `python tools/doc_gates.py` cannot pass on the candidate, whose changelog and
  README link to this record; it passes once the record exists and is rerun on
  the final release commit before tagging.

Commits after the candidate add this record and its log and correct release
documentation: the changelog's comparison with 0.2.0, the development-release
wording in the governing documents, the README's verification commands and one
stale changelog pointer. As [RELEASING.md](../RELEASING.md) requires,
`git diff --stat` from the candidate to the final commit is checked before
tagging to show that no runtime source, method document or package
configuration changed.

**Before publishing the GitHub release:** Daniel confirms that automatic
GitHub-to-Zenodo archiving is not enabled for this repository, so that no
archival deposit is created. That setting cannot be inspected from the
verification environment. The tree contains no `.zenodo.json` or citation file.

Platform: Linux x86_64, cargo 1.97.0, Python 3.13.16, python-chess 1.11.2.
Native Windows execution was not part of this verification.

The [execution log](evidence/release-0.3.0-verification.log) records the
commands, measurements, source identity and built-executable SHA-256
observations. Executable hashes are observations of this build, not proofs of
provenance.
