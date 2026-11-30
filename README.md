# King and rook or king and queen against a lone king

This repository gives three step-by-step mating procedures for human play. The written instructions specify every permitted White move, including what to do after Black replies. A Rust reference implementation, exhaustive checks and Lean proofs accompany the [research paper (PDF)](output/pdf/paper-draft.pdf).

**Author’s foreword**

I began with familiar ideas for mating with king and rook or king and queen. I wanted to work out the details far enough that a player could choose a move even when the usual plan could not be carried out immediately. I also wanted a mathematical foundation for those instructions: a proof that every choice they allow leads to mate against every legal defence.

| Method | Playing instructions | Learn with diagrams | Longest game |
| --- | --- | --- | ---: |
| KRK half-board | [Rules](docs/methods/krk-half-board-method.md) | [Method book](docs/methods/illustrated/krk-half-board-method-book.html) · [Illustrated games](docs/methods/illustrated/krk-half-board.md) | 37 White moves |
| KRK quarter-board | [Rules](docs/methods/krk-quarter-board-method.md) | [Method book](docs/methods/illustrated/krk-quarter-board-method-book.html) · [Illustrated games](docs/methods/illustrated/krk-quarter-board.md) | 36 White moves |
| KQK Knight Follow | [Rules](docs/methods/kqk-knight-follow-method.md) | [Method book](docs/methods/illustrated/kqk-knight-follow-method-book.html) · [Illustrated games](docs/methods/illustrated/kqk-knight-follow.md) | 31 White moves |

To read a method book, download its HTML file and open it in a browser. For print, each method has a self-contained appendix in the paper. The [companions](docs/methods/illustrated/README.md) also provide printable games and [annotated PGNs](docs/methods/examples/).

The bounds cover every legal White-to-move placement with the stated material, no castling rights and a zero half-move clock. Across 175,168 rook starts and 144,508 queen starts, every permitted White choice against every legal Black reply leads to checkmate. The proofs also exclude a third occurrence of a position. See the [verification methodology](docs/verification-methodology.md), [Lean theorems and build instructions](proof/README.md) and [research records](decisions/README.md).

**Project status.** The manuscript is a development draft. The latest tagged development release is [0.8.0](https://github.com/dlbbld/krk-and-kqk/releases/tag/0.8.0). The [publication status](publication-readiness.md) records review coverage of the exact candidate.

## Try a position

Build the command-line programs with Rust and Cargo. For example, compare the two rook methods on the same board:

```sh
cargo build --release --bins
./target/release/krk_daniel --half moves "k7/8/1K6/8/8/8/8/2R5 w - - 0 1"
./target/release/krk_daniel --quarter moves "k7/8/1K6/8/8/8/8/2R5 w - - 0 1"
```

Use `kqk_daniel --knight-follow moves` with a queen position. The `moves` command returns the permitted moves and rule labels. The `game` command reads starting FENs from standard input and produces a longest line. The [implementation guide](docs/implementation.md) describes the controllers and their remembered state.

## Reproduce the checks

Run from the repository root with Rust, Python and `python-chess` installed. The evidence harness builds the binaries, exercises the checkers and replays every exported graph. The live checks compare rule choices, continuations, endings and board histories against the written requirements. Run those checks in a clean committed checkout.

```sh
cargo fmt --all -- --check
cargo check --all-targets
cargo clippy --all-targets -- -D warnings
cargo test --all-targets
python tests/evidence_harness.py
python tools/doc_gates.py
./target/release/krk_daniel --half audit
./target/release/krk_daniel --quarter audit
./target/release/kqk_daniel --knight-follow audit
python tools/live_checks.py
```

Release verification also audits the retained variant with `krk_daniel --half-optimized audit`. The [0.8.0 verification record](decisions/release-0.8.0-verification.md) gives the results for that release. The [paper sources](paper/README.md) include instructions for rebuilding the PDF.

## Development records

The [research record index](decisions/README.md) separates evidence for the paper from earlier experiments and editorial work. See the [changelog](CHANGELOG.md) for releases and the [active tasks](TASKS.md) for remaining work.

Three further queen methods, KQK half-board, KQK quarter-board and KQK Knight Push, were developed here without a publication claim. They were frozen on 2026-11-15 and removed on 2026-11-30, so that the repository covers the methods of the paper. Their last complete version is [release 0.8.0](https://github.com/dlbbld/krk-and-kqk/tree/0.8.0), with their instructions, programs, tests, companions and research records; `FROZEN.md` there describes their state. None of the removed files changed between that release and commit `f25e5488`, the last one before the removal.
