# krk-and-kqk

All six methods use [phase-based rule numbers](docs/rule-numbering.md), with
R/F for rank and file branches.

Six development mating methods, with
instruction documents and example implementations in Rust.
KRK half-board, KRK quarter-board and KQK Knight Follow are the methods of
the article in preparation. KQK half-board, KQK quarter-board and KQK Knight
Push are [frozen since 2026-11-15](FROZEN.md): complete as recorded there,
without a publication claim and without further maintenance.
The KQK half-board method is a development baseline. The
[KQK quarter-board method](docs/methods/kqk-quarter-board-method.md) now has
[a complete controller and verification](decisions/kqk-quarter-complete.md).
The playing instructions define each method. Each implementation returns
**every move those instructions allow**.

Start with the [illustrated companions](docs/methods/illustrated/README.md);
all six methods have one. Each
has an overview, rule-labelled games with diagrams, short entry cases where
needed, annotated PGNs and a printable PDF. The companions illustrate the
existing instructions.

**Publication readiness: NOT READY FOR FURTHER PUBLICATION.** Development and
instruction refinement continue. Releases remain development releases and do
not establish publication readiness. [Project DNA](PROJECT_DNA.md) records the standing
direction; the [publication gate](publication-readiness.md) requires two
independent AI reviews, clarity and simplification review, technical verification
and an authorship-ready paper.

The three article methods are explicit, step-by-step mating procedures intended
for human play, with human-readable instructions and computational verification
of their mating guarantees over the stated starting-position domain. Reader
feedback is welcome and may inform future versions.

Knight Push is a development method that started as a copy of Knight Follow
from release 0.5.0. Its controller, geometry, legality helpers, tests,
instructions and document model are separate files. Select it with
`kqk_daniel --knight-push`. Its rank and file pushing instructions are
implemented and mate from every legal start. Full-domain technical checks and
development audits are recorded. The method is frozen since 2026-11-15; its
instruction-first review is [parked](FROZEN.md).

Planned improvements are tracked in the [development task list](TASKS.md).
KRK half-board has a phase zero, stalemate prevention: **0.1** and **0.2
Stalemate prevention** mate with three prescribed rook moves (2026-11-12,
replacing 1.0; named and made single-move on 2026-11-16).
Phase one has 1.1–1.4; 1.2–1.4 continue with 1.1.
The [instruction-only first test](docs/instruction-litmus-test.md) prepares
separate AI implementation and measurement requests for all six methods.
The faster [high-level review](docs/high-level-review.md) gives a reviewer the
whole written material without program or results and compares its result
files with the author's graph; it is a development check, defined for KRK
half-board so far.

