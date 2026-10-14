# Three different KQK games at the maximum length

Development examples, 2026-10-08. Runtime source identity:
`c8f7fee9c367a45f`. Each game ends in mate on White's **32nd move**, the current
method's maximum over every permitted White choice and legal Black reply.
This measures the method's longest permitted play, not tablebase-optimal play.

Download [all three annotated PGNs](evidence/kqk-longest-examples/three-games.pgn).
Every White move is annotated with its applicable instruction.

## How different can maximum-length games be?

There are **48 maximum-length starting positions**, in **six families** after
rotations and reflections are identified. Across every maximum-length
continuation, there are only four distinct profiles of instruction counts.
None includes H2 Invert or L2 Shrink. All build the final cage on move 25,
spend six king moves approaching the target band, then mate on move 32.

Consequently the structural differences among games of exactly this length are
limited. The selected three maximize the total pairwise difference between
instruction-count profiles. Each starts in a different symmetry family. Among
ties, the selector minimizes overlap with the already selected games' position
geometries, treating rotations and reflections as the same geometry.

| Game | Initial pieces | Preparation | Phase two | Phase-three Follow moves | Phase-three king moves |
| --- | --- | --- | --- | ---: | ---: |
| 1 | White Ka1, Qh3; Black Kc2 | Reach a corner | One queen move | 19 | 2 |
| 2 | White Kb1, Qa1; Black Kd2 | Reach a corner | Skipped | 19 | 3 |
| 3 | White Kc1, Qb1; Black Ke2 | Reach an empty edge line | Skipped | 20 | 2 |

## Game 1: corner preparation, then phase two

[PGN](evidence/kqk-longest-examples/game-1.pgn).

**1. Qh1** prepares the corner, **2. Qh2** builds a valid cage, and
**3. Qg2** enters knight distance through phase two. King moves interrupt
the queen's following on moves 7 and 15. This game enters all five phases.

## Game 2: Black's reply skips phase two

[PGN](evidence/kqk-longest-examples/game-2.pgn).

After **1. Qa8 Kd3 2. Qg2 Ke3**, Black's reply puts him at knight distance
from the queen. Phase two is skipped and **3. Kc1** is already a phase-three
king march. This game has three phase-three king moves instead of two.

## Game 3: edge preparation and immediate knight distance

[PGN](evidence/kqk-longest-examples/game-3.pgn).

**1. Qb8** prepares an empty edge line rather than a corner. After
**1...Kf3**, **2. Qh2** builds a valid cage with the queen already at knight
distance. Phase two is skipped. Black's **2...Ke3** leaves knight distance,
so **3. Qg2** follows under H3. Although that queen move also appears on move
3 in game 1, here it belongs to phase three, not phase two.

## Verification and reproduction

The selector reads the historical complete graph export and retains only edges
whose child value is exactly one White move smaller. Thus every selected
continuation realizes the maximum at every step. It enumerates all possible
instruction-count profiles on that acyclic subgraph, rather than sampling games.

Each exported game was checked for chess legality, final checkmate and exactly
32 White moves. Each White move was independently replayed against the pure
instruction functions in the existing independent checker, including its
remembered phase and the first applicable rule.

For historical reproduction, use commit `0c86e9f`, source
`c8f7fee9c367a45f`. Build its executable, export its complete KQK graph,
and run its original
`python review/kqk_select_longest_examples.py <historical-graph.tsv>`.
The relocated driver refuses today's source.
The selector checks the graph and executable source identity against the checkout.

Evidence: [selector](../tools/checks/kqk_select_longest_examples.py),
[selection details and move-by-move rules](evidence/kqk-longest-examples/selection.json),
[current method verification](kqk-knight-distance.md).
