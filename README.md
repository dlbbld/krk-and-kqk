# Checkmating a lone king

This branch develops [KRK King-Pursuit](docs/methods/krk-king-pursuit-method.md), a rook-and-king study based on a worked example by Jesús de la Villa.

It also develops [KBBK Central Pair](docs/methods/kbbk-central-pair-method.md)
for a king and two bishops on opposite colours. Its [standalone program](kbbk/README.md)
checks every winning White start and lets you try different defences.
The [development run](decisions/kbbk-six-square-entry-2026-12-22.md) found a
maximum of [32 White moves](docs/methods/examples/kbbk/longest.pgn).
The bishops can sometimes [hold six squares immediately](docs/methods/examples/kbbk/six.pgn).
When White's king starts in a corner, it stays there until the bishops
form the pair or give mate. Some other starts still require king moves
under the draft rules and fail the [bishop-only setup check](kbbk/README.md#check-the-bishop-only-objective).

## The three article methods

This repository gives three step-by-step methods for two familiar chess endgames. Two use a king and rook against a lone king (KRK), and one uses a king and queen (KQK). Exhaustive computer checks and [formal proofs in Lean](proof/README.md) establish that, from the stated starting positions, every choice the instructions allow leads to mate against every legal defence.

Gemini and Grok independently reviewed the written instructions for playability and consistency. Each derived all three methods from the instructions alone. In every position the methods could reach, both reviewers' implementations agreed with the reference on which moves were allowed and how to continue after Black's reply.

The [reader documentation](docs/README.md) brings together the playing instructions, illustrated HTML and PDF books, and replayable games for all three methods. The [paper](paper/paper.pdf) describes the methods and how they were verified.

The software is licensed under GPL-3.0-only and the written material under CC BY 4.0. See the [licence notice](LICENSE).

[Release 1.1.0](CHANGELOG.md#110--random-winning-play-in-five-chess-endgames--2026-12-18) adds the study below. The paper and three method books retain their [1.0.0 edition](https://github.com/dlbbld/krk-and-kqk/releases/tag/1.0.0), which passed the [publication gate](publication-readiness.md) on 8 December 2026.

## Random winning play

[How long does random winning play take to give mate?](decisions/random-measure.md) compares five endgames including two bishops on opposite colours and two rooks. From the same mate-in-seven position with two rooks, the expected wait is about 6,108 White moves if White keeps both rooks and 27.7 billion if White allows a rook capture. The study gives the starting positions, [reachable checkmates](decisions/random-measure.md#reachable-checkmate-positions), certified bounds and [reproduction commands](decisions/random-measure.md#reproduce-the-results).

## Verify the methods

Run these commands from the repository root on Linux or macOS with Rust,
Python, `pytest` and `python-chess` installed. The [recorded run](decisions/whole-method-verification-1.0.0-2026-12-08.md)
lists the tool versions, source identity and results.

```sh
cargo fmt --all -- --check
cargo test --all-targets
cargo clippy --all-targets -- -D warnings
cargo build --release --bins
python3 -m pytest -q tests
python3 tests/evidence_harness.py
python3 tools/live_checks.py
python3 tools/doc_gates.py
python3 tools/glossary_gate.py
python3 tools/checks/method_surface_check.py --binary-dir target/release
target/release/krk_daniel build-id
target/release/krk_daniel --half audit
target/release/krk_daniel --quarter audit
target/release/kqk_daniel --knight-follow audit
```

The recorded 1.0.0 run used source identity `dfb8de021c2f3b69`.
The expected identity for the current build is `2b2bd6b323ab1fee`.
The [proof guide](proof/README.md) gives the Lean 4.36.0 build and comparison commands.
