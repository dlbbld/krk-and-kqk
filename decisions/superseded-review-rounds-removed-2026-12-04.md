# Superseded review rounds removed, 2026-12-04

Daniel asked on 2026-12-04, while preparing release 1.0.0, why the repository
still held reviews from October. The gate needs the independent AI reviews of
the current text and nothing older. He adopted the scope Codex proposed:

- keep the current and the immediately preceding independent review round of
  each method;
- remove older review reports and transcripts, including the four Codex
  session files of 26 October;
- preserve the inputs needed to reproduce the shared-checker pilot, and any
  method decision, measurement or unresolved finding that still matters;
- cite the December reviews in the paper and check that the retained checks
  and links still work.

This follows the replacement rule in
[publication-readiness.md](../publication-readiness.md) ("Iterative review and
replacement"). It changes neither the review procedure nor the gate. No
method, controller or measurement changed.

## Kept

| Method | Current round | Preceding round |
| --- | --- | --- |
| KRK half-board | [Gemini, 1 December](gemini-krk-half-instruction-first-2026-12-01.md) · [Grok, 2 December](grok-krk-half-shared-2026-12-02.md) | [Gemini](gemini-krk-half-review-2026-11-18.md) · [Grok](grok-krk-half-review-2026-11-18.md), 18 November |
| KRK quarter-board | [Gemini](gemini-krk-quarter-shared-2026-12-02.md) · [Grok](grok-krk-quarter-shared-2026-12-02.md), 2 December | [Gemini](gemini-krk-quarter-review-2026-11-18.md) · [Grok](grok-krk-quarter-review-2026-11-18.md), 18 November |
| KQK Knight Follow | [Gemini](gemini-knight-follow-shared-2026-12-02.md) · [Grok](grok-knight-follow-shared-2026-12-02.md), 2 December | [Gemini](gemini-kqk-knight-follow-strict-2026-11-26.md) · [Grok](grok-kqk-knight-follow-review-2026-11-26.md), 26 November |

Also kept, with their evidence:

- the preparation, audit and repair records of the December reviews and the
  [shared checker](shared-review-checker-2026-12-01.md);
- the reviews of 30 November by
  [Gemini](gemini-high-level-three-methods-2026-11-30.md) and
  [Grok](grok-high-level-three-methods-2026-11-30.md). The shared-checker
  pilot loads four of its five frozen reviewer programs from their evidence
  folders, and the fifth from Gemini's half-board review of 1 December;
- the [reconciliation of 19 November](two-independent-reviews-2026-11-19.md),
  which covers the preceding round of the two rook methods;
- two files of the Claude cloud review of 26 October, under
  `evidence/claude-review-2026-10-26/kqk-knight-approach/`:
  `cloud-reading/work/reading.md` and `cloud-comparison/work/comparison.md`.
  The [knight-distance decision](kqk-k2-knight-distance-2026-10-27.md) and the
  [remaining review findings](received-review-findings-2026-10-26.md) cite
  them as their source;
- every method decision with its measurements and every release
  verification record. None of them was a review report.

## Removed

Twenty records and 5,260 evidence files, about 447 MB.

| Record | Evidence folder | Files | Size |
| --- | --- | ---: | ---: |
| `claude-review-2026-10-26.md`, `claude-cloud-knight-review-2026-10-26.md`, `review-allocation-2026-10-26.md` | `claude-review-2026-10-26` | 2,036 | 207 MB |
| `codex-review-2026-10-26.md` | `codex-review-2026-10-26` | 54 | 2 MB |
| `gemini-krk-half-review-2026-11-01.md` | `gemini-krk-half-review-2026-11-01` | 1,473 | 101 MB |
| `gemini-kqk-knight-follow-review-2026-11-11.md` | `gemini-kqk-knight-follow-review-2026-11-11` | 229 | 26 MB |
| `gemini-kqk-knight-follow-review-2026-11-18.md` | `gemini-kqk-knight-follow-review-2026-11-18` | 706 | 79 MB |
| `grok-kqk-knight-follow-review-2026-11-18.md` | `grok-kqk-knight-follow-review-2026-11-18` | 58 | 3 MB |
| `gemini-high-level-krk-half-2026-11-16.md` | `gemini-high-level-krk-half-2026-11-16` | 107 | 4 MB |
| `gemini-high-level-krk-quarter-2026-11-17.md` | `gemini-high-level-krk-quarter-2026-11-17` | 129 | 4 MB |
| `gemini-high-level-kqk-knight-follow-2026-11-17.md` | `gemini-high-level-kqk-knight-follow-2026-11-17` | 176 | 7 MB |
| `gemini-high-level-kqk-knight-follow-2026-11-26.md` | `gemini-high-level-kqk-knight-follow-2026-11-26` | 71 | 3 MB |
| `grok-high-level-reviews-2026-11-15-to-17.md` | none | | |
| `instruction-litmus-comparison.md`, `instruction-litmus-gemini-agy-krk-half.md`, `instruction-litmus-gemini-argon-krk-half.md`, `instruction-litmus-grok-local-krk-half.md`, `krk-half-wording-review-2026-10-18.md` | `instruction-litmus` | 64 | 1 MB |
| `kqk-cage-knight-independent-2026-10-20.md` | `kqk-cage-knight-independent-2026-10-20` | 81 | 2 MB |
| `krk-quarter-independent-2026-10-19.md` | `krk-quarter-independent-2026-10-19` | 76 | 1 MB |

The Knight Follow reviews of 11 and 18 November are older than its preceding
round of 26 November. The reviews of 15 to 17 November and Gemini's Knight
Follow report of 26 November were development reviews with the whole method
document; they never counted for the gate.

## Where the removed files can still be read

Every removed file is in commit
`086ba07a631f54711e7072d58a3cd1779abe2c3d`, the last one before the removal.
Do not rewrite that commit away. [Release 0.8.0](https://github.com/dlbbld/krk-and-kqk/tree/0.8.0)
also holds all of them except `gemini-high-level-kqk-knight-follow-2026-11-26.md`
with its evidence folder and `grok-high-level-reviews-2026-11-15-to-17.md`,
which were written after that release.

## References

Ten links in five retained records and three in the changelog pointed at
removed records. Each now names the file without a link and says it was
removed on 2026-12-04. The index of [research records](README.md) no longer
mentions two removed reports. Records under `evidence/` that name a removed
folder stay as received.

The paper's section on the independent reviews cites the six December
records. The document gate, the tests and the live checks were run after the
removal; the changelog entry of 2026-12-04 gives the results.
