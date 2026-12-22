# KBBK long diagonals, 22 December 2026

Daniel adopted the [long-diagonal opening](https://github.com/dlbbld/krk-and-kqk/blob/cb0301a75a81674bc3e3233e9746b72e85389192/docs/methods/kbbk-central-pair-method.md#phase-one-control-and-occupy-the-centre)
after examining the [previous longest game](https://github.com/dlbbld/krk-and-kqk/blob/bf928265643a64046dea3d885ffc5fd8fc5f1db5/docs/methods/examples/kbbk/longest.pgn).
The change covers phase one. Phases two to four retain the
[cages and corner finishes](kbbk-cages-2026-12-22.md). KBBK remains a
standalone development method.

## The choice of entry square

With Ka1, Bc2 and Bh2 against Ke3, the old opening moved the king off
a1. A king in a corner leaves the route to the centre clear. In
[Daniel's position](https://github.com/dlbbld/krk-and-kqk/blob/cb0301a75a81674bc3e3233e9746b72e85389192/docs/methods/examples/kbbk/diagonals.pgn) the new
opening starts **1.Be5**. Against **1...Kf3** the bishop on c2 aims for
d5 by **2.Bb3**. If **2...Ke4**, **3.Bh8** saves the other bishop.
All five replies allow Bd5. The [controller tests](https://github.com/dlbbld/krk-and-kqk/blob/cb0301a75a81674bc3e3233e9746b72e85389192/kbbk/tests/controller.rs)
count 255 paths to the first cage. Of these, 95 take three White moves,
29 take four and 131 take five. The longest complete game from this
position now takes 28 White moves.

The opening allows either safe entry and either safe target placement.
When a bishop needs saving, prefer to keep it on its long diagonal.
In the [b2 example](https://github.com/dlbbld/krk-and-kqk/blob/cb0301a75a81674bc3e3233e9746b72e85389192/docs/methods/examples/kbbk/save.pgn), doing so
would lose a bishop or stalemate Black. When preparing an entry, aim
at an empty central square first. If Black occupies the centre and the
other bishop already holds its diagonal, the remaining central entry
can qualify even when guarded. If both bishops are already on their
diagonals and no target or rescue works, try a
[central check](https://github.com/dlbbld/krk-and-kqk/blob/cb0301a75a81674bc3e3233e9746b72e85389192/docs/methods/examples/kbbk/check.pgn).

## All winning starts

White has a king and two opposite-coloured bishops against a lone king,
with White to move, a fresh halfmove clock and no previous occurrences.
The [domain test](https://github.com/dlbbld/krk-and-kqk/blob/cb0301a75a81674bc3e3233e9746b72e85389192/kbbk/tests/domain.rs) independently solves the
material class by working back from mate. For each winning start, the
[graph check](https://github.com/dlbbld/krk-and-kqk/blob/cb0301a75a81674bc3e3233e9746b72e85389192/kbbk/src/audit.rs) takes the maximum over every permitted
White move and every legal Black reply. Every White move costs one,
including each step within a manoeuvre. Each board orientation counts
separately. The mean gives each winning start equal weight.

| Measure | [Previous opening](evidence/kbbk-cages-2026-12-22/audit.tsv) | [Long diagonals](evidence/kbbk-long-diagonals-2026-12-22/audit.tsv) |
| --- | ---: | ---: |
| Winning starts | 2,503,608 | 2,503,608 |
| Drawn starts excluded | 520 | 520 |
| Maximum White moves | 33 | **32** |
| Mean of per-start maxima | 24.709712 | 24.723522 |
| Sum of per-start maxima | 61,863,432 | 61,898,008 |

The maximum falls by one move and the mean rises slightly. A
[32-move game](https://github.com/dlbbld/krk-and-kqk/blob/cb0301a75a81674bc3e3233e9746b72e85389192/docs/methods/examples/kbbk/longest.pgn) starts at
`8/8/8/8/8/4k3/4B3/K3B3 w - - 0 1`. It reaches the same position
after 9...Kc1 as Daniel's game after 5...Kc1.

The graph contains 4,047,400 permitted White moves and 17,509,560 Black
replies counted from distinct states. The check requires legal moves,
rejects immediate captures, drawn traps, stalemates and cycles, checks
repetitions across the transition to the fixed sequences, and requires
every line to end in mate. The 976 continuation states and the move
counts for each rule in phases two through four match the earlier run.

The [example checker](https://github.com/dlbbld/krk-and-kqk/blob/cb0301a75a81674bc3e3233e9746b72e85389192/tools/checks/kbbk_examples.py) covers all 26
rules and 38 move labels in [ten games](https://github.com/dlbbld/krk-and-kqk/blob/cb0301a75a81674bc3e3233e9746b72e85389192/docs/methods/examples/README.md#kbbk-central-pair-development).
It replays the games with both colours in the trainer. Three use Jerry's
demonstration moves. The remaining seven follow longest continuations.

## Reproduction

The measured source commit is `f8e4596414f4ef7a285c31002a360149176b8b4c`.
A clean archive and the working build both reported runtime source
identity `671c690e29676f06` and produced identical audit rows. The
archive passed all 27 controller, command and board tests including
both exhaustive checks, plus five trainer tests. Python replayed the
longest game to checkmate on ply 63 in both builds. Versions used were
Rust and Cargo 1.97.1, Python 3.12.14 and chess 1.11.2.

| File, LF bytes | SHA-256 |
| --- | --- |
| `kbbk/src/controller.rs` | `02360d0d88ec7e5e3905729af8a6b1d6faf9e157dd88e1f9426d00ed53964f87` |
| `kbbk/src/audit.rs` | `8128ffb58fc756150fd9cd7a3eae9289bbe7f825d0708b01f8cd0f25cb776bca` |
| `kbbk/tests/controller.rs` | `f36c6f3d89031ef1884fa0747718183965e94a99e69729a243e83a21a06cde04` |
| `kbbk/tests/domain.rs` | `ef02b0965af2248f90354bd761481c0222fedb6282dcb1141bc9f0877bd3ba04` |
| `tools/kbbk_validate.py` | `3f7aaf024281a68f599c740556d16028fb9803fdc23d1e225c5bf37c149edef1` |

From the repository root, extract the source into an empty directory.
On Windows the executable names end in `.exe`.

```sh
mkdir -p kbbk/target/reproduce-long-diagonals
git -c core.autocrlf=false archive f8e4596414f4ef7a285c31002a360149176b8b4c kbbk uci/kbbk tools/kbbk_validate.py | tar -x -C kbbk/target/reproduce-long-diagonals
cd kbbk/target/reproduce-long-diagonals
cargo build --locked --release --manifest-path kbbk/Cargo.toml
cargo test --locked --release --manifest-path kbbk/Cargo.toml -- --include-ignored
cargo test --locked --release --manifest-path uci/kbbk/Cargo.toml
kbbk/target/release/kbbk_daniel audit
python tools/kbbk_validate.py
```

Run the [example and trainer checks](https://github.com/dlbbld/krk-and-kqk/blob/cb0301a75a81674bc3e3233e9746b72e85389192/kbbk/README.md#verify-and-replay)
from the checkout containing the ten annotated games and their instructions.
