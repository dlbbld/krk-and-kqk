# Open C1 and three-rule queen preparation

**Historical proposal, superseded on 2026-10-12.** This report tests final-cage
K1 before knight-distance K3. It does not describe the adopted order of
knight-distance K1, adjacency K2, then final-cage K3. In the displayed
Ka1/Qc6 versus Kg8 position, the adopted K1 requires **Qf6**, without crossing
Black's rank or file, creating a valid cage of size four. K2 is therefore
not selected, and this repetition is not a counterexample to the current method.
See the [current preparation investigation](kqk-knight-adjacent-finish.md)
and its [adoption verification](kqk-knight-adjacent-finish-adoption.md).

Development research, 2026-10-11, at `ce03656` on `further-grinding`.
Baseline method source: `296768064c0f1e99`.
The adopted instructions and Rust implementation are unchanged.

## Proposal checked

C1 retains every queen move building a valid cage. In phase two, apply:

1. **K1:** if a queen move establishes the final cage, play it and advance
   to phase four after Black's reply.
2. **K2:** if neither queen wall is adjacent to Black's rank or file,
   create a valid cage with that adjacency, without crossing Black's rank
   or file. If the queen is then at knight distance, advance to phase three
   after Black's reply; otherwise restart K1 after that reply.
3. **K3:** move the queen to knight distance, without crossing Black's rank
   or file, preserving a valid cage; advance to phase three after Black replies.

K2's completion test is made immediately after White's move, as Daniel
specified in his final clarification. It is not retested after Black's move.
Initial phase entry and C1's queued phase-two entry retain the current method's
entry conditions. All later rules remain unchanged, including F4's freedom
to move the king to any legal square outside the cage.

## The timing repair works, but K2 can still repeat

White **Ka1/Qc6**, Black **Kg8**, White to move:

`6k1/8/2Q5/8/8/8/8/K7 w - - 0 1`

```text
1. Qf3 Kh7 2. Qc6 Kg8
```

Both White moves are supplied by the proposed K2. Before each, K1 cannot
establish the final cage and neither queen wall is adjacent to Black.
Qf3 makes the f-file adjacent to Black's g-file. Qc6 makes the sixth rank
adjacent to Black's seventh rank. Neither move crosses Black's rank or
file; each produces a safe valid cage of size **10**. Neither reaches knight
distance, so each continuation restarts K1. All Black replies are legal.
The position and remembered phase repeat exactly. Repeating this line leads
to a draw rather than mate.

This is not an arbitrary phase assignment: the position has a reachable
phase-two prefix from a legal start, retained in the checker results. It
can also be reached through open C1 from White Ka1/Qh8, Black Ke3:

```text
1. Qb2 Kf4 2. Qc3 Kg5 3. Qd4 Kh6 4. Qd5 Kg7 5. Qc6 Kg8
```

The first White move is C1; the remaining White moves are proposed K2 moves.

The new continuation does fix the earlier timing example from White
Ka1/Qh1, Black Kf4: `1. Qb1 Ke3 2. Qd1 Kf2`. Qd1 reaches knight distance
from Ke3 before Black replies, so phase three is queued. It supplies the
unique F2 inversion Qd3 after Kf2. Fixing this example does not remove the
separate repetition above.

## Exhaustive result

The [checker](../tools/checks/kqk_three_rule_preparation_check.py) retains every permitted
White choice and every legal Black reply, including remembered continuation
state. The [completion results](evidence/kqk-three-rule-preparation-completion-results.json)
cover **144,508 legal starts**, **212,212 reachable states**, **619,920 White
choices** and **2,116,680 reply edges**.

There are no missing instructed moves, stalemating choices, queen captures
or failed phase-three assertions in this variant. However, only **62,500**
starts guarantee mate under every allowed choice and reply. **82,008** starts
can reach a repetition; there is therefore **no finite universal mating bound**.
The 30-move maximum among the successful subset is not an overall method bound.

The defect is K2's freedom to trade rank adjacency for file adjacency and back
again. Its no-crossing condition and the new continuation are insufficient to
guarantee progress. Keep this as an unadopted proposal. One possible next
investigation is restricting K2 to an orthogonal queen move; that alternative
has not been measured here.

Reproduce against this source identity after generating the ignored baseline
graph with `kqk_adjacent_cage_check.py`:

```text
python ../tools/checks/kqk_three_rule_preparation_check.py --flow completion
```

This is a Python instruction-model investigation using the existing cached
baseline graph, not a new native Windows or WSL Rust validation run. It does
not resume the previously stopped two-move corner-task investigation.
