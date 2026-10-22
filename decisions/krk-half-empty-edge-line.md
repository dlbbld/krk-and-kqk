# KRK half-board: explicit empty-edge-line preparation

2026-10-22. Adopted at Daniel's request.
Instruction/controller/checker/prompt commit:
`466fd36503f66a364489a86a2e990cea4c30c8b0`.
Runtime source identity: `fab13dcd5023f317`.
Before-change source commit: `7446596`, runtime `cb118d80c3a47924`.

## Requested wording

The words now define **empty edge line** as one of rank 1, rank 8, the a-file
or the h-file, with neither king standing on it. Remove the examples of
non-edge lines; no separate statement about corner inclusion is added.

B2 is **Enter an empty edge line**:

> If the rook is not on an empty edge line and can move to an empty edge line
> where the black king does not attack it, play it - Then after any Black
> move, continue with B1.

Only KRK half-board is adapted here. Other methods remain for Daniel's
subsequent wording discussion. All original independent-review inputs stay
frozen.

## Controller alignment and complete comparison

The controller uses the same empty-line geometry, now without a separate
corner exclusion. It explicitly requires at least one permitted B2 move
before selecting B2; otherwise the existing ordered preparation continues.
Its displayed B2 label matches the new instruction title.

The [committed checker](../tools/checks/krk_half_empty_edge_line_check.py)
compares every before/after graph record, ignoring only the runtime header
and the requested B2 title change. Nodes, roots, failures, values, White
choices, Black replies, successors and remembered state are identical in
both core and optional-switch play.

| Method | Legal starts | States | Reply/terminal edges | Maximum White moves |
| --- | ---: | ---: | ---: | ---: |
| Core half-board | 175,168 | 241,840 | 1,097,816 | 47 |
| Optional switches | 175,168 | 241,040 | 1,078,360 | 31 |

In each graph the checker independently derives all candidates in the 2,864
B2 states with python-chess legality and the four-line definition: all 8,224
White choices agree. Every one of the 10,872 rook-in-corner states is already
on an empty edge line. Thus the removed corner exclusion did not distinguish
a move in legal method play. No additional playing correction is needed.

The [retained result](evidence/krk-half-empty-edge-line/results.json) stores
the graph payload digests and source identities. Its checker LF SHA-256 is
`01bcc502d1aa49b04d1c6c87589c5d9db988e46764fbcee51c5fb0954b11eb5a`.
Both runtime identities were reconstructed from committed source blobs, the
current source matched the adopted commit, and the committed checker bytes
matched the measured hash before recording this evidence. Full exported
graphs are reproducible scratch artifacts, not retained permanent evidence.

The [fresh marker-count snapshot](evidence/krk-half-empty-edge-line/move-choice-counts.json)
binds the existing 61 instruction markers to the new runtime identity. All
six method/optional graphs have identical rule-count distributions, examples,
state counts and edge counts to the original marker snapshot. That original
snapshot and its old source identity remain unchanged.

Native Windows release builds and all nine relevant Rust tests pass: four
library tests and five half-board instruction tests. The six instruction-litmus
and three continuation-condition checks pass. KRK half-board's continuation
text still agrees with its recorded table. Formatting, the document/dependency
gate and whitespace checks pass. Windows security settings are unchanged.
This is complete graph equivalence, not a new blind review, human practice
assessment or separate fresh draw-history measurement.

## Future independent-review prompts

Daniel required that an AI report a genuine instruction gap as a failure,
instead of supplying an inferred missing instruction. The current initial
review template and publication policy now say that documenting an invented
repair is insufficient. Report the affected position/rule, preserve partial
code, and distinguish an instruction gap from ordinary rule inapplicability.
Old supplied prompts and received artifacts remain unchanged; no new packet
or reviewer run is claimed here.

## Reproduction

Build the before source and export `--half graph` and `--half-optimized graph`
as `before.tsv` and `before-optimized.tsv`. Build the adopted source and
export the corresponding `after.tsv` and `after-optimized.tsv` into the same
scratch directory. Then run:

```text
python -X utf8 -B tools/checks/krk_half_empty_edge_line_check.py --directory target/empty-edge-line-2026-10-22 --before-source cb118d80c3a47924 --output target/empty-edge-line-check.json
python -X utf8 -B tools/checks/move_choice_counts.py --verify-only decisions/evidence/krk-half-empty-edge-line/move-choice-counts.json
```
