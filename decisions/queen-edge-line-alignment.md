# Queen methods: shared empty-edge-line preparation

2026-10-22. Adopted at Daniel's request, including his explicit clarification
to keep the queen-specific B2 continuation.
Instruction/controller/test/checker commit: `c1e0408`.
Runtime source identity: `4dcfaaa6a4cb8464`.
Before-change source commit: `98031ad`, runtime `fab13dcd5023f317`.

## Shared wording and the retained algorithm difference

KRK half-board, KQK half-board and KQK quarter-board now have the same
empty-edge-line definition: one of rank 1, rank 8, the a-file or the h-file,
with neither king standing on it. No separate corner-inclusion or non-edge
examples are needed.

B2's title and move-selection wording are identical after substituting queen
for rook. The queen methods have identical full B2, B3 and B4 paragraphs.
B3 moves to a corner when the queen is not already in one; B4 moves to
another corner. Both continue with B1 after Black's reply. KQK quarter-board
therefore has 18 rules rather than 17, with B1 unchanged.

The continuations differ between rook and queen, as Daniel explicitly
confirmed: after queen B2 and Black's move, proceed to phase two if there is
a cage, otherwise continue with B1. KRK B2 continues with B1. For example,
Kb1/Qd7 against Kc3 permits B2 Qh3; Black's Kb4 creates a cage, so the queen
method proceeds to phase two. Replacing its continuation with the rook's
would change which rule supplies the next White move. That change was not
requested or adopted.

## Controller, model and guide alignment

Both queen controllers explicitly require an available unattacked move to
an empty edge line for B2; their separate corner exclusions are removed.
KQK half-board's displayed B2 title is aligned. KQK quarter-board adds B4
to its enum and registry, labels existing corner-to-corner preparation B4,
and retains the same successor memory, B1. Its noncorner preparation stays
B3. The author-side document model and continuation table recognize that
split, and the implementation guide lists B1–B4. This is not a new blind
independent derivation; historical model/checker snapshots remain in Git.

## Complete before/after comparison

The [committed comparison checker](../tools/checks/queen_edge_line_alignment_check.py)
requires every record in both full graphs to agree. Only the source header,
half-board B2 title and quarter-board B3-to-B4 label on existing corner
positions are normalized. Every position, root, failure status, allowed move,
reply, successor, remembered continuation and longest-line value agrees.

| Method | Legal starts | States | Reply/terminal edges | Maximum White moves | Sum of root lengths |
| --- | ---: | ---: | ---: | ---: | ---: |
| KQK half-board | 144,508 | 202,836 | 1,141,168 | 47 | 2,782,956 |
| KQK quarter-board | 144,508 | 293,128 | 2,118,256 | 37 | 2,244,404 |

The checker also derives the complete B2–B4 choices independently using
python-chess legality and the literal edge/corner definitions:

| Method | B2 states / choices | B3 states / choices | B4 states / choices |
| --- | ---: | ---: | ---: |
| Half-board | 168 / 1,032 | 272 / 512 | 16 / 32 |
| Quarter-board | 168 / 1,032 | 368 / 696 | 24 / 48 |

All sets match. Static checks require identical edge definitions across the
three documents, identical queen B2–B4 blocks, and matching rook/queen action
wording after the piece substitution. The confirmed queen continuation is
the only B2 wording difference from the rook method.

The [retained results](evidence/queen-edge-line-alignment/results.json) contain
the identities, normalized complete graph digests and detailed counts.
Checker LF SHA-256:
`54748c8958a3ad79375cd197ce0514cb8b6cc211063c4285163cdbaed041ae4d`.
Both runtime identities were reconstructed from committed source blobs, the
adopted runtime files matched the checkout and the checker's committed bytes
matched the measured hash before recording the result. Full exported graphs
remain reproducible scratch artifacts.

The [refreshed marker snapshot](evidence/queen-edge-line-alignment/move-choice-counts.json)
records the six method/optional graphs at the new runtime. The new quarter-board
B3/B4 split does not create an always-one-move rule; the existing 61 instruction
markers remain correct. Original count snapshots and independent inputs are
unchanged.

## Validation and scope

Native Windows release builds and 31 relevant Rust tests pass: 13 half-board
instruction tests, seven quarter-board phase tests and 11 quarter-board
reduction tests. The new B4 regression checks all eight orientations, both
corner destinations and the remembered B1 continuation. Existing tests retain
the noncorner B3 case and the cage created by Black's B2 reply. The six
instruction-litmus checks, three continuation-condition checks and two graph
history controls pass. Both queen continuation text tables agree. Formatting,
document/dependency and whitespace checks pass; Windows security is unchanged.

No fresh draw-history or human-usability measurement is claimed. Complete
graph equivalence preserves the old play and values; old independent reviews
remain pinned to their original 17-rule packet. A fresh instruction-only
reading of the newly worded 18-rule quarter-board method needs a new packet.

## Reproduction

Build each retained source and export `kqk_daniel --half graph` and
`kqk_daniel --quarter graph` as before/after-half.tsv and before/after-quarter.tsv
in a scratch directory. From the adopted checkout run:

```text
python -X utf8 -B tools/checks/queen_edge_line_alignment_check.py --directory target/queen-edge-line-2026-10-22 --before-source fab13dcd5023f317 --output target/queen-edge-line-check.json
python -X utf8 -B tools/checks/move_choice_counts.py --verify-only decisions/evidence/queen-edge-line-alignment/move-choice-counts.json
```
