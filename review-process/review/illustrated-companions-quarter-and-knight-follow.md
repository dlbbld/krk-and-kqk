# Review of the KRK quarter-board and KQK Knight Follow illustrated companions

Reviewed commit `431dc6c7b54ba54bde6463589fdc2810cc89629f`.
Runtime source identity `acfe184fda388108`.

## Findings

### IC-1 — Knight Follow inversion captions omit the same-corner condition

In both short cases on PDF page 8, the caption says phase three starts
because no safe queen move can make the cage smaller. Rule 2.1 requires a
smaller valid cage **with the same corner**. That qualifier explains why
the inversion itself can shrink the cage without qualifying for phase two.
In the edge-rank example, 1.Qd3 safely changes a 40-square h8 cage into a
15-square h1 cage. In the edge-file example, 1.Qc4 changes a 40-square h8
cage into a 15-square a8 cage. Add the same-corner condition to both PGN
captions and rebuild the guide and PDF.

### IC-2 — Quarter-board diagram legend misdescribes the one-move mates

The legend says mating diagrams show the board after White moves. The two
5.R1 and 5.F1 entry diagrams on PDF page 13 show the starting position
with an orange arrow for 1.Rc1# and 1.Ra3#, respectively. This format
shows how to play the move and agrees with the local card captions.
Qualify the legend so readers know that a one-move entry case shows the
position before mate. The same PDF legend calls the green ring a king
approach or waiting target, but 4.R2 and 4.F2 also use it for the rook
target. Describe it as the target for the illustrated rule.

### IC-3 — Knight Follow overview makes the phase-two shrink sound mandatory

The plan on PDF page 1 says that one maximum shrink makes the first cage
smaller. Phase two can be skipped, as both inversion cases demonstrate.
Use the method's existing Plan of play wording, which specifies a single
shrink if the cage can be made smaller. In the explanation of phase
three, keep the corner finish and edge inversions ahead of the general
description of restoring or following at knight distance.

### IC-4 — Optional illustration of the Knight Follow king detour

The examples show a diagonal step and a step along a shared line. None
shows the 4.1 case in which the diagonal enters the final cage. The method
already provides a compact starting position, with Ke8/Qd7 against Ka8
(`k3K3/3Q4/8/8/8/8/8/8 w - - 0 1`). The diagonal d7 enters the cage, so
the king plays Ke7. The production replay accepted the complete five-move
line 1.Ke7 Kb8 2.Kd6 Ka8 3.Kc6 Kb8 4.Kb6 Ka8 5.Qb7#. This is an optional
teaching example for the geometric exception in 4.1.

## Verification

- The combined checker passed under WSL for all 26 illustrated games and
  rejected a deliberately false rule label. The reviewed subset comprises
  eight quarter-board games with 55 White choices covering 29 rule or step
  labels, and four Knight Follow games with 37 choices covering all 12 rules.
- All 14 quarter-board and nine Knight Follow PDF pages were rendered and
  visually inspected. Fresh builds in an ignored directory reproduced both
  Markdown files and all SVGs byte-for-byte. Both PDFs rendered identically
  at 90 dpi, though the rebuilt PDF bytes differed.
- These are companion findings. The review found no playing instruction
  or controller change to propose.