Current release: [0.8.0 — Knight-follow and lean proofs](CHANGELOG.md#080--knight-follow-and-lean-proofs--2026-11-25), a development release.

| Method | Playing instructions | Implementation |
| --- | --- | --- |
| KRK half-board | [Half-board method](docs/methods/krk-half-board-method.md) | [half.rs](src/krk/half.rs) |
| KRK quarter-board | [Quarter-board method](docs/methods/krk-quarter-board-method.md) | [quarter.rs](src/krk/quarter.rs) |
| KQK knight follow | [Knight follow method](docs/methods/kqk-knight-follow-method.md) | [knight_follow.rs](src/kqk/knight_follow.rs) |
| KQK Knight Push (development) | [Knight Push method](docs/methods/kqk-knight-push-method.md) | [knight_push.rs](src/kqk/knight_push.rs) |
| KQK half-board (development) | [Queen half-board](docs/methods/kqk-half-board-method.md) | [half.rs](src/kqk/half.rs) |
| KQK quarter-board | [Queen quarter-board](docs/methods/kqk-quarter-board-method.md) | [quarter.rs](src/kqk/quarter.rs) |

Knight Follow was named Knight Approach up to release 0.5.0 and in records
before 2026-10-31; the method itself is unchanged by the rename.

The [queen half-board instructions](docs/methods/kqk-half-board-method.md)
use local queen restrictions. Phase zero was removed on 2026-10-27
([record](decisions/kqk-no-phase-zero-2026-10-27.md)). Phase one is also
entered when the queen is a knight's move from a corner with Black's king in
or next to it ([record](decisions/kqk-half-no-zero-b-2026-10-27.md)). 1.1
explicitly ends on mate; otherwise Black replies and phase two follows.
The former evade rules (then FR3/FF3) remain removed.
On 2026-11-01 phase two gained **2.R5/2.F5 Check push**, the first step of
rebuilding the method around the queen's checks; king approach and wait are
now 2.R6/2.F6 and 2.R7/2.F7. All starts still mate; the maximum falls from 37
to 31 White moves ([record](decisions/kqk-half-check-push-2026-11-01.md)).
On 2026-11-02 2.R1/2.F1 began preferring squares at knight distance from
Black among equally tightening squares; the maximum stays 31 and the mean
falls to 13.755 ([record](decisions/kqk-half-knight-tightening-2026-11-02.md)).
Also on 2026-11-02 phase two gained **2.R6/2.F6 Queen to knight distance**
before king approach, now 2.R7/2.F7, and the wait, now 2.R8/2.F8. The maximum
falls to 26 and the mean to 11.771
([record](decisions/kqk-half-knight-queen-move-2026-11-02.md)).

Queen quarter-board handles its former phase-zero starts in phase one.
Knight Follow begins with the once-only corner mate (0.1), adopted on
2026-11-25.

Source comments identify the relevant rules, explain state and clarify technical
invariants. The method documents contain the instructions, explanations and
examples. Development history is kept in Git and the decision records.

The library separates the playing rules from chess legality and measurement:

```text
src/krk/half.rs                 half-board rules, remembered axis and phase-zero step
src/krk/quarter.rs              quarter-board rules, explicit mating steps and cage restoration
src/kqk/knight_follow.rs        knight follow phases and remembered progress
src/kqk/knight_push.rs          separate Knight Push development controller
src/kqk/knight_push/            its own geometry and legality helpers
src/kqk/half.rs                 independent queen half-board rules and held axis
src/kqk/geometry.rs             shared queen rectangle and confinement mechanics
src/board.rs                    coordinates, line-cage geometry, frames and FEN
src/core.rs                     KRK legal moves and corner transformations
src/kqk/position.rs             independent KQK attacks and legal moves
src/bin/support/measurement.rs  all-choice graph and longest-line calculation
src/bin/support/cli.rs          commands for the six implemented methods
src/bin/*_daniel.rs             small executable entry points
src/bin/krk_multi.rs            entry point for either KRK method
```

Rust uses `src/bin` for **executable source files**. Built executables are written
to `target/release`. The KQK controllers are separate library modules under `src/kqk/`.

Measurements include every allowed White choice and every legal Black reply.
A starting position counts as mating only if **all** continuations mate. Its
length is the longest continuation, counted in White moves. A cycle, stalemate,
piece capture or missing instruction counts as a failure. The graph remembers
method state as well as the three piece squares.

Build and inspect the code:

```text
cargo check --all-targets
cargo build --release --bins
./target/release/krk_daniel --half moves "<White-to-move FEN>"
./target/release/krk_daniel --quarter moves "<White-to-move FEN>"
./target/release/kqk_daniel moves "<White-to-move FEN>"
./target/release/kqk_daniel --half moves "<White-to-move FEN>"
./target/release/kqk_daniel --quarter moves "<White-to-move FEN>"
```

When execution is authorised, measure each method with `audit`; produce a
longest line with `game`, reading one FEN per input line. `graph` exports every
reachable state and edge for an independent check. The only method selectors
are `--half`, `--half-optimized` (the experimental rank/file switch, not part
of the written instructions), and
`--quarter` for KRK. `kqk_daniel` defaults to knight follow; `--half` selects
the queen half-board development method, and `--knight-follow` selects the default
explicitly, and `--quarter` the queen quarter-board development draft. The queen half-board omits the former evade rules
and uses local queen restrictions.

The Python tools require `python-chess`. `tools/krk_pgn.py --half` or `--quarter`
and `tools/kqk_pgn.py` (add `--half` for queen half-board, `--quarter` for queen quarter-board or `--knight-push` for Knight Push) read starting FENs and produce complete PGNs after checking
legal moves and final mate. They reject producer errors, wrong material,
incomplete output and source identities that differ from the checkout.

Verification commands, to run only when authorised:

```text
cargo test --all-targets
python tests/evidence_harness.py
cargo fmt --all -- --check
cargo clippy --all-targets -- -D warnings
python tools/doc_gates.py
./target/release/krk_daniel --half audit
./target/release/krk_daniel --half-optimized audit
./target/release/krk_daniel --quarter audit
./target/release/kqk_daniel audit
./target/release/kqk_daniel --half audit
./target/release/kqk_daniel --quarter audit
./target/release/kqk_daniel --knight-push audit
python tools/live_checks.py
```

The harness runs Rust rule checks and the complete Python test suite, then checks
the complete exported graph for each method through an independent chess
library and replays sample longest lines. It does not add rules to the methods.
`tools/live_checks.py` then runs every current checker on the seven complete
graphs: the document models of Knight Follow, Knight Push, KQK half-board
and both quarter-board methods, written continuations, one-move markers, finishing tables, exit
states, skipped rule conditions, third-occurrence board history, and every
published example game. It needs a clean, committed checkout and writes only
to `target/live/`: each run uses a fresh directory under `target/live/runs/`,
so it can be repeated. `--list` prints the check names that `--only` accepts.

**Release 0.8.0 verification:** the
[release verification record](decisions/release-0.8.0-verification.md) records
143 Rust tests, 142 Python tests, seven complete graph checks,
2,800 sample games and 34 live checks passing for the versioned candidate,
and the build of the [Lean proofs](proof/README.md) with their comparison
against the exported graphs. This development release does
not certify scientific publication readiness.

**Historical release 0.7.0 verification:** the
[release verification record](decisions/release-0.7.0-verification.md) records
141 Rust tests, 131 Python tests, seven complete graph checks,
2,800 sample games and 34 live checks passing for the versioned candidate.

**Historical release 0.6.0 verification:** the
[release verification record](decisions/release-0.6.0-verification.md) pins the
versioned candidate and source `584796f78a4b951f`. All
138 Rust tests, 83 Python tests, seven complete graph checks,
2,800 complete sample games and 33 live checks pass under Linux/WSL.

**Historical release 0.5.0 verification:** the
[release verification record](decisions/release-0.5.0-verification.md) records
checks against the committed candidate, covering all five methods and the
optional KRK half-board optimization. The harness checks every exported
state, permitted White choice and legal Black reply, and replays 400 complete
games per variant. These checks validate the implementation.

The table below records the verified 0.8.0 candidate, runtime source identity
`c2ae5cb5aed561e8`. Maximum is the longest permitted continuation
in White moves; the mean averages each legal starting position's longest game.
The starting halfmove clock is zero. Both KRK methods assume no castling rights.

| Method / variant | Mating / legal starts | Reached states | Maximum White moves | Mean per-start longest line |
| --- | ---: | ---: | ---: | ---: |
| KRK half-board | 175,168 / 175,168 | 242,840 | 37 | 18.143610705 |
| KRK half-board axis-switch experiment | 175,168 / 175,168 | 241,040 | 31 | 16.770574534 |
| KRK quarter-board | 175,168 / 175,168 | 176,672 | 36 | 24.908864633 |
| KQK Knight Follow | 144,508 / 144,508 | 195,172 | 31 | 14.382788496 |
| KQK half-board | 144,508 / 144,508 | 202,508 | 26 | 11.771251419 |
| KQK quarter-board | 144,508 / 144,508 | 279,368 | 30 | 13.694660503 |
| KQK Knight Push | 144,508 / 144,508 | 293,968 | 30 | 13.021673541 |

Release 0.6.0 retains its 47-move KRK half-board core. Release 0.7.0 integrates the already measured
[37-move edge-push refinement](decisions/krk-half-edge-push-2026-11-01.md),
excluding cages of depth two (depth one in the counting of that record, which left out the rook's line). The instructions and controller were adopted with focused integration
checks; fresh complete verification is part of release 0.7.0. Illustrated
examples are updated. Gemini and Grok have now each completed an independent
instruction-first review of all three article methods; the
[version reconciliation and qualifications](decisions/two-independent-reviews-2026-11-19.md)
record the completed milestone. On
2026-11-12 Daniel dropped the optional rank/file switching extension from the
instructions. As an experimental variant it has a 31-move maximum, six fewer
than the current core. See the [KRK half-board switching comparison](decisions/krk-half-switching-comparison.md)
for the means, the 0.6.0 baseline and the experimental combination, and the
[decision record](decisions/krk-half-wording-and-switch-removal-2026-11-12.md).

On 2026-10-27, Knight Follow replaced its former rules K1–K3 with one
maximum quarter cage shrink in phase two. Its separate
[adoption verification](decisions/kqk-knight-max-shrink-adopted-2026-10-27.md)
confirmed a 33-move maximum for that version. The king walk adopted on 2026-11-05
then gave a 32-move maximum and a mean of 14.725 White moves over the longest
game from each start. See the [king walk verification](decisions/kqk-knight-follow-king-walk-2026-11-05.md).
On 2026-11-23 the method adopted one support mating square per corner, two
diagonal steps from it (c6 for corner a8). That revision gave a 31-move maximum and
a mean of 14.048 White moves. See
the [adoption record](decisions/kqk-knight-follow-support-square-2026-11-23.md).
Since 2026-11-24 one rule, 3.4 Follow, moves the queen to a square at knight
distance, whether or not it already stands at knight distance; it replaces
3.4 Restore knight distance and 3.5 Follow, and the king waiting move is 3.5.
No permitted move changes. See the
[adoption record](decisions/kqk-knight-follow-follow-merge-2026-11-24.md).
Since 2026-11-25 Knight Follow begins with a corner mate as phase zero, and
phase two no longer shrinks the cage: it brings the queen to knight distance,
by 2.1 at once or by 2.2 over a rank or file next to that of Black's king. A
block with the queen diagonally next to its corner is not a valid quarter
cage. The maximum stays at 31 White moves and the mean is 14.383. See the
[adoption record](decisions/kqk-knight-follow-establish-knight-distance-2026-11-25.md).

The method documents above contain the current rules and examples. The
[decision records](decisions/) retain scoped adoption checks and earlier
measurements; their stated source identities distinguish historical results
from the current release candidate.

The [implementation guide](docs/implementation.md) explains the APIs, rule
mapping and measurement semantics.
