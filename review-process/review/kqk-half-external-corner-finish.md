# KQK half-board external corner-finish review

Reviewed instruction/controller commit: `57ac47396505360b1d92bba6967f64d887116101`.
Final corner-checker commit: `dff0bb68c0f0d3748450b3a24d39f692db327be4`.
Runtime source identity: `3dff09a0c66ff190`. Date: 2026-10-23.

## CF1 — Phase zero delegates a complete finish

Phase zero now contains Z1 (corner-opposition mate) and Z2 (perform the
external corner finish). The procedure exposes preparation P1–P4 and
mating M1/M2 separately. Examples and rotations are in the explanations,
not the bare rules. No extra ordinary phase or later startup rescan is added.

## CF2 — Final cage and the approved king step

The final cage is explicitly the corresponding corner rectangle with the
queen on a cage lock square, Black inside but off the queen's lines, and
our king outside. P1/P3 require that cage immediately after White's move.
P2 prepares the queen two diagonal steps inward from the remembered corner.
P4 uses the orthogonal movement Daniel specified: Kd7–d6 or Kd8–d7 in the
examples, reflected to every corner. After Black replies, retry P3.

P1 and P3 have identical bodies at separate continuation points, so P2
is not repeated after the king move. M1/M2 have identical bodies to the
knight approach mating rules. The ordinary half-board cage definition and
ordinary playing rules are unchanged.

## CF3 — Complete verification

All 832 phase-zero starts and all 1640 reached corner states match the
geometry/continuation model, with no move or reply differences. All
cage-lock moves establish a quiet final cage immediately. P4 gives exactly
one legal move in each of its 16 reached positions. The corner component
mates within nine White moves and has no threefold path on either turn.

The complete half-board graph independently replays correctly: all 144508
starts mate under every choice/reply, maximum 47, sum L(s) 2782948.
The other five complete graph payloads are unchanged. All 103 native
Windows Rust tests, 59 Python tests, continuation/terminal/marker checks,
document gates and instruction-only exports pass. Both supplied PGNs and
their four main/alternative lines replay to mate with matching labels.

## CF4 — Lasting extraction

The [adoption record](../../decisions/kqk-half-external-corner-finish.md)
retains the exact evidence and reproduction instructions. Standing
decisions are in PROJECT_DNA; the deferred task to copy the old quarter-board
corner preparation is superseded. The old research checker keeps its pin
and original contents; the new procedure has a separate checker.

This is code-aware implementation validation, not another blinded review
or human-practice evidence. No unapproved playing correction was adopted.
