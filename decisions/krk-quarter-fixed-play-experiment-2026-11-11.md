# KRK quarter-board: fixed rank or file play in phase three — 2026-11-11

**Code removed, 2026-12-07.** The experiment's code and its command-line selector were removed from the controller; they are kept in [release 0.8.0](https://github.com/dlbbld/krk-and-kqk/tree/0.8.0).

**Experiment, not adopted.** Daniel's proposal: in phase three the player
decides for rank play or file play and from then on always uses one king
shrink target instead of two:

| Play | King shrink target | The rook then steps |
| --- | --- | --- |
| Rank play | next to the rook on the rook's rank, towards the cage's corner | along its file (a rank is removed) |
| File play | next to the rook on the rook's file, towards the cage's corner | along its rank (a file is removed) |

If the rook is on an edge line when phase three starts, the position decides
and the decision is kept: on an edge file our king cannot reach the target on
the rook's file, so it is rank play; on an edge rank it is file play. Daniel's
example: White Ka5, Ra6 v Black Kb7, White to move, is rank play with the
target b6.

## As implemented

`src/krk/quarter_fixed_play.rs`, run with `krk_daniel --quarter-fixed-play`.
Phases one, two, four and five and 3.1 Shrink are the quarter-board method
unchanged. 3.2 Shrink with king and rook and 3.3 Move aside use only the
target of the chosen play. 3.4 Approach is unchanged in the literal reading.
`KRK_FP` selects labelled diagnostic variants: `r` / `f` choose rank / file
play wherever the player may choose (without them both choices are measured);
`n`, `w`, `o` change 3.4 as described below.

## Results

All 175,168 legal starts, every permitted choice and Black reply.

| Variant (`KRK_FP`) | Starts that always mate | Longest | Mean |
| --- | ---: | ---: | ---: |
| Literal 3.4, either play | 8,168 | (fails) | |
| Literal 3.4, rank play (`r`) or file play (`f`) | 12,072 | (fails) | |
| 3.4 nearer (`n`), rank or file play | 112,256 | (fails) | |
| 3.4 walk with orthogonal steps (`o`), rank or file play | 110,292 | (fails) | |
| **3.4 walk (`w`), rank play (`wr`) or file play (`wf`)** | **175,168** | **36** | **25.170** |
| 3.4 walk (`w`), the slower choice at every start | 175,168 | 36 | 25.702 |
| Quarter-board method (two targets) | 175,168 | 36 | 25.038 |

Rank play and file play give the same numbers, as the board's diagonal
symmetry requires. The longest start is the same as now: White Kb1, Rd3 v
Black Ke1.

Daniel's example, White Ka5, Ra6 v Black Kb7, starts 1.Kb5 (3.3 Move aside,
the target b6 is attacked) and takes at most 16 moves with `wr`, against 17
with the quarter-board method. White Kb2, Rc3 v Black Kd4 takes at most 24
moves in all three.

## The gap (proposed correction, not agreed)

With one target, 3.4 Approach as written allows a step away from it, and
nothing but 3.4 lies on the endless lines. Rank play, White Ka1, Rb2 v Black
Kc3, White to move, target c2:

| Move | White | Black |
| --- | --- | --- |
| 1 | Ka2 | Kd3 |
| 2 | Ka1 | Kc3 |

and the position repeats. With two targets every 3.4 step approaches one of
them; with one target, one of the two steps leads away.

Diagnostic readings of 3.4 for one target:

- **`n`: any guarded king step nearer to the target.** Fails without a move.
  Rank play, White Ka2, Rb3 v Black Kc2, White to move, target c3: the only
  nearer square, b2, is attacked by Black.
- **`w`: walk round the rook.** Our king steps, keeping the rook guarded, along
  the shortest way round the rook to a square at king distance one from the
  target, over squares next to the rook that Black does not attack. In the
  position above it plays 1.Ka3. Mates from every start.
- **`o`: as `w` with orthogonal steps only.** Fails.

Measured on branch `codex/krk-half-magic`; the commit adding this record
contains the measured source.
