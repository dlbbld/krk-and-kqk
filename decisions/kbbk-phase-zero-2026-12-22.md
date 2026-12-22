# KBBK phase zero, 22 December 2026

Daniel proposed [1.Ba3 and mate in five](https://github.com/dlbbld/krk-and-kqk/blob/02827c5c188c0dcccbfb34831ea0c5c19637bdf7/docs/methods/examples/kbbk/save.pgn)
from `8/8/8/8/K3B3/8/kB6/8 w - - 0 1`. He adopted the
[short corner finish](https://github.com/dlbbld/krk-and-kqk/blob/02827c5c188c0dcccbfb34831ea0c5c19637bdf7/docs/methods/kbbk-central-pair-method.md#phase-zero-a-short-corner-finish)
for every winning start in which White must immediately leave a long
diagonal. The [previous opening](kbbk-long-diagonals-2026-12-22.md)
still applies to every other start. KBBK remains a development method.

## Which positions qualify

Turn or reflect the board so Black is on a2. White has a king on a4
or b4, a threatened bishop on b2 and a bishop on the c2–h7 diagonal
covering b1. The king protects a3. The two king squares, six choices
for the second bishop and eight orientations give 96 starting boards.
From a4 the previous procedure took up to 26 moves, and from b4 up to 24.

| Other bishop | Starts | White moves to mate | Complete lines |
| --- | ---: | ---: | ---: |
| d3, e4, f5, g6 or h7 | 80 | 5 | 80 |
| c2 | 16 | 6 | 32 |

With the bishop on c2 the immediate step towards a8 would occupy b3.
Play Be4 first. After 3.Bd5+ Black can play [3...Kb1](https://github.com/dlbbld/krk-and-kqk/blob/02827c5c188c0dcccbfb34831ea0c5c19637bdf7/docs/methods/examples/kbbk/c2-b1.pgn)
or [3...Ka1](https://github.com/dlbbld/krk-and-kqk/blob/02827c5c188c0dcccbfb34831ea0c5c19637bdf7/docs/methods/examples/kbbk/c2-a1.pgn). Both allow Kb3.
The checks come in opposite orders. With our king on c3,
[the bishop on b2 is defended](https://github.com/dlbbld/krk-and-kqk/blob/02827c5c188c0dcccbfb34831ea0c5c19637bdf7/docs/methods/examples/kbbk/defended.pgn)
and Ba3 loses to Kxa3. Those positions keep rule 1.5.

## Checks

The [domain test](https://github.com/dlbbld/krk-and-kqk/blob/02827c5c188c0dcccbfb34831ea0c5c19637bdf7/kbbk/tests/domain.rs) solves all legal positions
backwards from checkmate under unrestricted play. Among winning White
starts it identifies positions where every winning move reduces the
number of bishops on their long diagonals. This gives the 96 boards
independently of the recognition rule. It checks that each starts
with rule 0.1 and that the longest permitted continuation equals the
shortest forced mate. The [controller tests](https://github.com/dlbbld/krk-and-kqk/blob/02827c5c188c0dcccbfb34831ea0c5c19637bdf7/kbbk/tests/controller.rs)
replay all 112 lines, including both checking orders, and verify the
boundary with the 96 defended positions.

The controller recognises the picture from the current board. Black
could only arrive on a2 from a1 or b1, where the bishop on b2 could
already be captured. The domain test checks all possible predecessor
squares. Thus the picture can arise only at the start of method play.
The [graph audit](https://github.com/dlbbld/krk-and-kqk/blob/02827c5c188c0dcccbfb34831ea0c5c19637bdf7/kbbk/src/audit.rs) counts 96 entries under rule 0.1
and 16 uses of 0.2. Different paths can reach the same board and
continuation, so each of the two checking rules has 48 distinct states.

## Results

Count every legal White-to-move start with a fresh halfmove clock and
no earlier occurrences. Both sides prolong play within their choices.
Each White move costs one. The mean weights all winning starts equally.

| Measure | [Long diagonals](evidence/kbbk-long-diagonals-2026-12-22/audit.tsv) | [With phase zero](evidence/kbbk-phase-zero-2026-12-22/audit.tsv) |
| --- | ---: | ---: |
| Winning starts | 2,503,608 | 2,503,608 |
| Drawn starts excluded | 520 | 520 |
| Maximum White moves | 32 | **32** |
| Mean of per-start maxima | 24.723522 | 24.722762 |
| Sum of per-start maxima | 61,898,008 | 61,896,104 |

The 96 finishes account for the entire reduction of 1,904 White moves.
The [longest game](https://github.com/dlbbld/krk-and-kqk/blob/02827c5c188c0dcccbfb34831ea0c5c19637bdf7/docs/methods/examples/kbbk/longest.pgn) still
ends with 32.Bf3#. The graph check covered 4,047,704 White moves,
17,509,832 Black replies and 1,280 continuation states. It rejects
illegal moves, possible bishop captures, stalemates, drawn traps, cycles
and third occurrences, and requires checkmate at every terminal.

The [example checker](https://github.com/dlbbld/krk-and-kqk/blob/02827c5c188c0dcccbfb34831ea0c5c19637bdf7/tools/checks/kbbk_examples.py) checks all 32
rules and 44 move labels in [thirteen games](https://github.com/dlbbld/krk-and-kqk/blob/02827c5c188c0dcccbfb34831ea0c5c19637bdf7/docs/methods/examples/README.md#kbbk-central-pair-development).
The trainer replays both colours. Six lines specify the moves, three
from Jerry's demonstration and three from phase zero. The remaining
seven follow longest continuations.

## Reproduction

Source commit `6c9a8c782603fcac5ac8b8f80bf7cac46f4a5ba2` produced
runtime source identity `dccd411b5deb5b2e`. The working build and a
clean archive gave identical audit rows. The archive passed 30 KBBK
tests including both exhaustive tests, plus seven trainer tests.
Python replayed the longest line through checkmate on ply 63 in both
builds. Versions used were Rust and Cargo 1.97.1, Python 3.12.14 and
chess 1.11.2.

| File, LF bytes | SHA-256 |
| --- | --- |
| `kbbk/src/controller.rs` | `d209b0c5d33b0f9d9d0675a8dc266193ab318f53ccf89ae8a4a942877f134f1a` |
| `kbbk/src/audit.rs` | `8128ffb58fc756150fd9cd7a3eae9289bbe7f825d0708b01f8cd0f25cb776bca` |
| `kbbk/tests/controller.rs` | `41562a1a81f2043e18a1b8052222d2354f9da28616ee15fb757b6ef8ed8a4497` |
| `kbbk/tests/domain.rs` | `3ab62d2274da867cb57fd11b70ab011ccb1a496ca1acfcc68fd69a28bb81b292` |
| `tools/kbbk_validate.py` | `3f7aaf024281a68f599c740556d16028fb9803fdc23d1e225c5bf37c149edef1` |

Extract into an empty directory. Windows executables end in `.exe`.

```sh
mkdir -p kbbk/target/reproduce-phase-zero
git -c core.autocrlf=false archive 6c9a8c782603fcac5ac8b8f80bf7cac46f4a5ba2 kbbk uci/kbbk tools/kbbk_validate.py | tar -x -C kbbk/target/reproduce-phase-zero
cd kbbk/target/reproduce-phase-zero
cargo build --release --locked --manifest-path kbbk/Cargo.toml
cargo test --release --locked --manifest-path kbbk/Cargo.toml -- --include-ignored
cargo test --release --locked --manifest-path uci/kbbk/Cargo.toml
kbbk/target/release/kbbk_daniel audit
python tools/kbbk_validate.py
```

Run the [example and trainer checks](https://github.com/dlbbld/krk-and-kqk/blob/02827c5c188c0dcccbfb34831ea0c5c19637bdf7/kbbk/README.md#verify-and-replay)
from the checkout with the updated instructions and thirteen scores.
