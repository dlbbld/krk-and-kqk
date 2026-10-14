# Adjacent-wall C1, then corner K1 and knight-distance K2

Development research, 2026-10-10, baseline source `296768064c0f1e99`
at commit `02c36ac`. Daniel proposes keeping phase two, renaming its
knight-distance rule K2, and putting this new K1 first: if Black is in a
corner, create the final cage with the queen and proceed to phase four.

## One-move interpretation

The [checker](../tools/checks/kqk_adjacent_corner_prep_check.py) retains the adjacent-wall
C1, every permitted queen choice and every Black reply. Phase two is
skipped if the cage is already final or the queen is already at knight
distance. Otherwise K1 tries every legal queen move creating a final
cage when Black is in a corner. K2 uses the former K1 move test away
from corners: reach knight distance without crossing Black's rank or
file, keeping a valid cage. The original F1 and later rules are retained.

**K1 supplies the unique finishing move in 2,440 reachable preparation
positions, but cannot finish in one move in another 1,032.** K2 always
supplies a move when selected. The original F1's assertions hold on all
paths completing or skipping preparation.

The complete variant graph contains **191,012 position-and-memory states,
455,768 White choices and 1,266,112 reply edges**. It guarantees mate
from **130,460 of 144,508 starts**; **14,048** starts can reach a failed
corner preparation. Thus the one-move version still has no universal
mating guarantee or finite universal mating bound.

After C1 moves that do not immediately establish a final cage, Black's
reply gives:

| Situation | Reply edges |
| --- | ---: |
| K1 can finish the corner cage | 30,320 |
| K1 cannot finish in one move | 20,768 |
| K2 can reach knight distance | 807,344 |
| Queen already at knight distance | 173,760 |
| Final cage recognised after the reply | 168 |

These are graph-edge counts, not percentages of games.

## Reachable counterexample

White **Ka1/Qb1**, Black **Ka7**:

`8/k7/8/8/8/8/8/KQ6 w - - 0 1`

There is initially no valid cage because White's king stands on its wall.
The proposed C1 permits **1. Qg6 Ka8**: the queen's sixth rank is next
to Black's seventh rank when White builds the cage. After Black reaches
a8, **no legal queen move creates the final cage**. The two ordinary
final queen posts are b5 and d7; neither can be reached in one queen
move from g6. The checker also tests all other legal queen destinations,
including possible final confinements affected by White's king.

Two queen moves do suffice: **2. Qg7 Kb8 3. Qd7**, establishing the
final cage a8/b8. Qh7 is another permitted preparation. This explains
why a blanket one-move corner finish is insufficient.

## Two-move corner task: local evidence only

For each of the 1,032 failed corner positions, a separate local check
tries every legal queen move creating a valid cage with a queen rank or
file adjacent to Black's corner. **Every position has such a move, and
every such move, after every legal Black reply, permits a queen move
creating the final cage.** No king move is needed between them.

This suggests a precise extension of K1: finish immediately if possible;
otherwise first create a valid adjacent-wall cage, wait for Black's reply,
then create the final cage and advance to phase four after the next reply.
It makes the corner task take at most two White queen moves locally.
This extension has not been adopted.

The full-method check of this two-move task was started, then **stopped at
Daniel's explicit request on 2026-10-10**. The
[draft checker](../tools/checks/kqk_adjacent_corner_task_check.py) is retained for a later
resume. No full-method results or mating-length comparison for that
extension have been produced. The completed local availability check must
not be presented as completed global validation.

## Evidence

The [one-move results](evidence/kqk-adjacent-corner-prep-results.json) record the
full variant graph counts, failures, explicit legal prefix, unique corner
choices and the separate local two-move availability counts. Run
`python ../tools/checks/kqk_adjacent_corner_prep_check.py` against the baseline
executable and the baseline graph produced by the adjacent-cage checker.

The adopted Rust implementation and playing instructions remain unchanged.
The branch is now `further-grinding`; these files record development
research, including the interrupted draft, rather than a completed method
change or publication review.
