# krk-and-kqk

Three human-executable mating methods, with example implementations in Rust.
The playing instructions define each method. Each implementation returns
**every move those instructions allow**.

| Method | Playing instructions | Implementation |
| --- | --- | --- |
| KRK half-board | [Half-board method](docs/krk-half-board-method.md) | [half.rs](src/half.rs) |
| KRK quarter-board | [Quarter-board method](docs/krk-quarter-board-method.md) | [quarter.rs](src/quarter.rs) |
| KQK cage method | [Queen method](docs/kqk-cage-knight-method.md) | [kqk.rs](src/kqk.rs) |

Source comments identify the relevant rules, explain state and clarify technical
invariants. The method documents contain the instructions, explanations and
examples. Development history is kept in Git and the review records.

The library separates the playing rules from chess legality and measurement:

```text
src/half.rs                    half-board rules and remembered axis/Q1 sequence
src/quarter.rs                 quarter-board rules, Quick task and R2 manoeuvre
src/kqk.rs                     queen cage and king-march rules
src/board.rs                   square coordinates and three-piece FEN
src/core.rs                    KRK legal moves and board transformations
src/kqk/position.rs             independent KQK attacks and legal moves
src/bin/support/measurement.rs all-choice graph and longest-line calculation
src/bin/support/cli.rs         commands for the three methods
src/bin/*_daniel.rs             small executable entry points
src/bin/krk_multi.rs            entry point for either KRK method
```

Rust uses `src/bin` for **executable source files**. Built executables are written
to `target/release`. The KQK method itself is in the library's `src/kqk.rs`.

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
```

When execution is authorised, measure each method with `audit`; produce a
longest line with `game`, reading one FEN per input line. `graph` exports every
reachable state and edge for an independent check. The only method selectors
are `--half` and `--quarter`; KQK has its own executable. There are no alternative
policy settings or method controls.

The Python tools require `python-chess`. `tools/krk_pgn.py --half` or `--quarter`
and `tools/kqk_pgn.py` read starting FENs and produce complete PGNs after checking
legal moves and final mate. They reject producer errors, wrong material,
incomplete output and source identities that differ from the checkout.

Verification commands, to run only when authorised:

```text
cargo test --all-targets
python tests/evidence_harness.py
```

The harness runs Rust rule checks and Python rejection controls, then checks
the complete exported graph for each method through an independent chess
library and replays sample longest lines. It does not add rules to the methods.

**Current verification status (2026-10-05):** the full harness passes all 37
Rust tests and 11 Python tests. Independent graph checks verify mate from every
legal start for all three methods, counting every permitted White choice and
every legal Black reply. Maximum longest lines are 47 White moves for half-board,
33 for quarter-board and 33 for KQK. See the
[review06 response and verification](review/review06-response.md).

Two KQK instruction corrections were applied provisionally under the request
to fix failures for the moment: C2 crossing must shrink the cage, and the
corner knight-post ban applies only with Black on the corner. The playing
instructions and implementation agree on these corrections. F1's existing
nearest-legal-step interpretation is now explicit in the instructions.

The [three-method verification record of 2026-10-04](review/provisional-verification.md)
includes complete checks for half-board and KQK, with longest lines of 47
and 33 White moves, and the native Windows test limitation.

[Implementation guide](docs/implementation.md) explains the APIs, rule mapping,
measurement semantics and the F1 approach.
