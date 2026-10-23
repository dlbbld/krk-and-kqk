# KQK half-board: geometric cages and explicit B1 choices

2026-10-19. Adopted at Daniel's explicit request in
`42551ce16150b8cd7b4011b242f74a05338f2e65`.
Before-change commit: `6148e366f42da881ec4e8b593726e6ba7d615173`.
Runtime source identity before and after: `8f1acaab1c065cbe`.
No production source changed.

## Requested wording

Remove the turn-dependent capture paragraph from the cage definition.
Rank and file cages are geometric on either turn. B1 now explicitly
considers queen destinations not attacked by Black's king or guarded by
our king, retaining the existing corner and neighbouring-corner exclusions
before finding either axis's minimum.

Copy KRK half-board's three cases word for word: only rank cages can be
made, only file cages can be made, or both types can be made. Choose each
available axis's own smallest cage, allowing either minimum when both
types are available. Preserve every tie and the continuation to phase two
after Black replies. The explanation distinguishes eligible move types
from cages coexisting in a position. Do not copy the rook-specific claim
that a B1 move changes only one coordinate: the queen can move diagonally.

FR1 and FF1 are unchanged. Their unattacked-destination conditions and
existing corner exclusions remain. Phase-zero finishing, checking, approach
and waiting instructions are also untouched.

## Fit with the controller

The existing `cage` helper delegates to geometric `half_board_cage` and has
no turn argument. B1's `prepare` already filters for safety and both existing
corner exclusions, then minimizes each axis separately, unions the results
without duplicate moves and leaves the playing axis open. Thus the text
now states the decomposition the controller already implements; no new
safety rule or playing choice was introduced.

The three case bullets were compared with KRK half-board and match exactly.
FR1 and FF1 were compared with the prior committed document and match
exactly. Runtime files, instructions, tests and the continuation checker
matched the retained adoption commit after CRLF-to-LF normalization at
recording time.

## Validation

All 13 KQK half-board instruction tests pass in Ubuntu/WSL, including
corner exclusions, axis choice and held-axis continuation checks. The six
instruction-litmus tests, documentation gate and whitespace check pass.
The full written-continuation audit passes for all five methods and all
negative controls. For KQK half-board it checks 1,139,752 nonterminal reply
edges with no continuation gaps and no document or ending-rule problems.

The [complete audit](evidence/kqk-half-geometric-cage-and-b1/continuations.json)
and [receipt](evidence/kqk-half-geometric-cage-and-b1/receipt.json) retain the
results and exact identities. Because neither production source nor playing
choices changed, this record claims no new independent full-game legality
measurement. Previous exhaustive evidence remains identified by its original
source versions.

## Reproduction

```text
CARGO_TARGET_DIR=target/wsl-tests cargo test --release --test kqk_half_instructions
python -m unittest discover -s tests -p test_instruction_litmus.py
python -X utf8 -B tools/checks/explicit_continuations_check.py --binary-dir target/wsl-tests/release --output target/kqk-half-geometric-continuations.json
python tools/doc_gates.py
```

The Rust command uses Ubuntu/WSL. No native Windows Rust execution is claimed.
These are alignment and regression checks, not a fresh isolated instruction-only
review or human-practice evidence. Frozen review packets and previous
measurements are unchanged.
