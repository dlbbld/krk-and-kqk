# KRK half-board: turn-dependent cage and phase one

2026-10-15. Daniel's decisions. This is development work and does not pass the
publication gate.

## The defect

The cage definition was purely geometric: the rook's rank or file separates
the kings. That is right with White to move. It is also how Daniel's example
Ka1/Ra4 against Kb5 counts as a cage with White to move, where FR3 then moves
the attacked rook away.

Phase one, however, asked "If a cage can be made" (B1) and "No cage can be
made" (B2, B3). These ask about the position after our move, where a cage that
Black can break by capturing the rook is no cage. The text did not define that
meaning. Read geometrically, it fails in **1,828 reachable positions**. For
example, our king a1, rook c1, Black b3:

- Rc2 makes a rank cage, so B1's condition holds;
- Black captures on c2, so B1's "a square it cannot be captured on" allows no
  move;
- B2 and B3 then require "no cage can be made", which is false;
- no rule supplies a move.

The controller had always read "can be made" as "can be made with the rook
safe", by collecting B1's moves from safe squares only. So it played B2, Rh1
or Rc8. No checker caught the difference. The checkers compared the
controller with models that read B1–B3 in the controller's way, and no
text-only model of this method had modelled the "can / cannot be made"
conditions word for word.

## The decisions

- **Cage.** With White to move, the rank-cage and file-cage conditions are
  all. With Black to move, after our move, it is a cage only if the black king
  cannot capture the rook.
- **B1 Cage now.** "If the rook can make a cage, move it to make the smallest
  rank cage or the smallest file cage; which of the two is free." "The rook"
  is necessary. In **1,920** phase-one positions only a king move could make a
  cage, for example Kb1/Rb3 against Kd2, where Ka2 would. Without "the rook",
  B1 would apply there without a move.
- **B2** keeps only "The rook is not on an empty edge rank or file".
- **B3** is split. **B3 Go to a corner:** "The rook is not in a corner: move it
  to a corner where the black king does not attack it". **B4 Go to another
  corner:** "Move the rook to another corner where the black king does not
  attack it". Neither restates what the rule order already establishes.
- **No repetition.** The sentence repeating that a king on the rook's line,
  or both kings on one side, gives no cage is removed. The rank-cage and
  file-cage definitions already say so.

The controller follows the new text order: B2 if the rook is not on an empty
edge line, otherwise B3, or B4 for a rook in a corner. A rook in a corner whose
two edge lines both hold a king would now go to B2, where the old code chose
B3. This case occurs nowhere in the reachable graph.

## Verification

[`krk_half_phase_one_check.py`](../tools/checks/krk_half_phase_one_check.py)
computes B1–B4 from the new wording with python-chess legality in every one of
the **87,312** phase-one states:

| Check | Result |
| --- | ---: |
| Rule or move set differing from the controller | 0 |
| Former wording: states without any rule (negative control) | 1,828 |
| States where only a king move could make a cage | 1,920 |
| Complete graph with B4 read as B3, against the previous payload | identical |

No move changed. 1,880 edges now carry the label B4. All 175,168 starts still
mate, with a maximum of 47 White moves. The continuation checker reads the new
B3 and B4 continuations and passes for all five methods. The B3 corner example
is now the B4 example. Its game is unchanged, and all 40 instruction examples
verify. All 85 Rust tests and 47 Python tests pass, and formatting and Clippy
are clean.

## Reproduction

- Text and controller: commit `ecaa1a2`. Equivalence check added: commit
  `9912733`.
- Runtime source identity `9971f6aad1e7cf9f`; the previous identity was
  `75e2d951dee7d353`. `krk_daniel` SHA-256 `90aa0010…4cafc4d75`, built natively
  on macOS.
- Graph payload SHA-256 `272fd46d…582810be9`.

```
cargo build --release --bins
python3 tools/checks/krk_half_phase_one_check.py --output decisions/evidence/krk-half-phase-one-results.json
python3 tools/checks/explicit_continuations_check.py --output decisions/evidence/krk-half-phase-one-continuations.json
```

Checker SHA-256 values, UTF-8 with LF line endings:

- `krk_half_phase_one_check.py`: `a2183a751b192a4620c0c3c6562ef050c1455357b265b2deb2188cbf5885eeb3`
- `explicit_continuations_check.py`: `45c95855d75c1a8e9ffcc9bf82ce3ca52274ac1c48583cf9995b00957dd5c601`

The results are in [the phase-one result](evidence/krk-half-phase-one-results.json)
and [the continuation result](evidence/krk-half-phase-one-continuations.json).
