# Complete verification with provisional KQK corrections — 2026-10-04

The full harness passes on runtime source **`eca5631225023f97`**. All three
methods reach mate from every legal starting placement, counting every
permitted White choice and every legal Black reply. No choices are discarded
because a different line is shorter.

Two KQK instruction corrections were applied provisionally under the request
to fix failures for the moment. The playing instructions and source implement
the same corrected rules.

The preceding report, of 2026-10-04, measured source `e2700c10f560eedf` before
these corrections. Its result, retained here because that report has been
deleted: both KRK methods already guaranteed mate from every legal start, while
KQK did not — **14,576 starts could reach repetitions permitted by the written
rules**, so there was no finite longest-line guarantee over the whole KQK
method, and the harness correctly failed its KQK guarantee check. All 848 KQK
starts selecting F1 did reach mate under every allowed choice. The corrected
graph below has no direct failures: no missing move, no stalemate and no queen
capture.

## Complete measurements

| Method | Legal starting placements | Guaranteed mates | Mean longest line, White moves | Maximum, White moves | Position-and-method states |
| --- | ---: | ---: | ---: | ---: | ---: |
| KRK half-board | 175,168 | 175,168 | 21.982188528 | 47 | 242,784 |
| KRK quarter-board | 175,168 | 175,168 | 23.828027950 | 33 | 176,652 |
| KQK | 144,508 | 144,508 | 13.425969496 | 33 | 144,508 |

There are zero failed starts. Each mean averages legal initial placements;
remembered axis and Quick state are included throughout play. These are
theoretical method lengths with move-clock draw rules ignored.

The complete graph checker independently replays every exported edge through
python-chess, checks the root population and complete legal Black replies, and
recomputes the longest-line values using every successor. Rule fixtures check
instructed move sets and remembered state. The independent graph check verifies
exported choices; their alignment with the written rules also depends on the
fixtures and source review.

## Provisional KQK corrections

**C2 crossing must shrink the cage.** The edge-crossing exception now permits a
C2 crossing move only when the resulting L cage is strictly smaller. Every
non-crossing L choice remains available, including choices that enlarge the
cage. C4's final-cage priority is unchanged.

For White Ka1/Qh5, Black Kf6, C2 retains both Qd5 and Qg4. It excludes Qe8,
which previously allowed `Qe8 Kg7 Qh5 Kf6`. From the other position in that
repetition, White Ka1/Qe8, Black Kg7, the permitted move is Qe6. An exact
move-set regression test checks both positions and preserves the larger
non-crossing Qg4 choice.

**The corner knight-post ban applies only on the corner.** The two squares a
knight's move from a corner are barred only while Black is actually on that
corner. C4 still applies both on the corner and one square along either edge.
Ordinary queen-safety and valid-cage conditions remain in force.

For White Kc2/Qh3, Black Ka2, C1 now permits the protected Qb3+. After Ka1,
Qb1 is mate. This prevents the former `Kc3 Ka3 Kc2+ Ka2` repetition. Separate
fixtures check the newly permitted move and retention of the ban with Black
on the corner.

F1's wording now explicitly describes its existing implementation: keep every
nearest legal king step outside the cage by Chebyshev distance, including a
non-reducing detour when the direct approach is blocked. This clarification
does not change the F1 move sets. No shortest-path controller, general stalemate
filter or arbitrary tie-break has been added.

## Executed checks

- **Full WSL harness: PASS.** All 33 Rust tests and all 11 Python tests pass.
- The Quick tests independently verify the exact 1,824-start union and every
  shortest White choice and legal reply within three White moves. Its
  one/two/three-move histogram is 952/684/188.
- Complete independent graph checks pass for all three methods. Four hundred
  sampled longest games per method replay legally to mate: 1,200 games total.
- The maximum line for each method independently replays to mate. The former
  KQK cycle starting positions now produce complete, checked mating games.
- `cargo fmt --all -- --check` passes.
- `cargo clippy --all-targets -- -D warnings` passes. The small lint repairs
  remove an empty line after an attribute, use `div_ceil` for line length and
  simplify test-table iteration and the Quick test's argument list. They do
  not change the methods' move sets.
- Native Windows release executables compile. Their source identities and
  all three exhaustive audit outputs match the WSL build exactly.

**Native Windows unit-test limitation:** the separate native run passed the
board tests, then Windows Application Control blocked the half-board test
executable before startup (WinError 4551). The native full unit suite is not
claimed to pass. No policy or system changes were made. Every Rust test did
execute and pass in WSL; native release measurements also executed and matched.

The fresh KQK graph's moves, replies, values and labels exactly match the
previously independently verified two-change proposal after excluding the
source-identity header. The implementation now also passes its own complete
current-source harness. Historical protocol case inventories and run records
are explicitly labelled as historical rather than claimed as fresh evidence.

## Evidence and reproduction

- [Structured results and runtime/binary identities](evidence/provisional-verification/results.json)
- [Full successful harness log](evidence/provisional-verification/full-harness.log)
- [Strict static-check log](evidence/provisional-verification/clippy.log)
- [Native release measurements](evidence/provisional-verification/native-windows-check.log)
- Native build/test records: [build](evidence/provisional-verification/native-build.log),
  [initial tests](evidence/provisional-verification/native-tests-initial.log),
  [retry](evidence/provisional-verification/native-tests-retry.log).
- Checked longest-line PGNs: [half-board, 47](evidence/provisional-verification/half-longest.pgn),
  [quarter-board, 33](evidence/provisional-verification/quarter-longest.pgn),
  [KQK, 33](evidence/provisional-verification/queen-longest.pgn).
- [Checked games from the former KQK cycle positions](evidence/provisional-verification/corrected-kqk-examples.pgn).

With Rust and python-chess installed, run `python tests/evidence_harness.py`.
For the strict static checks, run `cargo fmt --all -- --check` and
`cargo clippy --all-targets -- -D warnings`. The executed full harness used WSL;
its source identity covers the same twelve runtime files as the Windows build.
Each release executable's `audit` prints the measurements above.
