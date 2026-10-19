# KRK quarter-board: R3 as a complete two-move manoeuvre

2026-10-20. Adopted at Daniel's explicit request after discussion of the
independent review's restoration-memory failure.
Instruction, controller, tests and checker commit:
`c0054b68d65d974de3816772775a48009030566d`.
Runtime source identity: `01a53fb57392c40c`.
Before-change commit: `a91bdca77ffb6279874d88dd9f269ef081852f67`,
runtime source identity `5aea58a16fad4193`.

## Accepted instruction

Remove standalone R2. Keep R1, R3, R4 and R5 numbering. R3 selects the following
complete manoeuvre if our king can move to a shrink target:

1. Move our king to the shrink target.
2. After Black's reply, play the only rook move to a guarded square that
   re-establishes the cage.

If the rook move creates a rank cage or a file cage, then after Black's reply
proceed to phase four. Otherwise, after Black's reply continue with R1.
These are the former R3 and R2 moves and the former R2 continuation, presented
as one committed action. The player remembers the pending second step rather
than interpreting when the cage "was lost". No historical cage-existence check
or phase-entry check intervenes between the two moves.

## Implementation and checking

The controller's former `restore_cage` bit becomes `r3_rook_pending`, with the
same lifetime: set by the king step and cleared by the compulsory rook step.
The former R2 action is represented internally by `Rule::R3Rook` and labelled
R3.2 in CLI/game output. It is part of R3, not another selectable instruction.
Its legal-move, guarded-square and geometric-cage filters are unchanged.
The first step's label is R3 Shrink with king and rook. No other controller
or shared mechanics are changed. Explanations, examples and implementation
guidance use the manoeuvre, and the stale implementation-guide statement that
guarding belongs inside the cage definition is aligned with the already
approved geometric definition and local guarded destinations.

The continuation checker recognizes R3.2 as a numbered step belonging to the
document's R3. R3 must lead to R3.2; the latter retains the conditional exit
after the rook move. A graph geometry check verifies the king step, guarded
rook restoration and uniqueness. Negative controls reject restarting the king
step instead of completing the rook step, and reject a rook-step label that
hides another king move. Existing conditional-inversion controls remain.

The existing all-eight-orientation regression checks every Black reply for
five R3 positions, now including Grok's Kc4/Rc3 against Kb1 restoration witness.
It checks the pending rook action despite the absent cage, the unique restoring
move, a smaller resulting cage and the following continuation. The separate
guarded-restoration test still excludes the capturable alternative.

## Recorded verification

The [graph result](evidence/krk-quarter-r3-maneuver/results.json),
[continuation audit](evidence/krk-quarter-r3-maneuver/continuations.json) and
[recording receipt](evidence/krk-quarter-r3-maneuver/receipt.json) retain the
results and exact identities. At recording time both runtime identities were
reconstructed from their retained Git blobs, and the checkout's runtime
sources, instructions, tests and checking dependencies matched the adopted
commit after CRLF-to-LF normalization. The receipt records LF file hashes
separately from runtime identities and Git commit identifiers.

The before/after graphs contain 180,048 nodes and 2,603,496 reply edges.
After only the accepted name mapping, their complete payload SHA-256 is
`2086915bd124c7e19f26b502ab9dfbb12c93e49e2bcf5eb3e2e08e3bbfe40513`:
zero differences in moves, choices, successors, method memory or values.
Independent python-chess replay confirms all 175,168 legal starts mate under
every permitted White choice and legal Black reply, with maximum 36 White
moves. This reproduces the preceding controller's play.

The continuation audit passes for all five methods and its negative controls.
For KRK quarter-board it checks 2,559,304 nonterminal reply edges with no
current-wording gaps. R3 geometry is checked on 5,280 reply edges and R3.2 on
6,632, with no manoeuvre errors. The latter's conditional continuation has
88 exits to phase four and 6,544 restarts at R1. Inverting the conditions
flags all 42,112 conditional edges as expected.

All 18 relevant Rust tests pass in an Ubuntu/WSL release build, as do three
Python continuation-condition tests and six instruction-litmus tests. Native
Windows Rust execution remains unvalidated because of the existing Smart App
Control limitation; Windows security settings were preserved.

## Reproduction

Build each retained source version with Ubuntu through WSL and export
`krk_daniel --quarter graph` as `before.tsv` and `after.tsv`. From the adopted
checkout run:

```text
CARGO_TARGET_DIR=target/wsl-tests cargo test --release --test quarter_instructions --lib
python -X utf8 -B tools/checks/krk_quarter_maneuver_check.py --before before.tsv --after after.tsv --before-source 5aea58a16fad4193 --output results.json
python -X utf8 -B tools/checks/explicit_continuations_check.py --binary-dir target/wsl-tests/release --output continuations.json
python -X utf8 -m unittest discover -s tests -p test_continuation_conditions.py
python -X utf8 -m unittest discover -s tests -p test_instruction_litmus.py
```

The new graph checker permits only the two accepted label changes and the
memory-field rename before requiring identical complete graph payloads. It
then independently verifies moves, complete Black replies, successors, terminal
mates and universal mating values using python-chess. Exact source identities
and committed artifacts are checked when the evidence is recorded.

This adoption does not edit the original independent-review packets or either
reviewer's frozen selector and measurements. Historical research checkers keep
their original pins and rule names. These implementation checks are not a new
blind instruction-only review or evidence about human practice.
