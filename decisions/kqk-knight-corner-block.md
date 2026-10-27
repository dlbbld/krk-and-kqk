# A queen a knight's move from the corner makes no cage

Decided by Daniel on 2026-10-25, for KQK quarter-board and KQK knight approach.
It was proposed as FC2 in the forbidden-cage proposal of the review exchange,
as preparation for the shared cage naming. The measurements are repeated here.

## Change

The two methods had a separate term, **forbidden cage** ("a cage of six
squares"), and ten rules repeated "excluding the forbidden cages". The term is
gone. The cage definition itself now excludes those blocks, with the same
wording in both methods:

> We call such a block a **cage** when Black's king occupies a square of the
> block that is not on the queen's rank or file, our king is outside the
> whole block, and the queen is not a knight's move from the block's corner.

A block from the queen to a corner has six squares exactly when the queen is
a knight's move from that corner (2×3 or 3×2; all 196 queen-corner blocks
checked). So the definition excludes the same blocks as before, and such a
block can only stand in a corner.

- KQK quarter-board: the exclusion is removed from B1, the phase-two entry,
  A1, R1, R2 and L2.
- Knight approach: the exclusion is removed from C1, K1, K2 and F3. Phase one
  now reads "Enter if: there is no cage" with exit state "a cage".
- The explanations keep the stalemate reasoning and the corner pictures,
  under "The queen is never a knight's move from the cage's corner" and
  "The queen a knight's move from the corner".
- KQK half-board keeps its own exclusion (B1, FR1/FF1). Replacing it with this
  definition fails 152 starts (proposal FC4). The optional FR1/FF1 rewording
  is left for later.

## Code

- `src/kqk/quarter.rs`: `cage()` now excludes six-square blocks, and the five
  separate `files * ranks != 2` filters are removed. R2's filter becomes the
  `cage()` test it stood for.
- `src/kqk/knight_approach.rs`: `cage_excluding_forbidden` is renamed `cage`;
  its logic was already this definition.
- Tests and `tools/checks/exit_state_check.py` use the new names and wording.

## Verification

Before: build `041c1462a97adcf7`, from the source at `7c669d7`. The six KQK
source files are byte-identical at `18be36b`, whose own runtime identity is
`5f72c4c0a7730089` (it changed only KRK files). After: build
`9e0f48f0949b9428`, the committed source of this change. `tools/checks/graph_relabel_check.py` with no label mapping:

| Graph | Positions | Moves | Before SHA-256 | After SHA-256 | Result |
| --- | ---: | ---: | --- | --- | --- |
| KQK quarter-board | 293,848 | 2,119,880 | `f227cd04…87d6cd` | `1aeb1f36…07d9f` | identical |
| KQK knight approach | 193,772 | 1,764,832 | `7421a48e…9ad8f` | `2f7e5eac…16c21c4` | identical |
| KQK half-board (control) | 202,852 | 1,141,176 | `97d0b162…be7e` | `97bb21c7…876df` | identical |

Every position, move, Black reply, successor and rule label is unchanged. Full
hashes are in [`evidence/kqk-knight-corner-block/`](evidence/kqk-knight-corner-block/).
The SHA-256 values differ only because the build identity is part of the
export header.

Audits: KQK quarter-board 144,508/144,508 starts mate, longest 37, mean
15.537492734; knight approach 144,508/144,508, longest 33, mean 15.516566557.
The exit-state check and the skipped-condition check pass on the new graphs.
The choice-count check, the document gates and all Python and Rust tests pass.

Six-square blocks occur only in starting positions, 464 in each method. Phase
zero handles them in KQK quarter-board; in knight approach, phase zero or C1
does. They never arise later in play, so no entry test or "if there is a cage"
continuation can read differently.

`tools/checks/explicit_continuations_check.py` reported no continuation
problem in any method, but an overall FAIL. The cause was one stale assertion,
already present before this change: after the `55bb4d3` renumbering, its KQK
half-board body-symmetry control still expected the pair FR5/FF5 instead of
the straight check FR4/FF4, and that also failed the aggregate old-FR4
control. The real mutations were detected. The assertion was corrected in the
corner lock-square change, and the checker passes.
