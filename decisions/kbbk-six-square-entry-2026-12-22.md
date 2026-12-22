# KBBK direct six and turning the pair, 22 December 2026

Daniel approved two priorities in the [development instructions](../docs/methods/kbbk-central-pair-method.md).
Both apply after immediate mate and before rule 1.2. Phase zero is
unchanged. The [separate bishop-only check](evidence/kbbk-six-square-entry-2026-12-22/bishops-only.tsv)
**still fails** outside the corners. The [mate audit](evidence/kbbk-six-square-entry-2026-12-22/audit.tsv)
passes with a maximum of 32 White moves, including the unresolved
phase-one king moves.

## Keep the six

In the [previous longest game](kbbk-corner-entry-2026-12-22.md#the-longest-game)
White moved the king on moves one and three. Even the old diagnostic
required d4 and d5. Daniel pointed out that with Black on the h-file
side the bishops on e4 and e5 already hold **g4, g5, h3–h6**.
Moving to d4 and d5 would double the cage.

Recognize either cage on White's turn. If neither is complete and Black
is in the six, prefer closing the six immediately (1.1a), then preparing
it with a bishop move that keeps every reply in the same six and allows
completion against each (1.1b). Keep the bishops still through 2.1.
From six, skip the twelve-to-six shift and enter the right column of
phase three. White's king can be in the cage.

The [new game](../docs/methods/examples/kbbk/six.pgn) starts
`8/8/8/8/6k1/8/1K5B/1B6 w - - 0 1`. **1.Be4** covers f3.
All four replies allow **2.Be5**. All 14 sequences reach the six.
White plays Kc3, Kd3, Ke3 and, only against Kg4, inserts Ke2 before
Kf3. The [controller tests](../kbbk/tests/controller.rs) count all
3,749 complete games. They end on move 12, 13, 17, 18, 19 or 20.
The old maximum from this position was 32.

## Turn the pair

With both bishops central, if the six does not apply, complete the
twelve in one safe bishop move whenever possible (1.1c). Before this
change the [six-only controller](evidence/kbbk-six-square-entry-2026-12-22/before-turn-bishops-only.tsv)
still moved the king under 1.2 in 398,408 starts. The new priority
prevents this in another 176.

With Kb2, Be4, Be5 and Black to move on e7, the tests cover all six
legal replies. Lengths start with White's answer.

| Black plays | Move | Maximum White moves to mate |
| --- | --- | ---: |
| Kd7, Kd8, Ke8 or Kf8 | Bd5, hold six | 19 |
| Ke6 or Kf7 | Bd4, hold twelve | 22 |

Against Kd7, Bd5 covers e6. Against Ke6, Bd5+ allows Kxe5 or Kxd5.
Against [Kf7](../docs/methods/examples/kbbk/turn.pgn), Bd5+ allows Kg6.

## All starts

There are 2,503,608 winning starts and 520 drawn starts. Of the
winning starts, 2,616 already have twelve and 1,320 have six. The
tests include all four orientations and all legal placements of our
king. All 768 starts under 1.7a reach the pair in at most eight bishop
moves, formerly seven. The eighth move only occurs when reaching six.
Every one of these starts still has maximum game length 30.

The [lengths](evidence/kbbk-six-square-entry-2026-12-22/lengths.tsv) give independent maxima per start.
32 starts reach 32 moves. The longest phase one takes 12 moves.
The final column takes the longest individual line reaching either
cage with White's king still at home. A zero means none, including
phase zero and earlier mates. The maximum in this column is 30 at
3,024 starts, including [Bd6](../docs/methods/examples/kbbk/bd6.pgn).
The column does not require every continuation to meet the objective.

The [32-move example](../docs/methods/examples/kbbk/longest.pgn) now
has Black on e6 instead of g4. White's 1.Kc2 under 1.2 and 3.Kd2
under 1.8 are unresolved. Across all starts immediate king moves
remain under rules 1.1 (280), 1.2 (398,232), 1.8 (8,368) and 1.9 (1,488).

## Bishop-only objective

The [backward search](kbbk-bishop-only-2026-12-22.md#how-to-check)
now accepts either cage after Black replies. It excludes the 96
phase-zero starts and checks every other winning start. The
[checker](../tools/checks/kbbk_bishops_only.rs) lists concrete
examples of each failure type.

| Against every legal defence | Pair | Pair or earlier bishop mate |
| --- | ---: | ---: |
| Every permitted White choice succeeds | 1,998,248 | 2,020,488 |
| A permitted strategy succeeds | 2,019,600 | 2,031,832 |
| Unrestricted bishops can force the goal | 2,428,480 | 2,428,672 |
| A permitted choice can spoil a solvable tie | 21,352 | 11,344 |
| Only outside the permitted choices | 408,880 | 396,840 |
| Impossible even with unrestricted bishops | 75,032 | 74,840 |

All 164,512 winning corner starts reach the pair or an earlier bishop
mate under every choice. Of these, 512 can mate early instead of
reaching the pair. With unrestricted bishops, a forceable pair can be
reached within 14 White moves. This is an existence result.

## Reproduction

| Snapshot | Git commit | Runtime identity |
| --- | --- | --- |
| [Six first](evidence/kbbk-six-square-entry-2026-12-22/before-turn-audit.tsv) and [lengths](evidence/kbbk-six-square-entry-2026-12-22/before-turn-lengths.tsv) | `f18769b1770df8c3f1e6e182ed450032d0b644d9` | `14d556a83c89b77e` |
| Six first, then turn | `5d650b8bbc8bdfb2fc144d6881913fdcaa1b43ed` | `9536ac47f55cef86` |

Each checkout and its clean archive produced identical rows for the
mate, length and bishop-only checks. Both archives passed 37 controller
and board tests including the exhaustive tests, seven trainer tests
and nine Python tests. Rust and Cargo 1.97.1, Python 3.12.14 and
chess 1.11.2 were used.

| File, LF bytes | SHA-256 for the final snapshot |
| --- | --- |
| `kbbk/src/controller.rs` | `dd21e4b1f29d21093d410e0c79984e5a6b225492029831bdd13092e843fe8fa4` |
| `kbbk/src/audit.rs` | `8128ffb58fc756150fd9cd7a3eae9289bbe7f825d0708b01f8cd0f25cb776bca` |
| `kbbk/tests/controller.rs` | `834bbb951254eb780fe1237a892e4ab830130fc95cdf1ac8d30ec71228f2c4df` |
| `tools/checks/kbbk_bishops_only.rs` | `395f57db8f43ff0a39c874def764fd5c413398472d1c7cf565a0f9e902fbf97c` |
| `tools/checks/kbbk_entry_squares.rs` | `b2efef628ec2f6a69426f15f79aa52855b941566e2baaa098dacb06668eea152` |
| `tools/kbbk_validate.py` | `3d45543939e3c779e39a720a0de3a5db683a5d33e7f19b71e26b12f3f387865f` |

Repeat the [corner-entry commands](kbbk-corner-entry-2026-12-22.md#reproduction)
with the desired commit from this table and a new empty directory for each
snapshot. The final command returns 1 and reports FAIL. From the checkout
containing the final instructions and scores, use the
[example checks](../kbbk/README.md#verify-and-replay) to replay the
18 annotated games in both colours.
