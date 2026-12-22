# KBBK Central Pair with the direct corner finish, 21 December 2026

**Earlier version.** The [cage method](kbbk-cages-2026-12-22.md) supersedes this version.

Daniel found **28.Bd7** in the [previous longest game](https://github.com/dlbbld/krk-and-kqk/blob/a6ae0ecec36bd6b42ac79fe68dc4781ec1707eb4/docs/methods/examples/kbbk/longest.pgn).
He approved replacing the slide in phase five with a finish in the nearer
corner and keeping phases one to four unchanged. The [playing instructions](https://github.com/dlbbld/krk-and-kqk/blob/fb62193ca7b26b1171eca79ea51bf0f1a720d0e0/docs/methods/kbbk-central-pair-method.md)
give the full procedure. KBBK remains a separate development method.

## Two defences from one position

Start with White to move in `8/8/8/8/8/8/8/K1k1B2B w - - 0 1`.

- In the [31-move game](https://github.com/dlbbld/krk-and-kqk/blob/fb62193ca7b26b1171eca79ea51bf0f1a720d0e0/docs/methods/examples/kbbk/direct.pgn), Black
  plays 17...Ka6. After 26...Kc8, White has Ka6, Bb6 and Bc6. Playing
  Bd7+ immediately would allow ...Kxd7. The move 27.Ba5 forces ...Kb8.
  The continuation 28.Bd7 Ka8 29.Bb4 Kb8 30.Bd6+ Ka8 31.Bc6# saves 19
  White moves against the same defence. Every Black reply from 27.Ba5
  is forced.
- In the [38-move game](https://github.com/dlbbld/krk-and-kqk/blob/fb62193ca7b26b1171eca79ea51bf0f1a720d0e0/docs/methods/examples/kbbk/longest.pgn),
  Black chooses 17...Ka7. At move 31 our king crosses behind the pair.
  The last five White moves mirror the finish of the first game.

## Verification

The [adopted run](evidence/kbbk-direct-finish-2026-12-21/audit.tsv) and
the [previous run](evidence/kbbk-single-step-2026-12-21/adopted.tsv) use
the same domain. Count labelled positions with White to move, a fresh
halfmove clock and no prior occurrences. Both players prolong play within
the permitted choices. The mean gives each winning start equal weight.

| Quantity | Previous slide | Direct finish |
| --- | ---: | ---: |
| Winning starts | 2,503,608 | 2,503,608 |
| Drawn starts excluded | 520 | 520 |
| Maximum White moves to mate | 50 | 38 |
| Mean of per-start maxima | 37.345556 | 25.318155 |
| Sum of per-start maxima | 93,498,632 | 63,386,736 |

The [domain test](https://github.com/dlbbld/krk-and-kqk/blob/fb62193ca7b26b1171eca79ea51bf0f1a720d0e0/kbbk/tests/domain.rs) checks move generation and
solves unrestricted positions backwards from mate. The [audit](../kbbk/src/audit.rs)
checked 3,631,824 permitted White moves and 16,057,696 Black replies at
distinct states. It verifies legality, continuation, the absence of
captures, stalemate and the corner trap, and mate at every terminal.
It rejects cycles and checks for a possible third occurrence with the
same side to move, including across phase boundaries. The [repetition
argument](kbbk-single-step-2026-12-21.md#scope-and-repetition) is unchanged.

The [controller test](https://github.com/dlbbld/krk-and-kqk/blob/fb62193ca7b26b1171eca79ea51bf0f1a720d0e0/kbbk/tests/controller.rs) follows all legal
replies from each of the ten possible phase-five entries in the phase-four
board picture. Each row groups the two possible Black files. The counts
include any king walk, both bishop moves in 5.6 and the final 5.7 if needed.

| Bishops | Our king | Black king | White moves remaining |
| --- | --- | --- | ---: |
| b6, c6 | d6 | b8 or c8 | 7–8 |
| c6, d6 | e6 | c8 or d8 | 8–9 |
| d6, e6 | f6 | d8 or e8 | 6–7 |
| e6, f6 | g6 | e8 or f8 | 5–6 |
| f6, g6 | h6 | f8 or g8 | 4–5 |

The [CLI test](https://github.com/dlbbld/krk-and-kqk/blob/fb62193ca7b26b1171eca79ea51bf0f1a720d0e0/kbbk/tests/cli.rs) checks Daniel's continuation.
The [example checker](https://github.com/dlbbld/krk-and-kqk/blob/fb62193ca7b26b1171eca79ea51bf0f1a720d0e0/tools/checks/kbbk_examples.py) replays every
ply of that game against the controller and uses python-chess to check
the six scores. They cover all 24 rules and both ways of giving mate.
The training engine passed the same six exercises with the bishops in
each colour.

## Reproduction

The measured source commit is `52cb41f969ea45ab07e4d7029c0a121130ab2ab4`.
A clean rebuild from the committed files and the working build gave
identical audit rows and the runtime source identity `9eb5f7e0756213e7`.
The [Python validator](../tools/kbbk_validate.py) computed the identity
from each source tree and replayed a longest game to mate on ply 75.
The run used Rust and Cargo 1.97.1, Python 3.12.14 and chess 1.11.2.

| File, LF bytes | SHA-256 |
| --- | --- |
| `kbbk/src/controller.rs` | `e370cede3f599fb544c90f6ebdb4e270e4fd7472d6001a8d5116c9264586da28` |
| `kbbk/src/audit.rs` | `fa4d45eadcf3cd6d1748398759049f518d62d66e98fb85c358871f9b304e1678` |
| `kbbk/tests/controller.rs` | `ed1c0b99373437fbf956a891a06a5c682fc206b33b627d4fefc2cffc83d2bd78` |
| `tools/kbbk_validate.py` | `3f7aaf024281a68f599c740556d16028fb9803fdc23d1e225c5bf37c149edef1` |

To repeat the measurement, extract the retained source into an empty
directory and run the following commands. On Windows the executable ends
in `.exe`.

```sh
mkdir -p kbbk/target/reproduce-direct
git archive 52cb41f969ea45ab07e4d7029c0a121130ab2ab4 kbbk tools/kbbk_validate.py | tar -x -C kbbk/target/reproduce-direct
cd kbbk/target/reproduce-direct
cargo build --locked --release --manifest-path kbbk/Cargo.toml
cargo test --locked --release --manifest-path kbbk/Cargo.toml -- --include-ignored
kbbk/target/release/kbbk_daniel audit
python tools/kbbk_validate.py
```

Use the [example and engine checks](https://github.com/dlbbld/krk-and-kqk/blob/fb62193ca7b26b1171eca79ea51bf0f1a720d0e0/kbbk/README.md#verify-and-replay)
from the checkout containing the six updated games.
