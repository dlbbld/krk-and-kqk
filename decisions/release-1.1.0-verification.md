# Verification of the 1.1.0 release candidate

**Random winning play in five chess endgames** · 18 December 2026

Candidate [`f0f82c592cd34aa220b7263019df16568c136d08`](https://github.com/dlbbld/krk-and-kqk/commit/f0f82c592cd34aa220b7263019df16568c136d08)
on `random-measure`. Controller source identity `dfb8de021c2f3b69`.

Daniel chose to verify the [new study](random-measure.md) and documentation
and compare the retained material with [release 1.0.0](https://github.com/dlbbld/krk-and-kqk/releases/tag/1.0.0).
See the [scope decision](development/project-decisions.md#software-and-research-releases-2026-12-18)
and [verification log](evidence/release-1.1.0-verification.txt).

## Study

The two commands below ran in Ubuntu under WSL on files extracted with
`git archive` from the candidate. Standard output from each matched the
corresponding Git blob byte for byte for all six runs. The [means](evidence/random-measure.txt)
include exact rational bounds. The [mate counts](evidence/random-measure-mates.txt)
include both the full boards and the symmetry classes.

```sh
python3 tools/checks/random_measure.py > random-measure.txt
cmp decisions/evidence/random-measure.txt random-measure.txt
python3 tools/checks/random_measure.py --mates > random-measure-mates.txt
cmp decisions/evidence/random-measure-mates.txt random-measure-mates.txt
```

The [recorded independent calculation](evidence/random-measure-independent.txt)
agrees on the first 18 decimal places of every mean. For each pair of exact
rational bounds, multiplying both endpoints by 10¹⁸ and taking their integer
parts gave the same value. The study tables match those prefixes and the
counts of reachable boards and symmetry classes. The five starting FENs
match the checker and the [tablebase record](evidence/random-measure-tablebase-claims.txt).
The supporting independent calculations were not rerun.

The [original source hashes](random-measure.md#recorded-source) match the
Git blobs at `5af387a1` for the means and `b01cd0d4` for the counts.
The candidate uses the latter checker for both commands. The [independent
verification script](../tools/checks/random_measure_independent/core/run.sh)
now documents the C++20 standard it already requested. Its commands are
unchanged. The main study checker uses C++17.

## Retained 1.0.0 evidence

The tag resolves to `625b662fd433221f32df0ffb99b7161a8f4a9bd6`.
Git tree identities match for `src`, `tests`, `proof`, `docs/methods` and
`paper` (247 files, including the three books and all four PDFs).
All 200 paths under `tools` at that tag remain unchanged. The two root
Cargo files differ only in the package version. Computing the digest from
the 15 Rust source blobs using the algorithm in [lib.rs](../src/lib.rs)
gave the identity above.

```sh
git diff --exit-code 1.0.0 f0f82c59 -- src tests proof docs/methods paper
git diff --exit-code --diff-filter=a 1.0.0 f0f82c59 -- tools
git diff 1.0.0 f0f82c59 -- Cargo.toml Cargo.lock
```

The second command excludes additions. The [1.0.0 method verification](whole-method-verification-1.0.0-2026-12-08.md)
applies to the retained files. No controller tests, method audits, Lean
builds or publication builds were run for this candidate.

## Documentation

The candidate passed the local link and exchange dependency gate, 12
documentation controls, and checks of the new heading links and study
navigation. The [release procedure](../RELEASING.md#publish) still requires
checks of the actual merge, tag and draft before publication.
