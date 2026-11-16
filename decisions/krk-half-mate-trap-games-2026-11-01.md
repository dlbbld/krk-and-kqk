# Longest core games containing a mate trap check — 2026-11-01

Daniel requested two of the longest permitted games in which 2.R5/2.F5
**Mate trap check** is actually used at least once. The earlier three
37-move examples do not use it.

The longest such game is **35 White moves**, across every legal start and
every permitted graph path. Sixty starting positions attain that constrained
maximum. A qualifying game may be shorter than its starting position's
unconditional longest game: it is important to include those branches rather
than search only among each start's unconditional longest lines.

- [Game 1](evidence/krk-half-mate-trap-used-games-2026-11-01/mate-trap-longest-1.pgn)
  uses **16.Rd7+**, rule **2.F5(1) Mate trap check**, and mates on move 35.
- [Game 2](evidence/krk-half-mate-trap-used-games-2026-11-01/mate-trap-longest-2.pgn)
  uses **11.Rh3+**, rule **2.R5(1) Mate trap check**, and mates on move 35.

The two starts are in different board-symmetry classes, and the games show
file play and rank play respectively. All White moves carry current rule
annotations. Ordinary chess replay confirms legality and final mate, checks
that each game uses the mate trap check, and finds no third occurrence of a
same-turn board. Both games finish with half-move clock 69 from a zero clock.
Only separate PGNs are supplied, following Daniel's standing preference.

## Method and reproduction

The [extractor](../tools/checks/krk_half_mate_trap_games.py) was committed before
execution in `8e505e5`; its full commit and LF SHA-256, dependencies and outputs
are in the [result receipt](evidence/krk-half-mate-trap-used-games-2026-11-01/results.json).
The [collection receipt](evidence/krk-half-mate-trap-used-games-2026-11-01/collection.json)
protects byte-identical original outputs. Git attributes preserve their bytes.

The extractor reuses the complete retained 37-move core graph, requiring runtime
source identity `8a6b430200e3cfdc` and raw graph SHA-256
`9653592ea3100e145a19ef49cbe8d1d0ae7c6410fbd8892647a01c68f9fd0b46`.
The [integration record](krk-half-mate-trap-integration-2026-11-01.md) establishes
its correspondence to the integrated core at commit
`e37aa56e5f77d91a712c5bd12cdb05abc1fe1b55`, runtime identity `8a90e6efb33f1388`.
Those identities are kept distinct. No controller edit, new graph generation
or full chess remeasurement was performed for this request.

In ascending unconditional remaining value, compute each state's longest
remaining line that includes a mate trap check. For an edge that itself plays
the check, use one plus the child's unconditional longest value. For any other
edge, use one plus the child's constrained value if one exists. Maximize over
every White choice and Black reply; then maximize over all legal starting
roots. Before the first trap, extract successors attaining this constrained
value; afterwards extract successors attaining the unconditional value.
Two small negative controls check both a qualifying branch shorter than the
unconditional maximum and a check appearing later in a line.

After reconstructing the earlier retained experiment directories if needed:

```sh
python tools/checks/krk_half_mate_trap_games.py \
  --output target/krk-half-mate-trap-games-fresh
```

Use a fresh output directory and preserve cited commits. Extraction and replay
used Python on Windows against the retained Linux/WSL graph. This is example
selection and a constrained longest-path calculation, not an independent AI
review, a change to the method or practical-usability evidence.
