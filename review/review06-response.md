# Response to review06

Checked against the reviewed branch and the current instructions on 5 October
2026. The KQK crossing wording, quarter-board B3 wording and missing Q1 reference
are corrected. The raw FR2 boundary is documented. Every permitted move set is
unchanged.

## Findings

### R6-1 — KQK crossing while building a cage

Confirmed. The crossing restriction now explicitly applies while a cage already
exists. C1 permits crossing either line to build the first cage. Queen safety,
corner restrictions and the existing C2 crossing condition still apply.

The review's counts reproduce exactly: C1 decides 72,108 legal positions;
35,760 permit crossing. Applying the unqualified restriction would leave 27,224
without a move and narrow another 8,536. The code already implements the correct
scope. A regression fixture checks both review examples, including the position
whose only instructed move crosses.

### R6-2 — B3's equal king moves

Confirmed count: all 720 B3 decisions offer at least two king moves. The general
instruction already allows any permitted move; B3 now says so explicitly too.

These moves form the same cage: the rook and Black's king do not move, so the
rectangle and its size stay fixed. The redundant "smallest available cage"
wording and size filter are removed. An exhaustive comparison over all 175,168
legal KRK placements finds identical rule labels and complete move sets.

### R6-3 — Four empty raw FR2 results

Accurate for the stateless inspector; it is not a complete-game dead end. All
20 connected one-square confinements are Quick starting positions. In each,
`Play::new` selects Quick and supplies mating moves. This includes all four
positions where the raw `rule_moves` inspector returns `(FR2, [])`.

The implementation guide and the source now state this boundary. Complete games
use `Play::new`; ordinary phase four never receives a connected one-square
confinement. The rank/file ambiguity in that excluded input therefore has no
effect on play. The guide also states the R2 geometry used to recognise target
arrival and retain its rook follow-up.

### R6-4 — Missing Q1 reference

Confirmed and corrected. The historical half-board audit now links to the
[current Q1 instructions](../docs/krk-half-board-method.md#quick--the-one-check-at-the-start)
instead of citing the missing extension specification.

## Verification

Runtime source identity: `f0a3c3138cfaaef7`.

The complete `tests/evidence_harness.py` run passes: all 37 Rust tests and all
11 Python tests, independent complete-graph checks for all three methods, and
400 sampled longest games per method (1,200 total). Every permitted White
choice and every legal Black reply is counted, using the longest successor.

| Method | Starts mating / legal starts | Reachable states | Mean longest line | Maximum White moves |
| --- | --- | --- | --- | --- |
| Half-board | 175,168 / 175,168 | 242,784 | 21.982188528 | 47 |
| Quarter-board | 175,168 / 175,168 | 178,044 | 23.828210632 | 33 |
| KQK | 144,508 / 144,508 | 144,508 | 13.425969496 | 33 |

All methods have zero failing starts. Native Windows release audits match these
WSL measurements exactly, and both platforms report the same runtime source
identity. Formatting, native Clippy with warnings denied, current-document links
and every local Markdown link in the repaired historical audit pass.

The harness ran from an exact source copy in WSL's Linux filesystem. Windows
release builds, audits and Clippy ran against the Windows checkout. The Rust
unit-test result is the executed WSL suite.

Evidence:

- [Full harness and exhaustive review checks](review06-verification/full-harness.log).
- [Structured results and executable identities](review06-verification/results.json).
- Native audits: [half-board](review06-verification/native-half-audit.txt),
  [quarter-board](review06-verification/native-quarter-audit.txt),
  [KQK](review06-verification/native-queen-audit.txt).

Reproduce the complete harness with `python tests/evidence_harness.py` after
installing Rust and python-chess in the environment where it will run.
