# KQK quarter-board: geometric cages and aligned mating rules

2026-10-19. Adopted at Daniel's explicit request, including his subsequent
clarifications of R2's continuation and strict boundary.
Instruction, source, test and checker commit:
`85961a016306e1829f74cee1a95285488c54b587`.
Runtime source identity: `5aea58a16fad4193`.
Before-change commit: `43fa510523979a2a0052727522b3646a1e87161d`,
runtime identity `8f1acaab1c065cbe`.

## Requested adoption

Remove the White-to-move/Black-to-move protection paragraphs and persistence
note from the cage definition. The base cage helper is geometric. B1,
phase two's entry and A1, R1 and R2 explicitly require a guarded queen
destination or a destination not attacked by Black. Preserve the forbidden
six-square cage exclusions, existing minimum choices, all ties and the
other conditions and continuations. B1 still permits any eligible cage;
A1 and R1 retain their existing minimum selection.

L1 and L2 already state their own safety requirements. L1 already checked
locally in the controller; L2 inherited its filter from the cage helper.
L2 now checks it locally too, matching its unchanged playing instruction.
This is implementation alignment, not an additional playing condition.
The shared queen geometry and other method controllers are unchanged.

In phase five, M1 is the king approach, conditional on our king not already
occupying the support mating square. It keeps every closest available outside
destination and continues with M1 after Black replies. M2 is the fixed queen
mate formerly named M1. Phase five and the finishing squares are unchanged.

## R2 clarification and geometric consequence

Daniel clarified that R2 continues with R1, not phase one. Checking his
proposal to remove "preserving the cage" found a boundary case:

```text
8/8/8/8/8/8/3k4/KQ6 w - - 0 1
Ka1/Qb1 against Kd2: Qb2+ is legal, guarded and does not cross Black's rank.
```

Qb2+ lands on that rank and loses the cage. The existing method instead
uses R4 Ka2 to keep supporting b2. Codex prominently proposed R2's explicit
"without reaching or crossing Black's rank or file" condition, and Daniel
accepted that wording. The all-eight-symmetry regression retains the same
R4 move and rejects Qb2+ under R2.

With this strict boundary, a one-square orthogonal queen move towards Black
shrinks one extent of the existing rectangle. The resulting rectangle is
a subset, so our king remains outside it. Black stays strictly inside
because the queen neither reaches nor crosses either Black line. Thus the
geometric cage condition is a consequence rather than a separate player
test. The redundant cage filter is removed from R2's code as well as its
wording. An exhaustive Rust test checks cage preservation for all R2 moves
selected across legal phase-three placements. The no-reaching condition
does not apply to L1/L2, which retain their allowed line-landing moves.

## Source and reproduction

Both runtime identities were reconstructed from the exact retained commits,
and the adopted runtime files matched the checkout after line-ending
normalization. Build each version with Ubuntu/WSL and export
`kqk_daniel --quarter graph` to `before.tsv` and `after.tsv`.

```text
python -X utf8 -B tools/checks/kqk_quarter_geometric_check.py --before before.tsv --after after.tsv --before-source 8f1acaab1c065cbe --output results.json
CARGO_TARGET_DIR=target/wsl-tests cargo test --release --test kqk_quarter_phases --test kqk_quarter_reduction --lib
python -X utf8 -B tools/checks/explicit_continuations_check.py --binary-dir target/wsl-tests/release --output continuations.json
```

The new graph checker normalizes only the requested mating-rule labels,
old M1 to M2 and old M2 to M1. All other node and edge fields must agree.
It then independently verifies the adopted graph's White moves, complete
Black replies, successor boards, terminal mates and universal mating values
using python-chess. Historical measurements and frozen instruction-only
review packets keep their original wording and rule names.

## Complete verification

The [graph results](evidence/kqk-quarter-geometric-and-mating/results.json),
[continuation audit](evidence/kqk-quarter-geometric-and-mating/continuations.json)
and [identity receipt](evidence/kqk-quarter-geometric-and-mating/receipt.json)
retain the measurements and file identities. After only the M1/M2 label
mapping, the graph payload SHA-256 is identical:
`2213af2bc1c3a6fa82973509e9b67e130513bd95a73ea8f19c8d80a3c8ef0a52`.
All 293,128 position-and-method states and 2,118,256 reply edges agree,
including moves, replies, successors, memory, roots, failure flags and values.

The independent python-chess replay and universal-value computation passes
all 144,508 legal starts under every permitted White choice and Black reply.
The maximum remains 37 White moves. The equality also preserves the prior
method's permitted lines; this run does not claim a new separate history-based
threefold measurement.

All 21 relevant Rust tests pass: four library tests, six phase tests and
eleven reduction tests. These include geometric cages, all eight orientations
of the strict R2 boundary, exhaustive R2 cage preservation and M1/M2 finishing.
All five methods pass the complete continuation audit and its negative controls.
For this method, 2,117,144 nonterminal reply edges are checked, including
16,392 conditional-continuation edges, with no gaps, text problems or endings
that fail to end. The six instruction-litmus tests, continuation-condition
unit test, documentation gate and whitespace check also pass.

Rust builds and tests used Ubuntu through WSL; no native Windows Rust execution
is claimed. Python replay used Windows Python in UTF-8 mode. At recording time,
both runtime identities were reconstructed from their retained commits and
the measured instructions, source, tests, checkers and verifier dependencies
matched the adoption commit after CRLF-to-LF normalization. The receipt records
LF artifact hashes and both the original and stored JSON hashes. Large graph
exports remain reproducible from the retained commits and are identified by
their raw hashes rather than committed as data.

These checks establish implementation agreement and unchanged permitted play.
They are not new isolated instruction-only reviews or human-practice evidence;
the publication-readiness gate remains in force.
