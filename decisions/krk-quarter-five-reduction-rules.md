# Quarter-board: five reduction rules

Development adoption, 2026-10-12. Source **`ed05c9b06ff01c97`**.

The retained instruction hash identifies the wording used for this check.
The subsequent documentation edit replaces phase introductions with short
"Enter if:" conditions, relying on prerequisites established by earlier
phases; move rules and continuations are unchanged.

The former long R2 becomes four short rules after R1 Shrink:

- **R2 Restore the cage:** the unique rook move after the cage was lost.
- **R3 Reach a shrink target:** our king reaches a target, then continues
  directly with R2 after every Black reply.
- **R4 Move aside:** our king moves around an attacked adjacent target.
- **R5 Approach a shrink target:** our king approaches a nearer target,
  retaining either target when their distances tie.

The two shrink targets are defined once: the squares next to the rook towards
Black, one on its rank and one on its file. These are the two existing targets,
not all four orthogonal neighbours of the rook. R4 and R5 keep guarding the
rook and restart R1. Daniel explicitly approved R2 using R1's phase-four exit
when the restored cage is a rank or file cage.

R3 puts our king on a rook wall, so the cage is temporarily lost. The
implementation remembers only that R2 must follow, rather than remembering
the previous cage area. Restoration always produces a smaller cage and is
unique in **all 1,392 reachable restoration states**.

## Verification

Before adoption, an independent reclassification of the guarded-cage baseline
found **zero move-set differences** under the proposed order. The complete
[instruction checker](../tools/checks/krk_quarter_five_reduction_rules_check.py) then derived
the new rule choices independently and compared them with the updated runtime.
It checks every White move, complete Black reply set and remembered successor,
and recomputes the universal longest-line bounds.

| Result | Count |
| --- | ---: |
| Legal starts / starts guaranteed to mate | 175,168 / 175,168 |
| Reachable states | 180,048 |
| Permitted White choices | 531,016 |
| Black-reply and terminal edges | 2,617,336 |
| Longest line | 33 White moves |
| Mean of each start's longest line | 24.262331019 |
| R2 restoration states, each with exactly one move | 1,392 |
| R3 target-arrival states | 1,080 |
| R4 moving-aside states | 360 |
| R5 target-approach states | 1,600 |

The ordinary phase maxima remain 2 moves for connection, 2 for cage building,
27 for reduction, 12 for the final cage and 2 for finishing. The separate
mating task takes at most 3 White moves. Phase maxima are not additive.
The [retained results](evidence/krk-quarter-five-reduction-rules-results.json) record
the source, executable, instructions and checker identities.

All **60 Rust tests passed under Ubuntu/WSL**, using the separate
`target/wsl-tests` build directory. Formatting and Clippy passed. Native Windows
release compilation succeeded, but Smart App Control blocked execution of the
new Windows binary (error 4551). The exhaustive graph check therefore used the
WSL executable; Windows security settings were preserved.

## Completion and reproduction

R1 and R2 now explicitly advance to phase four when their rook move creates
a rank or file cage. The general completed-Result check remains for other
cases, including a cage created by Black's reply to B4 and final-cage completion
in FR2/FF2. This change does not unify phases four and five's rank/file wording.

This record describes source `ed05c9b06ff01c97`, an intermediate working tree
before the non-crossing R1 adoption, not retained as an exact Git commit. The
combined adoption at `3a06eab` has a different identity and is not a reproduction.
Keep the recorded evidence identities; the exact source cannot currently be
recovered from Git history. The checker's pin records scope and does not supply
the missing snapshot. For today's rules use
`tests/evidence_harness.py` and `krk_daniel --quarter audit`.

Commands recorded for the original working tree (not a currently available
historical checkout; the checkers were then under `review/`):

```text
python review/krk_quarter_five_reduction_rules_check.py
```

For the approved Ubuntu/WSL fallback, run from the repository's Linux path:

```sh
cargo build --release --bins --offline --target-dir target/wsl-tests
python3 -c "import sys; from pathlib import Path; sys.path[:0] = ['tools', 'review']; import method_tools; method_tools.executable = lambda method: Path('target/wsl-tests/release/krk_daniel').resolve(); import krk_quarter_five_reduction_rules_check as check; check.main()"
```

The checker verifies the producer's source identity before accepting its graph.
This is development evidence, not a completed publication-gate review.
