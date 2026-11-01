# Stage-two preparation: bounded checks of all six methods

Daniel authorized stage two on 2026-10-31 after the high-level audit. This
record describes code-aware preparation for a later independent AI review.
It is not that review, exhaustive verification or publication approval.

## Retained candidate and checker

Measured source and checker commit:
`0c7996b5d113f0248e91cf667564a9b560b190e4`.
Runtime source identity: `fec095d1e64333dd`.
No production source or playing instruction changed in this stage.

- Checker: [method_spot_check.py](../tools/checks/method_spot_check.py),
  SHA-256 after CRLF-to-LF normalization:
  `eb6a6ebaa80dfc84b30069af26c334f7c8e4ff3376404eb1379ccab9ab4a27b2`.
- Production adapter: [method_spot_probe.rs](../tools/checks/method_spot_probe.rs),
  SHA-256 after CRLF-to-LF normalization:
  `03e7ce62941160eb656f28f2593c11b4c6632a6153cf54f94f69c98717820d7a`.
- [Machine receipt](evidence/method-stage-two-preparation-2026-10-31.json).
- [Focused Rust regression log](evidence/method-stage-two-preparation-2026-10-31.rust.log).

At recording time, all 110 input-file digests in the receipt were compared
with their retained bytes obtained by `git show` at the measured commit,
normalizing CRLF to LF. All matched. The runtime FNV identity was reconstructed
from that commit's ordered `SOURCE_FILES` bytes and matched the receipt and
the linked production library's build-id. The retained Rust log's normalized
SHA-256 also matched. These are distinct identities, not interchangeable hashes.

An unrelated concurrent edit of `README.md` was present during the run. It is
outside the checker's inputs and was left untouched and excluded from these
commits. Every measured runtime, model, instruction, example and checker input
is retained at the measured commit.

## Result

The bounded checks passed. No playing defect or document/controller mismatch
was found within their coverage. Stage-one cleanup findings H1–H5 remain open
in [TASKS.md](../TASKS.md); they did not block these checks.

| Method or variant | Paths reaching mate | Position visits checked | White choices checked | Visits paired with a document model |
| --- | ---: | ---: | ---: | ---: |
| KRK half-board core | 336 | 2,792 | 2,933 | — |
| KRK quarter-board | 302 | 4,921 | 5,690 | 4,921 |
| KQK half-board | 352 | 2,380 | 3,347 | — |
| KQK quarter-board | 355 | 2,915 | 4,628 | 2,915 |
| KQK Knight Follow | 352 | 2,839 | 4,590 | 2,839 |
| KQK Knight Push | 363 | 2,862 | 4,648 | 2,862 |
| KRK half-board optional optimization | 300 | 2,355 | 2,485 | — |
| Total | 2,360 | 21,064 | 28,321 | 13,537 |

Counts are visits, not unique states. Paths comprise 2,296 deterministic sampled
paths and all 64 saved example games. All applicable public rules were visited
in each variant; optional switches are excluded from the core variant's rule
inventory and included in the optimized variant. This is rule coverage, not
complete coverage of their conditions or choices over the domain.

Additional checks passed:

- 61,088 local legal Black replies were enumerated with python-chess while
  checking every permitted White choice at visited positions. No such choice
  stalemated Black or exposed our piece to immediate capture. Non-mating
  terminals were rejected. The Rust adapter also checks each traversed Black
  reply against the production chess mechanics.
- At 783 KRK king-target reply branches and 80 KQK king-target reply branches,
  every immediate Black reply was separately queried. The next move had to
  be the compulsory 3.2(2) rook or 3.3(2) queen step and its complete move set
  had to agree with the retained document model. Subsequent continuations
  were checked along the selected paths and by the instruction regressions.
- 2,009 comparisons of transformed root move sets passed under the eight board
  transformations, including the appropriate rank/file label swaps.
- Every selected complete path avoided third occurrences on both White and
  Black turns and avoided a fifty-move claim before mate. This is path-local
  history checking, not a universal history proof.
- Three negative controls rejected an incorrect rule label, incorrect move and
  missing move through the same comparator used for document-model pairing.
- 115 focused Rust regression tests passed across eight integration-test
  targets. Ten full-domain tests were filtered out deliberately (one skip
  name occurs in two targets). The exact command and exclusions are in the
  machine receipt. The bounded explicit KRK corner-task check covers its 432
  eligible entries, including all rook locations and orientations.

## Selection and scope

The sampler uses seed `20261031`. For each method/variant it combines explicit
boundary positions with twelve legal pseudorandom roots, then tests all eight
transformations of each retained base root. Queen roots additionally use the
eight rows of the Knight Follow finishing table with our king one step off
support. Actual base roots are listed in the receipt. Each walk samples one
White action and one Black reply at successive turns, while all local White
choices are checked at each visited position. A hard limit of 80 White moves
prevents unbounded sampling; reaching it would fail the check.

The explicit cases and existing regressions cover preparation, axis selection,
optional switches, direct continuations, tied choices, rule priority, maximum
shrink, edge inversions, final-cage entry, support approach and waiting. They
include KQK quarter-board's new king-target manoeuvre, compulsory restoration,
the edge-opposition exclusion and diagonal-shrink priority, as well as Knight
Push's one-line transition to phase four.

Four methods are paired against their existing separately written document
models: KRK quarter-board, KQK quarter-board, Knight Follow and Knight Push.
Each model retains its own continuation memory along each selected path;
public rule labels and complete current White move sets must agree. The two
half-board methods and the optional extension have local chess safety checks,
sampled histories, transformations and bounded instruction regression tests;
they do not have a full document-model comparison in this run.

These are reused development models with project-code access, not freshly
isolated independent AI derivations. The saved games replay through the
production `Play` controllers without constructing graphs. PGN rule annotations
are checked when present. Knight Follow and KQK half-board have no PGNs in the
current examples directory; they are covered by the generated paths and their
instruction regression tests instead.

## Reproduction

Use the retained commit in an isolated checkout, with Ubuntu/WSL Rust and
python-chess installed. Run from the repository root:

```sh
cargo build --release --lib --target-dir target/wsl-tests
rustc --edition=2024 -O tools/checks/method_spot_probe.rs \
  --extern krk_and_kqk=target/wsl-tests/release/libkrk_and_kqk.rlib \
  -L dependency=target/wsl-tests/release/deps \
  -o target/wsl-tests/method-spot-probe
python3 tools/checks/method_spot_check.py \
  --probe target/wsl-tests/method-spot-probe --regressions \
  --output target/stage-two-spot.json
```

The receipt records Python/python-chess versions, the adapter executable's raw
SHA-256 and normalized input-file hashes. Build and execution validation here
is Linux/WSL validation; native Windows execution was not validated. Windows
Smart App Control remains enabled.

## Work still required

Stage three remains pending: the complete current technical suite, exhaustive
permitted-game graphs, current document/controller comparisons and universal
history/termination checks against an exact committed candidate. Sampled path
lengths do not replace full-domain bounds. The later independent AI review
must still use its required isolated instruction-first inputs. No independent
review, release, manuscript submission or archival deposit was initiated here.
Practical usability remains untested.
