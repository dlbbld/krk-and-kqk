# Knight Follow four-square edge finish

**Historical variation, withdrawn from the core on 2026-11-11.** Daniel chose
the fixed two-square finish while retaining the improved king walk. The source
commits and measurements below remain evidence for this variation. See the
[restoration record](kqk-knight-follow-fixed-finish-2026-11-11.md).

Daniel requested this finish on 2026-11-05. When Qc7 confines Black to e8,
f8, g8 and h8, White can walk to f6 and finish. Against Ke8 play Qe7#.
Against Kf8 play Qf7#. Against Kg8 or Kh8 play Qg7#. Reflections give the
matching cases on the other edges.

Phase two performs its one maximum shrink when available. Phase three
accepts both the existing final cage and the four-square edge cage. Its
rules 3.4 and 3.5 pass either finish to 4.1 after Black replies. Rule 4.1
uses the previously approved king walk with the appropriate target. Rule
4.2 mates directly next to Black on the edge or diagonally next to the
corner when Black is in it.

| Measure | Previous finish | Four-square finish allowed |
| --- | ---: | ---: |
| Legal starts guaranteed to mate | 144,508 | 144,508 |
| Maximum White moves | 32 | 32 |
| Mean of each start's longest game | 14.725080964 | 14.468015612 |

The starting bound improves in 13,592 positions, by up to ten White moves.
It is equal in 130,916 positions. The exact comparison uses the graph from
the [previous king walk verification](kqk-knight-follow-king-walk-2026-11-05.md).

The adopted graph uses source commit `e65c06fce9208932695c661b89a26dacdf9ff59c`
and runtime identity `c62c80652cef89c2`. Independent chess replay verified
every move and Black reply and recomputed the bounds. The written-rule
model agreed in all 271,480 reached position and instruction pairs. Phase
exits, continuations, skipped conditions, single-move markers and both-turn
repetition checks passed.

The local finish check enumerated 1,664 legal positions across the eight
orientations, including 32 with the king already on its target. The Rust
controller agreed with the independently checked king steps and mates in
all those positions when held in phase four. The king steps stay outside
the valid quarter cage and decrease the shortest distance to the target.
The queen holds Black on the same four squares during every king step.
The 36 Knight Follow instruction tests passed in Ubuntu through WSL, and
the complete example in the method document replayed through the controller.

The [receipt](evidence/kqk-knight-follow-four-edge-2026-11-05.json) identifies
the measured source, graph and checkers. Rebuild `kqk_daniel` at the recorded
commit and export `kqk_daniel --knight-follow graph` to reproduce the graph.
Use `tools/method_graph.py` for independent replay and
`tools/checks/kqk_knight_document_model.py` for agreement with the written
rules.
