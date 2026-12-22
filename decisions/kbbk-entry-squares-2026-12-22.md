# KBBK entry squares, 22 December 2026

Daniel adopted a new preference in [rule 1.6](https://github.com/dlbbld/krk-and-kqk/blob/f2e8bbfef443e06511fc736045cfb930a6306d0b/docs/methods/kbbk-central-pair-method.md#phase-one-control-and-occupy-the-centre)
after examining the [previous longest game](https://github.com/dlbbld/krk-and-kqk/blob/02827c5c188c0dcccbfb34831ea0c5c19637bdf7/docs/methods/examples/kbbk/longest.pgn).
This change affects how to prepare a bishop move onto a long diagonal.
All other rules of the development method stay in force.

## Choosing an entry

With neither bishop in the centre, first look for an entry square at
least three king steps from Black. Within this group prefer a central
square. If the group is empty or a bishop already occupies the centre,
use the [previous order](kbbk-long-diagonals-2026-12-22.md). The distance
in king steps applies to the entry square. The final comparison by files
plus ranks still applies to the bishop's landing square.

From three steps away Black cannot guard the entry in one move. The
player still checks both bishops and stalemate on the next turn.
Rule 1.4 offers every safe immediate entry before rule 1.6 applies.

In [Daniel's game](https://github.com/dlbbld/krk-and-kqk/blob/f2e8bbfef443e06511fc736045cfb930a6306d0b/docs/methods/examples/kbbk/ba6.pgn) White has Ka1,
Be1 and Be2 against Ke3. After 1.Bc4 Black could guard d5 with 1...Kd4.
Daniel's **1.Ba6** aims at b7 and all four replies allow **2.Bb7**.
After **1...Kd4 2.Bb7 Kd3**, **3.Bh4** aims directly at f6. All seven
replies allow **4.Bf6**. The [controller tests](https://github.com/dlbbld/krk-and-kqk/blob/f2e8bbfef443e06511fc736045cfb930a6306d0b/kbbk/tests/controller.rs)
follow every choice from the starting position until the first cage.
They count 8,834 paths of five White moves and 5,867 of six, with the
king on a1 throughout. The longest complete game falls from 32 to 29.

In the [other opening](https://github.com/dlbbld/krk-and-kqk/blob/f2e8bbfef443e06511fc736045cfb930a6306d0b/docs/methods/examples/kbbk/diagonals.pgn)
**1.Be5 Kf3** puts a bishop in the centre. White still plays **2.Bb3**,
aiming at d5 two steps from f3. The longest game remains 28 moves.
Some games take longer. From [Jerry's start](https://github.com/dlbbld/krk-and-kqk/blob/f2e8bbfef443e06511fc736045cfb930a6306d0b/docs/methods/examples/kbbk/corner.pgn)
the maximum rises from 26 to 27 with **1.Bb2 Kf3 2.Ba6**.
All three of his demonstration lines still follow the method.

## All winning starts

White moves first, with a fresh halfmove clock and no previous
occurrences. Every permitted White choice and every legal defence
counts. The [graph audit](https://github.com/dlbbld/krk-and-kqk/blob/f2e8bbfef443e06511fc736045cfb930a6306d0b/kbbk/src/audit.rs) takes the longest
game from each winning start. The [length checker](https://github.com/dlbbld/krk-and-kqk/blob/f2e8bbfef443e06511fc736045cfb930a6306d0b/tools/checks/kbbk_entry_squares.rs)
also takes the longest phase one independently, as a different line
may take the most time to reach the cage. Phase one ends at the first
cage or earlier mate and counts zero when skipped. Each orientation
counts separately.

| Measure | [Previous audit](evidence/kbbk-phase-zero-2026-12-22/audit.tsv) | [New audit](evidence/kbbk-entry-squares-2026-12-22/audit.tsv) |
| --- | ---: | ---: |
| Winning starts | 2,503,608 | 2,503,608 |
| Drawn starts excluded | 520 | 520 |
| Maximum phase one, White moves | 13 | 12 |
| Maximum full game, White moves | 32 | 32 |
| Starts attaining 32 | 648 | 336 |
| Mean of per-start maxima | 24.722762 | 24.694115 |
| Sum of per-start maxima | 61,896,104 | 61,824,384 |

The [previous lengths](evidence/kbbk-entry-squares-2026-12-22/old-lengths.tsv)
and [new lengths](evidence/kbbk-entry-squares-2026-12-22/new-lengths.tsv)
give the number of starts at each maximum. The [new longest game](https://github.com/dlbbld/krk-and-kqk/blob/f2e8bbfef443e06511fc736045cfb930a6306d0b/docs/methods/examples/kbbk/longest.pgn)
reaches the central pair with **12.Be4** and ends with **32.Bf6#**.

The audit checked 4,043,712 White choices, 17,489,864 Black replies and
1,280 continuation states. It checks legal moves, possible bishop
captures, stalemates, drawn traps, cycles and third occurrences, and
requires mate at every terminal. The [domain test](https://github.com/dlbbld/krk-and-kqk/blob/f2e8bbfef443e06511fc736045cfb930a6306d0b/kbbk/tests/domain.rs)
independently solves the positions backwards from mate. The move counts
by rule changed only for 1.6, from 147,000 to 143,008.

## Reproduction

The adopted source commit is `87c953ba246cbfa96dc49efa1dbc29b7e03f6f16`,
runtime source identity `e7f6535cfce25cd9`. Its clean archive and the
working build produced identical audit and length rows. The clean archive
passed all 32 KBBK tests including both exhaustive checks, and seven
trainer tests. Python replayed the longest game through mate on ply 63.
The earlier source commit `6c9a8c782603fcac5ac8b8f80bf7cac46f4a5ba2`
reproduced the [phase-zero audit](kbbk-phase-zero-2026-12-22.md) with
identity `dccd411b5deb5b2e`. Both runs used Rust and Cargo 1.97.1.
The Python checks used Python 3.12.14 and chess 1.11.2.

| File, LF bytes in the adopted source | SHA-256 |
| --- | --- |
| `kbbk/src/controller.rs` | `921834a944449ccb27a87c8b63306128a2e39541c2eb5574fbbdb50e15b62f00` |
| `kbbk/src/audit.rs` | `8128ffb58fc756150fd9cd7a3eae9289bbe7f825d0708b01f8cd0f25cb776bca` |
| `kbbk/tests/controller.rs` | `fdff3a30fcae2b819d0fed98f0bf4ded259528cfcdcec8c276fcaec0c3c1712f` |
| `kbbk/tests/cli.rs` | `d65ea9c00b1c5434e69f2adc346353b0f19441daefb85733c49f47c59ccd1af8` |
| `kbbk/tests/domain.rs` | `3ab62d2274da867cb57fd11b70ab011ccb1a496ca1acfcc68fd69a28bb81b292` |
| `tools/kbbk_validate.py` | `3f7aaf024281a68f599c740556d16028fb9803fdc23d1e225c5bf37c149edef1` |
| `tools/checks/kbbk_entry_squares.rs` | `6b4ad5751d457ee9cceaa13e950c9c5cbe40a6d7c0416ac0bf8e8098fc5af474` |

From the repository root use an empty directory for each snapshot.
Windows executable names end in `.exe`.

```sh
mkdir -p kbbk/target/entries/new kbbk/target/entries/old
git -c core.autocrlf=false archive 87c953ba246cbfa96dc49efa1dbc29b7e03f6f16 kbbk uci/kbbk tools/kbbk_validate.py tools/checks/kbbk_entry_squares.rs | tar -x -C kbbk/target/entries/new
git -c core.autocrlf=false archive 6c9a8c782603fcac5ac8b8f80bf7cac46f4a5ba2 kbbk | tar -x -C kbbk/target/entries/old
cd kbbk/target/entries
for version in old new
do
  (
    cd "$version"
    cargo build --locked --release --manifest-path kbbk/Cargo.toml
    kbbk/target/release/kbbk_daniel audit
    rustc --edition 2024 -O --extern kbbk=kbbk/target/release/libkbbk.rlib ../new/tools/checks/kbbk_entry_squares.rs -o lengths
    ./lengths
  )
done
cd new
cargo test --locked --release --manifest-path kbbk/Cargo.toml -- --include-ignored
cargo test --locked --release --manifest-path uci/kbbk/Cargo.toml
python tools/kbbk_validate.py
```

Run the [example and trainer checks](https://github.com/dlbbld/krk-and-kqk/blob/f2e8bbfef443e06511fc736045cfb930a6306d0b/kbbk/README.md#verify-and-replay)
from the checkout with the updated instructions and [fourteen games](https://github.com/dlbbld/krk-and-kqk/blob/f2e8bbfef443e06511fc736045cfb930a6306d0b/docs/methods/examples/README.md#kbbk-central-pair-development).
They cover all 32 rules, 44 move labels and both colours in the trainer.
