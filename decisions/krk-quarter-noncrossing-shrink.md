# Quarter-board: non-crossing rook shrink

Research requested by Daniel on 2026-10-12, against source
**`ed05c9b06ff01c97`**. This is a measurement, not an adopted instruction.

Daniel's intended blitz rule is to keep the cage on the same side of Black's
rank and file, shrinking as far as possible while keeping the rook guarded.
The current R1 instead permits every guarded rook move creating a smaller
cage, including moves crossing Black's line. The research changes R1 alone;
the other rules, phase transitions and the complete mating task are retained.

The exact intermediate baseline above is not retained as a Git commit. Its
cached graph is not permanent evidence, so the historical experiment cannot
currently be reconstructed from Git alone. The derivation and runtime drivers
now give scoped refusals instead of failing on missing caches or changed source
text. Keep the recorded results; `3a06eab` is a later combined adoption, not the
measured baseline.

## Main result

| R1 policy | Starts guaranteed to mate | Longest line | Mean longest line | Phase-three maximum |
| --- | ---: | ---: | ---: | ---: |
| Current: every strictly smaller cage | 175,168 / 175,168 | 33 | 24.262331019 | 27 |
| Smallest cage without crossing | 175,168 / 175,168 | **36** | **24.956658750** | **30** |
| Same basic rule, with optional crossing shortcut | 175,168 / 175,168 | **36** | **24.957298137** | **30** |

Lengths count White moves. Every permitted White choice and every legal Black
reply is included. The mean is the mean of each starting position's longest
line, not an observed average game length. No move-clock draw rules are applied.

The non-crossing version changes 72,864 starting bounds upward, 20,980 downward,
and leaves 81,324 unchanged. The downward changes can occur because selecting
the smallest non-crossing shrink removes shorter rook steps that were previously
allowed. All 180,048 reachable states resolve to mate; no move gaps, stalemates,
rook captures or cycles occur. The graph has 528,616 White choices and
2,603,496 reply or terminal edges. Restoration remains unique in all 1,392
remembered R2 states.

## Crossing versus non-crossing

An independent enumeration covers **all 10,240 legal White-to-move positions**
with a guarded cage that is not yet one line:

| Available strictly smaller guarded cages | Positions |
| --- | ---: |
| Non-crossing shrink only | 6,720 |
| Crossing shrink only | 480 |
| Both | **0** |
| Neither | 3,040 |

In every one of the 6,720 non-crossing positions, all qualifying rook moves
use **one axis only**. Daniel's claim is correct: the player need not compare
a rank shrink with a file shrink. The smallest non-crossing cage is reached
by moving as far as possible along that axis while maintaining the cage.

There is therefore no case where a crossing shrink produces a smaller cage
than an available non-crossing shrink: the two never coexist within this
scope. A crossing option can instead be a shortcut in a position where the
basic rule would use a king move. Each of the 480 crossing-only positions
has exactly one crossing shrink.

For example, with **White Kd3/Rc2, Black Kb3**, the cage has 21 squares.
Rc4 crosses Black's third rank and produces a cage of 12 squares. There is
no non-crossing rook shrink. The basic variant instead plays **Kd2 (R4)**.

The measured optional policy retains that ordinary king continuation and also
permits the crossing shrink. When a non-crossing shrink exists, it keeps its
smallest cage and would permit a crossing cage only if strictly smaller;
the enumeration shows that this second possibility never occurs. Freedom
to take or decline a crossing shortcut leaves the universal maximum at 36.
The tiny increase in the optional policy's mean shows that a smaller immediate
cage does not guarantee a shorter subsequent longest line in every position.

The no-crossing restriction concerns **R1**, where a cage already exists.
It is not an extra condition imposed on R2's restoration of a lost cage.

## Longest game

The [36-move game](evidence/krk-quarter-noncrossing-longest.pgn) starts with
**White Kb1/Rd3, Black Ke1**, White to move:

```text
8/8/8/8/8/3R4/8/1K2k3 w - - 0 1
```

It spends two White moves connecting, one building the cage, 29 reducing it,
two positioning the king for the final cage, and two finishing. Every White
move carries its rule label in the PGN. All moves were replayed with
python-chess, and the last move is verified checkmate.
The [optional-policy longest game](evidence/krk-quarter-optional-crossing-longest.pgn)
is retained separately.

## Independent validation and reproduction

The [research checker](../tools/checks/krk_quarter_noncrossing_shrink_check.py) loads only the
coordinate-model function definitions from review12. It updates the model
for guarded cages, open C2, the decreasing mating allowance and R1–R5. Before
research, it independently verifies every baseline move, complete Black reply,
remembered successor and reported longest-line value against the retained
production graph, and checks the starting population against all legal
three-piece placements.

Each variant graph is then built afresh from all 175,168 roots. R1 bypasses
that were absent from the baseline's move sets are followed through the king
rules and their full continuations. The optional policy records the correct
restoration flag separately for king target arrival and rook shortcuts.

The [runtime checker](../tools/checks/krk_quarter_noncrossing_runtime_check.py) copies the
production source to an ignored directory and changes only R1's shrinking
filter and minimum selection. It builds a separate Ubuntu/WSL executable,
source **`a176ba89f697ecc7`**, and compares its entire exported graph against
the independent non-crossing model. Every state, root, White choice, Black
reply, remembered successor, failure flag and longest-line value agrees.
Production source and instructions were not changed for this experiment.

The [retained results](evidence/krk-quarter-noncrossing-shrink-results.json) include
source, model, checker, baseline graph and experimental executable identities.
No native Windows execution or observed human blitz play is claimed.

Recorded working-tree commands for baseline `ed05c9b06ff01c97`, not
current reproduction instructions. The missing intermediate snapshot must
first be recovered and its identity verified; building today's source does
not recreate this baseline:

```sh
cargo build --release --bins --offline --target-dir target/wsl-tests
mkdir -p target/quarter-five-reduction-rules
target/wsl-tests/release/krk_daniel --quarter graph > target/quarter-five-reduction-rules/graph.tsv
python3 review/krk_quarter_noncrossing_shrink_check.py
python3 review/krk_quarter_noncrossing_runtime_check.py
```

The optional version is independently derived and measured in the research
model; only the primary non-crossing version also has a separate Rust runtime
confirmation. This is development research, not publication-gate evidence of
human usability.
