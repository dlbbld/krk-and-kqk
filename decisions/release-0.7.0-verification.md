# Release 0.7.0 verification

Release title: **Three article methods, refined instructions**. Date: **2026-11-16**.
This is a **development release; practical usability has not been tested**.
Further method changes and renewed independent AI reviews are expected.
The [scientific publication gate](../publication-readiness.md) remains pending.
No archival deposit is authorized.

Measured candidate: **`cef03ef253a9e7deccce6eb23c8936116dc03bdf`**.
Cargo package and generated lockfile version: **0.7.0**.
Runtime source identity: **`37070183f472de43`**.
Git commits, runtime digests and raw file hashes are distinct identities.
This candidate includes the final Aptos instruction-only PDF and builder,
the latest article instructions and the paper PDF.

## Scope and results

All six methods and the retained KRK half-board axis-switch experiment mate
from every legal White-to-move starting position, under every permitted White
choice and every legal Black reply. The starting halfmove clock is zero.
Lengths are in White moves; the mean averages each starting position's longest
permitted continuation. It is not optimal chess distance or average human play.

| Method / variant | Mating / legal starts | Reached states | Maximum White moves | Mean per-start longest line |
| --- | ---: | ---: | ---: | ---: |
| KRK half-board | 175,168 / 175,168 | 242,840 | 37 | 18.143610705 |
| KRK half-board axis-switch experiment | 175,168 / 175,168 | 241,040 | 31 | 16.770574534 |
| KRK quarter-board | 175,168 / 175,168 | 176,672 | 36 | 24.908864633 |
| KQK Knight Follow | 144,508 / 144,508 | 176,756 | 32 | 14.725080964 |
| KQK half-board | 144,508 / 144,508 | 202,508 | 26 | 11.771251419 |
| KQK quarter-board | 144,508 / 144,508 | 279,368 | 30 | 13.694660503 |
| KQK Knight Push | 144,508 / 144,508 | 293,968 | 30 | 13.021673541 |

KRK half-board's adopted core includes the 37-move edge-push refinement.
The 31-move axis-switch variant remains experimental and outside its written
instructions. The three non-article queen methods remain frozen; `FROZEN.md` of this
release holds their state. They were removed from the repository on 2026-11-30.

## Fresh technical verification

- Formatting, Clippy with warnings denied, all-target compilation and release builds pass.
- All **141 Rust tests** and **131 Python tests** pass.
- The evidence harness independently replays all seven complete graphs with
  python-chess: legal White moves, complete Black reply sets, captures,
  successor boards, terminal mates and all-successor longest-line values.
  All **2,800 complete sample games** also replay to mate.
- All **34 live checks** pass, including document models, written
  continuations, move-choice markers, terminal rules, finishing tables,
  examples, phase exits, skipped conditions and both-turn board history.
- Current method surfaces and generated paper appendices agree. Illustrated
  guides pass independent legality and controller replay, rule/step coverage
  and rejection of a deliberately false rule label.
- All seven public audit commands and documentation/dependency gates pass.

The commands are those in [README.md](../README.md), run by the committed
evidence harness and `tools/stage_three_checks.py`, plus the retained
coordinator's all-target check and seven public audits. The stage runner
repeats Python discovery after the harness's discovery; counts above count
tests once. These are code-aware checks, not independent instruction-first
reviews or practical-usability trials.

## Reproducibility

Verification used a clean detached Ubuntu/WSL checkout of the candidate,
separate from the Windows workspace and native build artifacts. It remained
clean. All **592 declared inputs** were compared byte-for-byte
with the candidate's Git archive before recording. Reconstructing the ordered
FNV-1a identity from committed Rust blobs reproduced the measured identity.
All six method documents, package files and both reading PDFs match the
committed candidate bytes.

The [manifest](evidence/release-0.7.0/manifest.json) retains input identities,
executable and graph hashes, counts, environment versions and receipt hashes.
The [execution record](evidence/release-0.7.0/execution.json),
[stage summary](evidence/release-0.7.0/summary.json) and
[live summary](evidence/release-0.7.0/live-summary.json) record successful exits.
The [log archive](evidence/release-0.7.0/verification-logs.zip) preserves original
logs and checker receipts; every member was re-read and hash-checked. Its raw
SHA-256 is `7ae4401d375ecd103b7aaeffd99a8f7e6eab1dcb2781b311ffec4bcc88115609`.
Raw-byte hashes and LF-normalized input hashes are labelled separately.

Environment: rustc 1.96.0 (ac68faa20 2026-05-25); cargo 1.96.0 (30a34c682 2026-05-25);
Python 3.14.4; python-chess 1.11.2.
Windows security settings were preserved. This is Linux/WSL validation,
not native Windows executable validation.

An earlier run at `47dffba4e47466f8c6c5c7d87719836c08499cb7` was stopped when
Daniel requested and approved the Aptos printing typography. It did not
demonstrate a technical failure. Its partial logs and coordinator are retained
separately; no partial success is combined with the final run. The final
candidate was verified afresh from the beginning.

## Printing typography

Daniel chose Aptos body with Aptos Display headings for the instruction-only
PDF. List numbers use Aptos at 10.7 pt, matching the body. Previously the
library's list defaults were Helvetica at 10 pt against Times Roman body at
10.7 pt; digits 1 and 2 themselves had equal point sizes. All used fonts are
embedded as subsets. All 13 pages were visually checked; extracted text
matches the preceding PDF apart from wrapping and footers.
[PDF checks](evidence/release-0.7.0/pdf-check.json) retain installed font hashes
and observations. Font files are not redistributed. The paper draft retains
its existing typography.

## Release preflight

The authenticated GitHub API reported zero repository webhooks and zero
Actions workflows in the retained [preflight](evidence/release-0.7.0/preflight.json).
Automatic repository archiving is off at that check; repeat it immediately
before publishing the GitHub release. No archival deposit is authorized.

After this candidate, only release evidence and documentation may change.
Before tagging, rerun the documentation gate on the final merge commit and
confirm the candidate-to-final diff contains no runtime source, method document
or package configuration change. Merge without squash or rebase, preserving
all cited research and measurement commits.
