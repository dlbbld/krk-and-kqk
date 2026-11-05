# Knight Follow shortest king walk

Daniel approved the revised 4.1 on 2026-11-05. The king steps along a shared
rank or file towards the support mating square. Otherwise it steps diagonally
towards that square, using a straight step outside the valid quarter cage if
the diagonal enters the valid quarter cage. After Black replies, repeat 4.1.
Rule 4.2 plays the mate once the king is on the support mating square.

In the former 33-move example, White has Kb1 and Qb5 against Ka8 after move
25. Rule 4.1 now starts with Kc2 and reaches c7 in six king moves. Qb7 mates
on move 32. The previous rule admitted seven king moves along the same finish.

| Measure | Previous | Adopted |
| --- | ---: | ---: |
| Legal starts guaranteed to mate | 144,508 | 144,508 |
| Maximum White moves | 33 | 32 |
| Mean of each start's longest game | 15.154455117 | 14.725080964 |

The starting bound fell by one White move for 62,048 positions and stayed
equal for 82,460. The baseline is the retained pre-change Knight Follow
graph. Its older display labels precede the split between Restore knight
distance and Follow, which preserved move choices.

The adopted graph uses source commit `26c66758a3fe9258aaec1e79ae913be467f66904`
and runtime identity `a646576ee9d459a6`. The independent replay verified
every move and Black reply and recomputed the bounds. The written-rule
model agreed in all 270,736 reached position and instruction pairs.
The continuation check and both-turn repetition check passed.

For the shortest-walk check, count the shortest chain of adjacent squares
from the support mating square through squares outside the valid quarter
cage, separately for each of the eight final cage orientations. Every 4.1
edge reduces that distance by exactly one. This covers 2,528 reached method
states on 880 distinct boards where the king still needs to move. Each state
offers exactly one move, as marked in the instructions. The shortest chain
sets a lower bound on legal king moves, which the verified moves attain.

The 34 Rust instruction tests passed in Ubuntu through WSL. The method
example and the user's six-step king walk both replayed through the stateful
controller. The [receipt](evidence/kqk-knight-follow-king-walk-2026-11-05.json)
identifies the committed source, graph and checkers. To reproduce the graph,
build `kqk_daniel` at the recorded commit and run `kqk_daniel --knight-follow
graph`. Replay it with `tools/method_graph.py` and compare it with the text
using `tools/checks/kqk_knight_document_model.py`.
