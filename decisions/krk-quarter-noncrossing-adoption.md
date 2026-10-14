# Quarter-board: adopted non-crossing R1

Adopted at Daniel's request on 2026-10-12. Source **`2fc49d89230d477f`**.

R1 now creates the smallest strictly smaller guarded cage without crossing
Black's rank or file. Its existing phase-four exit is unchanged. The
instructions and implementation both use that restricted candidate set before
selecting the minimum cage size. Cage size remains defined. No optional crossing
tip is added; Daniel rejected its complexity relative to its measured benefit.

The phase-three explanation describes the practical action: a non-crossing
shrink uses only one axis, and moving as far as possible along it while keeping
the cage selects the minimum. The phase-three bound is updated to 30 White
moves and the overall quarter-board bound to 36. R2 restoration and the other
rules retain their previously adopted move sets.

## Complete verification

The [independent instruction checker](../tools/checks/krk_quarter_noncrossing_adoption_check.py)
compares every White choice, complete Black reply set and remembered successor
with the production graph. It recomputes every universal longest-line value,
including phase and mating-task bounds, rather than trusting reported lengths.

| Result | Count |
| --- | ---: |
| Legal / mating starts | **175,168 / 175,168** |
| Longest line | **36 White moves** |
| Mean longest line | **24.956658750** |
| Reachable states | 180,048 |
| Permitted White choices | 528,616 |
| Black-reply and terminal edges | 2,603,496 |
| R2 restoration states, each with exactly one move | 1,392 |

Every state is resolved to mate, with no move gaps, stalemates, captures or
cycles. The phase maxima are connection 2, cage building 2, reduction 30,
final cage 12 and finish 2 White moves; the separate mating task takes at most
3. These individual maxima are not additive. Theoretical measurements ignore
move-clock draw rules. The mean is the mean of each start's longest permitted
line, not an observed average game length.

The full counts and bounds agree with the preceding
[non-crossing research](krk-quarter-noncrossing-shrink.md). The retained
[36-move game](evidence/krk-quarter-noncrossing-longest.pgn) illustrates the same rule
choices. [Adoption results](evidence/krk-quarter-noncrossing-adoption-results.json)
record the current source, executable, instructions, model and checker identities.

All **60 Rust tests pass under Ubuntu/WSL**, including minimum-selection and
rejected-crossing examples in all eight board symmetries. Formatting and
Clippy pass. Release compilation and exhaustive graph execution use the
approved separate `target/wsl-tests` directory. Native Windows Clippy
compilation passed; new native Windows executable execution is not claimed.
Windows security settings remain unchanged.

## Reproduction

With a usable native release executable:

```text
python ../tools/checks/krk_quarter_noncrossing_adoption_check.py
```

For Ubuntu/WSL, from the repository's Linux path:

```sh
cargo build --release --bins --offline --target-dir target/wsl-tests
cargo test --offline --target-dir target/wsl-tests
python3 -c "import sys; from pathlib import Path; sys.path[:0] = ['tools', 'review']; import method_tools; method_tools.executable = lambda method: Path('target/wsl-tests/release/krk_daniel').resolve(); import krk_quarter_noncrossing_adoption_check as check; check.main()"
```

This is development adoption and mathematical verification. Human blitz
usability and the formal publication gate remain separate requirements.
