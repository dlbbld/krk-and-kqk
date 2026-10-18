# KQK cage-knight: geometric cages and one mating phase

2026-10-19. Adopted at Daniel's explicit request.
Instruction, controller, tests and checker commit:
`a223dadf1f6d12508858c93ea9bbac1e244d3d5b`.
Runtime source identity: `8f1acaab1c065cbe`.
Before-change commit: `6f84f7a908cb99947e4afa616c5ff37cde7ade40`,
runtime source identity `ba105d44de275add`.

## Requested wording and controller changes

The cage definition is geometric. Remove "In a legal position", the
White-to-move/Black-to-move safety paragraphs and the persistence note.
The instructions still start with a legal White-to-move position.

C1 explicitly builds a valid cage by moving the queen to a guarded square
or a square not attacked by Black. K2 states the same local safety condition.
Keep the valid-cage requirement and every other existing condition in those
rules. In C2's continuation, replace "valid cage" with "cage". Any cage
formed after that move is valid: the queen stays on an edge, so one block
dimension is eight and the other is at least two, giving at least 16 squares.

The method's validity helper now combines the shared geometric rectangle,
our king outside it and size greater than six. Local filters implement C1
and K2 safety. K1, F2 and F3 prescribe knight-distance destinations, which
are not attacked by Black. K3 and F1 establish the final cage without bringing
the queen into capture range. No general safety check is added to the
playing instructions. Shared queen geometry and the other method controllers
are unchanged.

## Merged phase four: mate

The former phases four and five are one phase four, "mate", entered when
the final cage is present and with result checkmate. M1 is the old T1
king approach, used only if our king is not on the support mating square.
Keep the queen on its cage lock square, choose every closest available
outside king destination and continue with M1 after Black's reply.
M2 is the old M1 queen move to the fixed mating square. Thus a king already
on its target uses M2 immediately; arriving there makes M2 the next applicable
rule. Tied approach moves and required detours remain available.

The controller uses one `Mate` phase in place of `ReachSupport` and `Mate`.
Rule labels change from old T1 to M1 and old M1 to M2. Examples and current
tests use these names. Historical records and frozen instruction packets keep
their original names and bytes.

## Complete verification

The [graph results](evidence/kqk-cage-knight-geometric-and-mate/results.json),
[full continuation audit](evidence/kqk-cage-knight-geometric-and-mate/continuations.json)
and [identity receipt](evidence/kqk-cage-knight-geometric-and-mate/receipt.json)
retain the measured results. After only the requested label and phase mapping,
the graph payloads have identical SHA-256
`fd4670071f40aafc2309f6ed3de6e5e49cfecc723d6a67b73d4f458085133ccf`.
All 193,772 states and 1,764,896 reply edges agree: moves, replies, successors,
roots, failure flags and mating values are preserved. The independent
python-chess graph verifier confirms all 144,508 legal starts mate under
every permitted White choice and Black reply, with maximum 33 White moves.

All 33 cage-knight instruction tests pass in Ubuntu/WSL. These include
the distinction between an unsafe geometric cage and C1/K2's locally safe
destinations, checked across legal starts, and the merged M1/M2 finishing
behavior. All five methods pass the complete written-continuation audit,
including its negative controls. The six instruction-litmus tests, the
continuation-condition unit test, documentation link/dependency gate and
whitespace check also pass.

Rust builds and execution used Ubuntu/WSL; no native Windows Rust execution
is claimed. Python graph checks used Windows Python in UTF-8 mode.
The method's permitted play is unchanged. These are implementation and
exhaustive graph checks, not new isolated instruction-only reviews or
human-usability evidence. Existing frozen review packets remain unchanged.

## Reproduction and identity

Both runtime identities were reconstructed from their retained committed
source files. The adopted source, tests, instructions, graph checker,
continuation checker and verifier dependencies matched the adoption commit
at recording time, after CRLF-to-LF normalization.

Build each retained version using Ubuntu/WSL and export
`kqk_daniel --cage-knight graph` to `before.tsv` and `after.tsv`. From the
adopted checkout run:

```text
python -X utf8 -B tools/checks/kqk_cage_knight_geometric_check.py --before before.tsv --after after.tsv --before-source ba105d44de275add --output results.json
CARGO_TARGET_DIR=target/wsl-tests cargo test --release --test kqk_instructions
python -X utf8 -B tools/checks/explicit_continuations_check.py --binary-dir target/wsl-tests/release --output continuations.json
```

The dedicated graph checker normalizes only the two requested rule labels
and the old `ReachSupport` memory. It compares every resulting row through
its SHA-256 and count, then independently verifies all new graph moves,
Black replies and universal mating values with python-chess. The continuation
checker is updated for the merged M1/M2 rules, C2's geometric condition and
the already adopted geometric KRK quarter-board definition. Its negative
controls remain enabled. Python's UTF-8 mode is necessary on this Windows
host: the initial default-encoding invocation could not read a UTF-8 document.
