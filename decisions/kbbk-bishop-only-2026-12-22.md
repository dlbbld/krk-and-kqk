# KBBK bishop-only setup, 22 December 2026

**The bishop-only check fails.** The [standing objective](development/project-decisions.md#kbbk-bishop-only-setup-2026-12-22)
is to force the central pair while our king stays put. The current
[development method](https://github.com/dlbbld/krk-and-kqk/blob/e0e3d58e59a067a1c4bd9654e663d7e933a60228/docs/methods/kbbk-central-pair-method.md) still
allows king moves in phase one. Its [32-move mating bound](evidence/kbbk-bishop-only-2026-12-22/audit.tsv)
includes those moves. The 96 [phase-zero finishes](kbbk-phase-zero-2026-12-22.md)
avoid stalemate and mate separately.

## Daniel's correction

The [previous longest game](https://github.com/dlbbld/krk-and-kqk/blob/f2e8bbfef443e06511fc736045cfb930a6306d0b/docs/methods/examples/kbbk/longest.pgn)
started from `8/8/8/8/4k3/1B6/8/K5B1 w - - 0 1`. Rule 1.8 offered
only 1.Ka2 and 1.Kb1. The score began with four king moves and took
twelve moves to reach the pair. Daniel showed **1.Bc5** and approved
this move before 1.8, including rotations and reflections.

In the [corrected game](https://github.com/dlbbld/krk-and-kqk/blob/e0e3d58e59a067a1c4bd9654e663d7e933a60228/docs/methods/examples/kbbk/bc5.pgn),
**1.Bc5 Ke5 2.Ba3** prepares b2 immediately. All replies allow **3.Bb2**.
Against **2...Kd4 3.Bb2+ Kc5** play **4.Bd1** to aim at f3.
After **4...Kb4 5.Bf3 Kb3 6.Be5 Kc2 7.Bd5**, Black replies and the
king can begin phase two. The longest defence ends in **30.Bf3#**.

The [tests](https://github.com/dlbbld/krk-and-kqk/blob/e0e3d58e59a067a1c4bd9654e663d7e933a60228/kbbk/tests/controller.rs) check all eight orientations.
Per orientation 133, 155, 1,750, 1,315 and 10,328 paths reach the
pair on moves three through seven, respectively. These 13,681 paths
include every permitted White choice and every legal Black reply.
None moves White's king during setup.

## Which positions can the bishops solve?

The [separate check](evidence/kbbk-bishop-only-2026-12-22/bishops-only.tsv)
covers 2,503,512 winning White starts after excluding phase zero.
Of these, 2,616 already have the pair. White must have the two correct
central targets on a White turn, so Black has already replied. The
second column of results also accepts an earlier mate by a bishop.
A king move giving mate fails both tests.

| Test against every defence | Pair required | Pair or earlier bishop mate |
| --- | ---: | ---: |
| Every permitted White choice succeeds | 1,973,656 | 1,996,080 |
| White can succeed by choosing among permitted moves | 1,995,528 | 2,007,712 |
| White can succeed with unrestricted bishop moves | 2,357,456 | 2,357,648 |
| A bishop solution exists outside the permitted choices only | 361,928 | 349,936 |
| No bishop-only strategy can force the goal | 146,056 | 145,864 |

The first three rows are nested. For the strict goal, 21,872 starts
work with suitable choices but admit a failing choice. A further 361,928
need a different rule. The unrestricted search establishes that every
forceable pair takes at most nine White moves with best bishop play.
That is an existence result. A practical procedure covering those
positions is still [open work](https://github.com/dlbbld/krk-and-kqk/blob/e0e3d58e59a067a1c4bd9654e663d7e933a60228/TASKS.md#kbbk-bishop-only-setup).

The current controller allows an immediate king move in 280 starts
under 1.1, 419,976 under 1.2, 9,128 under 1.8 and 1,488 under 1.9.
A move later in the setup can also cause a failure. In the
[current longest game](https://github.com/dlbbld/krk-and-kqk/blob/e0e3d58e59a067a1c4bd9654e663d7e933a60228/docs/methods/examples/kbbk/longest.pgn) the
bishop starts on f7 instead of b3. The controller again selects king
moves under 1.8. This is a missed bishop solution.

## Why some starts cannot reach the pair

- In 139,928 starts our king occupies a central square and Black can
  prevent the correct pair. One example is
  `8/8/8/8/3K4/8/8/BBk5 w - - 0 1`. Other starts with a central king
  do allow the pair. The square of our king alone does not decide this.
- In 5,936 starts our king traps a bishop in a corner. With
  `8/8/8/8/8/8/1K6/BB1k4 w - - 0 1`, the bishop on a1 cannot leave
  while our king occupies b2. Include all rotations and reflections.
- In 192 starts the pair cannot be forced but a bishop mates immediately.
  For example `8/8/8/8/8/8/2K5/kBB5 w - - 0 1` allows **1.Bb2#**.

These results identify the obstacles. They give no permission to
insert a king move or exclude another group of starts.

## How to check

The [checker](https://github.com/dlbbld/krk-and-kqk/blob/e0e3d58e59a067a1c4bd9654e663d7e933a60228/tools/checks/kbbk_bishops_only.rs) works backwards
from the goal. Mark a Black turn only after every legal reply reaches
a marked White turn. A bishop capture always prevents that. Stalemate
does not mark a position. At White turns consider only bishop moves.
For unrestricted play mark a board when any bishop move forces success.
Repeat using the controller's permitted choices, once requiring one
successful choice and once requiring all of them. In the latter run a
permitted king move prevents success. Each run continues until no new
boards can be marked. From an unmarked position Black can avoid the
goal indefinitely or force an earlier terminal result. There is no
search depth cutoff.

The source commit is `4b08a267ea860af4d2a037e8cc84652e8eb30d82`,
runtime identity `3820228a9468c1f6`. The working build and an archive of
the commit produced identical rows in both checks. The archive passed
33 KBBK tests including both exhaustive tests, seven trainer tests and
eight Python tests. The [example checker](https://github.com/dlbbld/krk-and-kqk/blob/e0e3d58e59a067a1c4bd9654e663d7e933a60228/tools/checks/kbbk_examples.py)
replayed fifteen games in both colours. It flags the nine conflicting
king moves in three games. The checks used Rust and Cargo 1.97.1,
Python 3.12.14 and chess 1.11.2.

| File, LF bytes | SHA-256 |
| --- | --- |
| `kbbk/src/controller.rs` | `cca08340389da8567927bf4e07cc02bff69df90afede6eebc357557326fad526` |
| `kbbk/tests/controller.rs` | `47b3d121078ab81d1dc28e9e9fa40bf3a5ab8a369fbfc1981efe6035d11f8bdf` |
| `kbbk/src/audit.rs` | `8128ffb58fc756150fd9cd7a3eae9289bbe7f825d0708b01f8cd0f25cb776bca` |
| `tools/checks/kbbk_bishops_only.rs` | `387746e5e77f8baf32f8daec1a2abce63a3173db63ff9f32e00f57f19f783d51` |
| `tools/kbbk_validate.py` | `d0f71dbf4813d96f3c28609edd80067aae4a6aa42428dd0e69870223bce0c920` |

From the repository root, use an empty directory. On Windows the
executables end in `.exe`. The final command reports **FAIL** and
returns status 1 because the bishop-only objective remains unresolved.

```sh
mkdir -p kbbk/target/check-bishops
git -c core.autocrlf=false archive 4b08a267ea860af4d2a037e8cc84652e8eb30d82 kbbk uci/kbbk tools/checks/kbbk_bishops_only.rs tools/kbbk_validate.py tests/test_kbbk_validate.py | tar -x -C kbbk/target/check-bishops
cd kbbk/target/check-bishops
cargo build --release --locked --manifest-path kbbk/Cargo.toml
cargo test --release --locked --manifest-path kbbk/Cargo.toml -- --include-ignored
cargo test --release --locked --manifest-path uci/kbbk/Cargo.toml
python -m unittest discover -s tests -p test_kbbk_validate.py
python tools/kbbk_validate.py
kbbk/target/release/kbbk_daniel audit
rustc -O --edition 2024 --extern kbbk=kbbk/target/release/libkbbk.rlib tools/checks/kbbk_bishops_only.rs -o kbbk/target/bishops_only
kbbk/target/bishops_only
```

Repeat the [example checks](https://github.com/dlbbld/krk-and-kqk/blob/e0e3d58e59a067a1c4bd9654e663d7e933a60228/kbbk/README.md#verify-and-replay) from
the checkout containing the revised playing instructions and scores.
