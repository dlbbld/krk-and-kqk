# KBBK Central Pair with cages, 22 December 2026

Daniel adopted the [cage procedure](https://github.com/dlbbld/krk-and-kqk/blob/bf928265643a64046dea3d885ffc5fd8fc5f1db5/docs/methods/kbbk-central-pair-method.md)
after trying a separate version. Its plan comes from Jerry's ChessNetwork
video [Checkmate with Two Bishops](https://youtu.be/uimbIq9h_7A). The video
illustrates one starting position. The project supplies explicit choices
for the remaining positions and defences. KBBK remains a development method.

## From the board to the rules

Daniel supplied the game tree and transcript. Selected frames resolved
directions and squares that the narration leaves implicit.

- [2:36](https://youtu.be/uimbIq9h_7A?t=156) shows the twelve. At
  [3:25](https://youtu.be/uimbIq9h_7A?t=205) f5 goes with d4–c5 and e4–d5.
  At [3:40](https://youtu.be/uimbIq9h_7A?t=220) c5 goes with d4–e5 and e4–f5.
  Treat the second picture as a reflection of the first.
- [5:38](https://youtu.be/uimbIq9h_7A?t=338) shows the corrected six
  squares c7, d7 and b8 through e8. With the pair on c5 and d5,
  [6:10](https://youtu.be/uimbIq9h_7A?t=370) and [6:15](https://youtu.be/uimbIq9h_7A?t=375)
  show e6 and b6 with opposite shifts. Use the demonstrated e6 route.
- After [the choice of corner](https://youtu.be/uimbIq9h_7A?t=413),
  [the last two squares](https://youtu.be/uimbIq9h_7A?t=513) are b8 and c8
  if Black stays on the left. The waiting move Bc5 avoids the
  [stalemate](https://youtu.be/uimbIq9h_7A?t=545) after Bc7.

For an early change of direction, consider 8...Ke7 9.Kf5 Kf7.
Here 10.Bc5 Kg8 11.Bd5+ Kh8 lets Black leave the six-square cage.
Crossing with **10.Bd5+** followed by **11.Be5** keeps the enclosure.
Daniel approved the crossing, the setup priorities, the king waits,
the order of the bishops and the corresponding finish from b6.

The [corner game](https://github.com/dlbbld/krk-and-kqk/blob/bf928265643a64046dea3d885ffc5fd8fc5f1db5/docs/methods/examples/kbbk/corner.pgn) ends on move
24. The two escapes, [18...Kf8](https://github.com/dlbbld/krk-and-kqk/blob/bf928265643a64046dea3d885ffc5fd8fc5f1db5/docs/methods/examples/kbbk/f8.pgn)
and [18...Kh8](https://github.com/dlbbld/krk-and-kqk/blob/bf928265643a64046dea3d885ffc5fd8fc5f1db5/docs/methods/examples/kbbk/h8.pgn), both end on move 21.
The longest permitted game from their starting position lasts 26 moves.
From the [position that once took 50 moves](https://github.com/dlbbld/krk-and-kqk/blob/bf928265643a64046dea3d885ffc5fd8fc5f1db5/docs/methods/examples/kbbk/direct.pgn)
the new maximum is 27.

## Measurement

Start with a legal White-to-move position with opposite-coloured bishops,
a fresh halfmove clock and no earlier repetitions. Count every placement
in its actual orientation. A White move costs one, including every move
within a fixed sequence. Both sides prolong the game within their choices.
The mean gives each winning start the same weight.

| Quantity | [Previous procedure](kbbk-direct-finish-2026-12-21.md) | [Cages](evidence/kbbk-cages-2026-12-22/audit.tsv) |
| --- | ---: | ---: |
| Winning starts | 2,503,608 | 2,503,608 |
| Drawn starts excluded | 520 | 520 |
| Maximum White moves | 38 | **33** |
| Mean of per-start maxima | 25.318155 | 24.709712 |
| Sum of per-start maxima | 63,386,736 | 61,863,432 |

The [longest game](https://github.com/dlbbld/krk-and-kqk/blob/bf928265643a64046dea3d885ffc5fd8fc5f1db5/docs/methods/examples/kbbk/longest.pgn) starts at
`8/8/8/8/8/4k3/2B4B/K7 w - - 0 1`. The bound belongs to the complete
procedure. Individual examples can be shorter, and the comparison of
maxima does not imply an improvement at every starting position.

The [domain test](https://github.com/dlbbld/krk-and-kqk/blob/bf928265643a64046dea3d885ffc5fd8fc5f1db5/kbbk/tests/domain.rs) checks successor generation
and independently works back from mate with unrestricted choices.
The [graph check](https://github.com/dlbbld/krk-and-kqk/blob/bf928265643a64046dea3d885ffc5fd8fc5f1db5/kbbk/src/audit.rs) examined 3,258,152 allowed White
moves and 14,069,736 legal Black replies, counting edges from distinct
states. It checks the existence and legality of moves, rejects captures,
stalemate, corner traps and cycles, and requires every terminal to be mate.
The graph includes 976 continuation states beyond the initial decision
procedure.

Until the first shift or its preparatory king step, decisions depend
only on the board. A repeat in that part would form a cycle. In the
remaining play the checker counts occurrences along each path, including
the transition position. It rejects a repeated Black-to-move board in
that part. A twice-visited White board there must itself start a fixed
continuation on a fresh start, so it could not also occur earlier. Together
these checks exclude a third occurrence for either side.

The [controller tests](https://github.com/dlbbld/krk-and-kqk/blob/bf928265643a64046dea3d885ffc5fd8fc5f1db5/kbbk/tests/controller.rs) include all 654 legal
placements of the kings in the twelve-square picture and all four
orientations. The [command tests](https://github.com/dlbbld/krk-and-kqk/blob/bf928265643a64046dea3d885ffc5fd8fc5f1db5/kbbk/tests/cli.rs) also reject the
two wrong bishop orders and the stalemate shown in the supplied game.
The [example checker](https://github.com/dlbbld/krk-and-kqk/blob/bf928265643a64046dea3d885ffc5fd8fc5f1db5/tools/checks/kbbk_examples.py) verifies eight
games covering 26 rules and 38 move labels. It plays each through the
trainer with both colours, specifying the demonstration moves for the
three supplied lines and checking maximum lengths for the other five.

## Reproduction

The measured source commit is `8e884790294d0302110bc834c508f42de337cad7`.
The clean archive and the working build produced identical audit rows.
Both have runtime source identity `655360b7c5252277`. The archive passed
the 23 Rust tests including both exhaustive checks. Python replayed the
longest line to mate on ply 65. Tools used were Rust and Cargo 1.97.1,
Python 3.12.14 and chess 1.11.2.

| File, LF bytes | SHA-256 |
| --- | --- |
| `kbbk/src/controller.rs` | `5b243c8a7cac47c3af912dd85b2bdbf1e1670680fbb93d5c52420d770a75bae5` |
| `kbbk/src/audit.rs` | `8128ffb58fc756150fd9cd7a3eae9289bbe7f825d0708b01f8cd0f25cb776bca` |
| `kbbk/tests/controller.rs` | `c999720bf637b2f5af8448429e4039adb8375bc89864397a850d55a5aba58ff3` |
| `tools/kbbk_validate.py` | `3f7aaf024281a68f599c740556d16028fb9803fdc23d1e225c5bf37c149edef1` |

Extract the source into an empty directory. On Windows the executable
names end in `.exe`.

```sh
mkdir -p kbbk/target/reproduce-cages
git archive 8e884790294d0302110bc834c508f42de337cad7 kbbk uci/kbbk tools/kbbk_validate.py | tar -x -C kbbk/target/reproduce-cages
cd kbbk/target/reproduce-cages
cargo build --locked --release --manifest-path kbbk/Cargo.toml
cargo test --locked --release --manifest-path kbbk/Cargo.toml -- --include-ignored
kbbk/target/release/kbbk_daniel audit
python tools/kbbk_validate.py
```

Run the [example and trainer checks](https://github.com/dlbbld/krk-and-kqk/blob/bf928265643a64046dea3d885ffc5fd8fc5f1db5/kbbk/README.md#verify-and-replay)
from the checkout with the updated instructions and eight scores.
