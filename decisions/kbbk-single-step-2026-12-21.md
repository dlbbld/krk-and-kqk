# KBBK Central Pair with single-step advances, 21 December 2026

**Earlier version.** The [direct corner finish](kbbk-direct-finish-2026-12-21.md) supersedes the slide described here.

Daniel adopted the simplified [playing instructions](https://github.com/dlbbld/krk-and-kqk/blob/a6ae0ecec36bd6b42ac79fe68dc4781ec1707eb4/docs/methods/kbbk-central-pair-method.md)
for development. The two bishops use the same direction rule on each advance.
The king changes sides once for either corner start in phase three. The
slide stops when our king reaches b6 and the two checks follow immediately.

## Results

| White to move, fresh clock and no previous occurrences | [Earlier method](kbbk-central-pair-2026-12-21.md) | [Adopted controller](evidence/kbbk-single-step-2026-12-21/adopted.tsv) |
| --- | ---: | ---: |
| Winning starts | 2,503,608 | 2,503,608 |
| Maximum White moves to mate | 47 | 50 |
| Starts with a 50-move line | 0 | 128 |
| Mean of the per-start maxima | 34.091299 | 37.345556 |

The [longest example](https://github.com/dlbbld/krk-and-kqk/blob/a6ae0ecec36bd6b42ac79fe68dc4781ec1707eb4/docs/methods/examples/kbbk/longest.pgn) starts at
`8/8/8/8/8/8/8/K1k1B2B w - - 0 1` and ends on ply 99. Both sides prolong
the game within the procedure. The maximum counts every permitted White
choice, including ties, and every legal Black reply. A faster mate may
be available outside the procedure.

## Scope and repetition

The [board test](../kbbk/tests/domain.rs) computes unrestricted winning
distances backwards from checkmates. It verifies the legal moves, 520
drawn starting positions and 2,503,608 winning starts. Each labelled board
counts once, so rotations and reflections are included. There is no table
input to the [controller](https://github.com/dlbbld/krk-and-kqk/blob/a6ae0ecec36bd6b42ac79fe68dc4781ec1707eb4/kbbk/src/controller.rs).

The [exhaustive audit](../kbbk/src/audit.rs) checks the same winning
domain. It rejects missing moves, illegal moves, captures of a bishop,
stalemate, the corner trap, cycles and continuations exceeding 50 moves.
A terminal move must give mate. The corner trap is checked as an assertion.
The controller uses only the three setup restrictions in the instructions.

A fully assembled position can now recur during the finish. For instance,
with White Kf4, Be4, Be5 and Black Ke7, the line 1.Bd4 Ke6 2.Be5 Ke7
returns to the original board. Rule 4.4 continues with Bd5. Restarting the
procedure on that board would lose the information that the first bishop
has already moved.

The audit compares placements separately for each side to move. The
memoryless setup excludes a recurrence by acyclicity. In phases three to
five the checker follows every continuation and counts visits to each
White board, ignoring the internal state for placement equality. It
rejects any third visit. A second is allowed only when that board would
enter phase three directly from a fresh start, so it cannot have occurred
in either setup phase. Black boards never recur during the finish. Every
legal Black reply is included, covering claims by announcing an intended
move.

## Comparing the experiment and the adopted implementation

The [trial](evidence/kbbk-single-step-2026-12-21/audit.tsv) used base
`9e3d9f741358e716ecd0681ed8251b469f1b6277` and the retained
[patch](evidence/kbbk-single-step-2026-12-21/experiment.patch).
Its runtime source identity is `2d7e7edde429ae3b`. The adopted runtime
is at commit `a45475ea8a39021e27dca8ef56794940cd8c2e9f`, with identity
`cf3aa160c00cebc3`. It stores at most one pending move and tests the
up-right destination for occupancy directly.

The [reconstruction checker](../tools/checks/kbbk_single_step.py)
verifies the patch SHA-256 on LF bytes and builds each version separately
in a temporary directory. It requires the original trial output and both
source identities. The [move comparison](../tools/checks/kbbk_single_step_compare.rs)
uses the identical board module and follows the two controllers in parallel.
All **3,631,960 White choices** agreed on the move and rule label.
The comparison followed **16,057,904 Black replies**. The two full audit
outputs agreed apart from the source identity. The working build produced
the same audit as the adopted commit. The [Python replay](../tools/kbbk_validate.py)
independently computed each source identity and checked a longest game for
each build.

Run the following commands from a checkout of
`a6ae0ecec36bd6b42ac79fe68dc4781ec1707eb4` with the two earlier commits
available and Git, Rust, Python and python-chess installed.

```sh
python tools/checks/kbbk_single_step.py
cargo test --locked --release --manifest-path kbbk/Cargo.toml -- --include-ignored
cargo build --locked --release --manifest-path kbbk/Cargo.toml
cargo build --locked --release --manifest-path uci/kbbk/Cargo.toml
python tools/checks/kbbk_examples.py --engine uci/kbbk/target/release/kbbk_uci
```

On Windows add `.exe` to the engine path. The five annotated games
cover all 20 rules, both possible orders of the final checks and a line
attaining the maximum. The engine check plays each start with the
attacker in both colours.
