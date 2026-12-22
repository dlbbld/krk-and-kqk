# KBBK corner entry, 22 December 2026

Daniel extended [Bc5](kbbk-bishop-only-2026-12-22.md) to every corner.
After the earlier rules have failed, with White's king in a corner and
Black in the centre, turn the board to put Black on e4. Play the only
available bishop move to c5 or d6 and reconsider after Black's reply.
The rest of the method is unchanged in this snapshot.

The exhaustive test found **768** qualifying starts, 384 for each
destination, including the original eight. Under every permitted choice
and reply the king stays put until the pair is ready. The maximum
setup length is seven moves and the maximum game length is thirty
for each of the 768 starts. In all 164,512 winning corner starts the
king stays put until the pair or an earlier bishop mate. In 512 of them
an earlier mate prevents a strict guarantee of reaching the pair.

## The longest game

The [mate audit](evidence/kbbk-corner-entry-2026-12-22/audit.tsv)
covers 2,503,608 winning starts and separates 520 draws. The
[length distribution](evidence/kbbk-corner-entry-2026-12-22/lengths.tsv)
has 64 starts with a longest game of 32 moves. The longest setup is 11.
Each column takes its own maximum per start. The last column restricts
individual lines to those reaching phase two with White's king still on
its starting square. Zero means none, including phase zero and earlier
mates. This is a line count by starting position, without requiring
every branch from a start to qualify. The maximum is 30 moves at
3,024 starts, including the Bd6 example.

From `8/8/8/8/6k1/8/1K5B/1B6 w - - 0 1` the draft gives **1.Kc2**
under 1.2 and **3.Kd2** under 1.8. Both violate the bishop-only
objective. The diagnostic test reaches the prescribed far pair by
moving the bishops to e4, e5, d4 and d5. Daniel pointed out that the
last two moves enlarge the cage. After **1.Be4** Black has Kh5, Kg5,
Kh4 and Kh3. All allow **2.Be5**. Both bishops can stay put with Black
confined to **g4, g5, h3–h6**. The far-pair test misses this earlier
success. This is a separate issue from the corner change.

## Bishop-only check

**[FAIL](evidence/kbbk-corner-entry-2026-12-22/bishops-only.tsv).**
Exclude the 96 phase-zero starts. Of 2,503,512 remaining starts,
2,616 already meet the far-pair goal on White's turn. The
[previous record](kbbk-bishop-only-2026-12-22.md#how-to-check)
describes the exhaustive backward search, including unrestricted
legal bishop moves with White's king fixed.

| Against every Black reply | Far pair | Far pair or bishop mate |
| --- | ---: | ---: |
| Every permitted White choice works | 1,974,416 | 1,996,840 |
| Some permitted strategy works | 1,996,288 | 2,008,472 |
| Some unrestricted bishop strategy works | 2,357,456 | 2,357,648 |
| Solvable only outside the permitted choices | 361,168 | 349,176 |
| Impossible with the king fixed | 146,056 | 145,864 |

For the strict goal 21,872 starts admit a failing choice alongside
a winning strategy. A king move is available immediately at 280 starts
under 1.1, 419,976 under 1.2, 8,368 under 1.8 and 1,488 under 1.9.
The mating bound includes these unresolved moves.

## Reproduction

Source commit `795ce6c17019797336ec14270181ac6ec57639e9`, runtime
identity `ab1f9dc83b3bb41c`. The working build and clean archive
gave identical rows in all three checks. Rust and Cargo 1.97.1,
Python 3.12.14 and chess 1.11.2 were used.

| File, LF bytes | SHA-256 |
| --- | --- |
| `kbbk/src/controller.rs` | `703e6820a73e9daf283a7c3606fea39c020ff1fe2fc7c5576ac98130def18dc6` |
| `kbbk/src/audit.rs` | `8128ffb58fc756150fd9cd7a3eae9289bbe7f825d0708b01f8cd0f25cb776bca` |
| `kbbk/tests/controller.rs` | `8a5dd5eec75fb7533eeaf90130cd5fd0f5fe325984160565da08fd579ed61da3` |
| `tools/checks/kbbk_bishops_only.rs` | `387746e5e77f8baf32f8daec1a2abce63a3173db63ff9f32e00f57f19f783d51` |
| `tools/checks/kbbk_entry_squares.rs` | `49ad96f9bf41f7f55b32128a344f5839f61df5ee7c4eb548faf7a5ede7b0fffe` |
| `tools/kbbk_validate.py` | `d0f71dbf4813d96f3c28609edd80067aae4a6aa42428dd0e69870223bce0c920` |

From the repository root use an empty destination. On Windows the
executables end in `.exe`. The final command reports FAIL and exits 1.

```sh
mkdir -p kbbk/target/check-entry
git -c core.autocrlf=false archive 795ce6c17019797336ec14270181ac6ec57639e9 kbbk uci/kbbk tools/checks/kbbk_bishops_only.rs tools/checks/kbbk_entry_squares.rs tools/kbbk_validate.py tests/test_kbbk_validate.py | tar -x -C kbbk/target/check-entry
cd kbbk/target/check-entry
cargo build --release --locked --manifest-path kbbk/Cargo.toml
cargo test --release --locked --manifest-path kbbk/Cargo.toml -- --include-ignored
cargo test --release --locked --manifest-path uci/kbbk/Cargo.toml
python -m unittest discover -s tests -p test_kbbk_validate.py
python tools/kbbk_validate.py
kbbk/target/release/kbbk_daniel audit
rustc -O --edition 2024 --extern kbbk=kbbk/target/release/libkbbk.rlib tools/checks/kbbk_entry_squares.rs -o kbbk/target/lengths
kbbk/target/lengths
rustc -O --edition 2024 --extern kbbk=kbbk/target/release/libkbbk.rlib tools/checks/kbbk_bishops_only.rs -o kbbk/target/bishops_only
kbbk/target/bishops_only
```
