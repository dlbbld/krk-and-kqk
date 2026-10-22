# krk-and-kqk

Five mating-method instruction documents, with example implementations in Rust.
The KQK half-board method is a development baseline. The
[KQK quarter-board method](docs/methods/kqk-quarter-board-method.md) now has
[a complete controller and verification](decisions/kqk-quarter-complete.md).
The playing instructions define each method. Each implementation returns
**every move those instructions allow**.

**Publication readiness: NOT READY FOR FURTHER PUBLICATION.** Development and
instruction refinement continue. Releases are development releases, not yet
certified for learners. [Project DNA](PROJECT_DNA.md) records the standing
direction; the [publication gate](publication-readiness.md) requires two
independent AI reviews, human practice, simplification and an authorship-ready paper.

Planned improvements are tracked in the [development task list](TASKS.md).
The [instruction-only first test](docs/instruction-litmus-test.md) prepares
separate AI implementation and measurement requests for all five methods.

Current release: [0.3.0 â€” Method refinements](CHANGELOG.md#030--method-refinements--2026-10-14), a development release.

| Method | Playing instructions | Implementation |
| --- | --- | --- |
| KRK half-board | [Half-board method](docs/methods/krk-half-board-method.md) | [half.rs](src/krk/half.rs) |
| KRK quarter-board | [Quarter-board method](docs/methods/krk-quarter-board-method.md) | [quarter.rs](src/krk/quarter.rs) |
| KQK knight approach | [Knight approach method](docs/methods/kqk-knight-approach-method.md) | [knight_approach.rs](src/kqk/knight_approach.rs) |
| KQK half-board (development) | [Queen half-board](docs/methods/kqk-half-board-method.md) | [half.rs](src/kqk/half.rs) |
| KQK quarter-board | [Queen quarter-board](docs/methods/kqk-quarter-board-method.md) | [quarter.rs](src/kqk/quarter.rs) |

The [queen half-board instructions](docs/methods/kqk-half-board-method.md)
now use local queen restrictions and an explicit corner finish in phase zero,
including the case where our king blocks the initial queen shift. B1 excludes
corner-knight destinations before cage selection and always proceeds to phase
two; phase zero is used only at startup. FR4/FF4 avoid checking posts
at knight distance from a corner. These replace the earlier
[general corner condition](decisions/kqk-half-corner-condition.md).
The [complete verification](decisions/kqk-half-local-corner-finish.md) finds
mate from every legal start, maximum 47 White moves, with the other three
methods' graphs unchanged. FR3/FF3 remain removed. The
[implementation verification](decisions/kqk-half-implementation.md) also checks
that extracting shared geometry left the existing methods' graphs unchanged.

Source comments identify the relevant rules, explain state and clarify technical
invariants. The method documents contain the instructions, explanations and
examples. Development history is kept in Git and the decision records.

The library separates the playing rules from chess legality and measurement:

```text
src/krk/half.rs                 half-board rules and remembered axis/Q1/Q2 sequence
src/krk/quarter.rs              quarter-board rules, mating allowance and cage restoration
src/kqk/knight_approach.rs      knight approach phases and remembered progress
src/kqk/half.rs                 independent queen half-board rules and held axis
src/kqk/geometry.rs             shared queen rectangle and confinement mechanics
src/board.rs                    coordinates, line-cage geometry, frames and FEN
src/core.rs                     KRK legal moves and corner transformations
src/kqk/position.rs             independent KQK attacks and legal moves
src/bin/support/measurement.rs  all-choice graph and longest-line calculation
src/bin/support/cli.rs          commands for the four implemented methods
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
```

When execution is authorised, measure each method with `audit`; produce a
longest line with `game`, reading one FEN per input line. `graph` exports every
reachable state and edge for an independent check. The only method selectors
are `--half`, `--half-optimized` (the optional FR0/FF0 extension), and
`--quarter` for KRK. `kqk_daniel` defaults to knight approach; `--half` selects
the queen half-board development method, and `--knight-approach` selects the default
explicitly (`--cage-knight` remains an alias), and `--quarter` the queen quarter-board development draft. The queen half-board omits FR3/FF3
and uses local queen restrictions and an explicit phase-zero corner finish.

The Python tools require `python-chess`. `tools/krk_pgn.py --half` or `--quarter`
and `tools/kqk_pgn.py` (add `--half` for queen half-board) read starting FENs and produce complete PGNs after checking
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
```

The harness runs Rust rule checks and Python rejection controls, then checks
the complete exported graph for each method through an independent chess
library and replays sample longest lines. It does not add rules to the methods.

**Release 0.3.0 verification (2026-10-14):** its three methods mate from every
legal starting position under every permitted White choice and Black reply.
The [release 0.3.0 verification](decisions/release-0.3.0-verification.md) records
the complete harness, independent graph checks and 1,600 complete game replays
for this release; each adoption below also has its own verification report.

| Method | Mating / legal starts | Longest White moves |
| --- | --- | --- |
| KRK half-board | 175,168 / 175,168 | 47 |
| Half-board with [optional optimization](decisions/krk-half-optional-optimization.md) | 175,168 / 175,168 | 31 |
| KRK quarter-board | 175,168 / 175,168 | 36 |
| [KQK knight approach](decisions/kqk-knight-adjacent-finish-adoption.md) | 144,508 / 144,508 | 32 |

The quarter-board method's C2 permits any guarded cage, without comparing
areas. Q1â€“Q3 and C1/B1 share a complete mating task of at most three White
moves; its allowance decreases until mate. R1 chooses the smallest cage
without crossing Black's rank or file. The
[current verification](decisions/krk-quarter-r5-adoption.md) confirms
every permitted choice and reply still mates, with a maximum of 36 White moves.
R5 now uses a guarded orthogonal king step without comparing shrink-target
distances; every permitted move is unchanged.

KQK's phase-zero corner-opposition Z1 plays mate in one. Ordinary phases do
not search for earlier mates. Phase two uses only queen moves and completes
within three White moves: K1 reaches knight distance, K2 places a queen wall
next to Black, and K3 creates the final cage. No cage-area comparison is
required. The preparation was adopted on 2026-10-12. The finish now takes our
king to one support mating square, followed by the queen moving to one fixed
mating square. The [fixed-square verification](decisions/kqk-fixed-finish.md)
checks all permitted continuations: every legal start mates, with maximum
33 White moves.

[Implementation guide](docs/implementation.md) explains the APIs, rule mapping,
measurement semantics and the T1 approach.
