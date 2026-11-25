# Why Knight Follow reaches a queen cage lock square

Development proof for the [adopted Knight Follow instructions](../docs/methods/kqk-knight-follow-method.md) and the [experimental immediate one-line finish](kqk-knight-follow-one-line-trial.md). Both arguments allow every White choice specified by the respective procedure and every legal Black reply.

## What needs proving

For the adopted method, the goal of the chase is a **target cage**. The queen stands on a queen cage lock square of the *current* cage corner. Merely reaching a one-line cage would leave a gap in the proof, because the next queen move can widen it again. The experimental method commits to the first valid one-line cage. For that method, reaching such a cage and finishing along its wall are two separate claims.

Start at a moment **after White has played**, with the queen at knight distance from Black in a valid quarter cage. First we prove that an unrestricted chase from here must reach the lock. We account below for how an arbitrary starting position reaches this part of the proof.

### A whole tree you can play through

White Kd2 and Qc4, Black Kb6, **Black to move**. The cage points to a8. At its root Black is one file and two ranks from that corner. Expand each Black reply, then each White choice in the instructions. Stop a branch the instant the queen locks. These are all six leaves.

| First Black reply | All continuations to a lock |
| --- | --- |
| **…Ka7**, giving up a file and a rank | **Qb5** locks immediately. White may also choose **Qc6 Kb8 Qd7**. |
| **…Kb7**, giving up a rank | **Qc5**. If **…Ka8**, play **Qb5**. If **…Ka6**, play **Qb4 Ka7 Qb5**. If **…Kb8**, play **Qc6 Ka7 Qb5**. |
| **…Ka5**, trading a file for a rank | **Qb3 Ka6 Qb4 Ka7 Qb5**. Black kept its gap sum on the first move, but it used the last file to do it. Once the queen follows to b3, Black has only the a-file. |

The third branch shows the mechanism in miniature. After **…Ka5**, the queen's b-file denies all three exits onto that file, and her diagonal denies a4. Black's only move is **…Ka6**. The following argument constructs the same kind of tree from *any* chase position, including positions where several exchanges are possible before reaching an edge.

## 1. Which way can Black move?

Turn the board so the cage corner is to the queen's upper right. Interchange the two axes if needed. Count from the queen as `(0,0)`, with Black at `(1,2)`. Black has at most three destinations. A board edge can remove a destination.

| Black's destination | What Black gives up towards the current corner |
| --- | --- |
| `(1,3)` | One rank |
| `(2,3)` | One file and one rank |
| `(2,1)` | One file, in exchange for getting one rank farther away |

The queen's file closes `(0,1), (0,2), (0,3)`. Her diagonal closes `(1,1), (2,2)`. Those are the five missing neighbours. White's king is outside the cage. It cannot attack an otherwise available interior destination, because all that square's on-board neighbours belong to the rectangle, walls included. At least one of the three destinations exists. If Black cannot go higher, it can go right and down unless it already occupies the corner. Black in that corner at knight distance from the queen would make the cage invalid.

Define **D = files remaining + ranks remaining** from Black to the current corner. We count both gaps because of the *third row*. Black sometimes buys a rank by paying a file. Calling that exchange zero lets us isolate the only move that can postpone progress. D is an integer bookkeeping measure, independent of the number of king moves needed to reach the corner.

## 2. Does the next queen move preserve the gain?

For an ordinary restore, follow or king wait, Black and the corner stay where they are throughout White's move. D is therefore exactly preserved. After either of the first two Black replies in the table, there is always a way to restore knight distance if Black has not reached the corner. Translate the queen by the very step Black took, one square up or one diagonally up and right. This restores the old spacing, and the new rectangle lies inside the old one. Our king cannot obstruct the move. Any other permitted restore also leaves the corner fixed.

This uses a small validity observation. If Black and the corner are both at knight distance from the queen in the same quadrant, they are the same square. Indeed the corner is at least as far away on each axis, and the two sums of offsets are both three. Thus a same-corner knight-distance move around a **noncorner** Black king cannot make the forbidden six-square cage.

An **inversion** changes the corner, so it requires its own calculation. Suppose the queen is on an edge file, and Black is *t* files inward. At knight distance *t* is one or two. Before inversion the cage points to the opposite edge, so the horizontal gap from Black to the corner is *7 − t*. After the queen crosses Black's file the cage points back to the near edge, so this gap is *t*. The vertical gap stays the same. D **drops by five or three**, respectively. The crossing is possible because the queen moves *2t* files into her old rectangle. White's king is outside it. The same reasoning applies on an edge rank. In particular, the proof allows the eventual mating corner to change.

If Black has reached the corner after a knight-distance move, use the corner rule first. In the table the offset `(1,3)` already describes a lock. From `(2,3)` the queen can move one file to leave `(1,3)`, a lock. The offset `(2,1)` would make the old cage invalid and cannot occur there. Reflections give the other orientations.

## 3. Count how much room the trading branch has

When Black trades a file for a rank, the remaining resource is the queen's room to follow along one diagonal. We can count those squares directly.

For a concrete example, take White Ka1 and Qb3, Black Kc5, with Black to move and the cage pointing to h8. Black's equal-D reply is **…Kd4**. The only two squares southwest of d4 at knight distance are **b3** and **c2**. The queen already occupies b3. To follow, she must play **Qc2**. Black's next equal-D reply is **…Ke3**, and the same reasoning gives **Qd1**. Both pieces have travelled one square down and right each time. At the board edge they cannot continue doing that indefinitely.

In general, after the exchange `(1,2) → (2,1)`, the only new same-corner knight square for the queen is one file right and one rank down from her old square. Taking it restores the *same orientation* of the L. The next equal-D exchange therefore has the same direction. Starting with the other L reverses both steps. An uninterrupted sequence travels along one diagonal. If the next follow would go off the board, the queen is already on an edge, where the higher-priority inversion strictly decreases D.

**What if our king blocks that diagonal?** Interchange the axes to draw the obstructed follow as one file **left** and one rank **up**, with the cage still pointing up and right. Write `(x,y)` for the queen. The proposed cage starts at `(x−1,y+1)`. Compared with the old cage it adds just one strip, on file `x−1`. The king was outside the old cage, so if it obstructs this follow it must be on that strip. This includes standing on the queen's intended square.

The queen stays put; our king makes a permitted waiting step. There is always such a step, for instance along its file on the outside of the old wall. Whichever step White chooses, the king finishes on file **at most x**. If Black again keeps D constant, it exchanges the offsets back. Now the queen's follow goes **right and down**, and its new cage begins on file **x+1**. Our king cannot block it. The following cages on this run begin on **x+2, x+3, …**. The king stays where it is as these moves take priority. It can never obstruct this reversed run either. A constant-D sequence can therefore reverse at a king wait **at most once**.

You can see the reversal with White Kc5 and Qd3 against Black Kf4, Black to move. After **…Ke5**, following with Qc4 would enclose our king on c5. One permitted wait is **Kc6**. If Black trades again with **…Kf4**, White follows **Qe2**. Another trade gives **…Kg3 Qf1**. The moving wall is now on the f-file, three files from our king. On the next trading reply the queen can invert from rank 1.

### Construct the tree by induction on three board measurements

At a nonterminal node it is Black's turn, with the queen at knight distance. Read the following three numbers from that position.

1. **D** is Black's file gap plus rank gap to the current cage corner.
2. Draw the diagonal the queen would follow after a trade. Along one of its two axes she travels **towards** the corner, along the other **away**. Set **A** to 1 if our king is strictly ahead of the queen on the towards axis, otherwise 0. For a right-and-down run towards h8, compare files. For a left-and-up run towards h8, compare ranks. This records whether our king is far enough ahead to obstruct a later follow.
3. **R** is the number of diagonal steps the queen has to the board edge in that direction. Count the squares on the ray, disregarding the pieces. R lies between zero and seven.

Label a lock **0** and every other node **1 + 16D + 8A + R**. The weights just put the three counts in order of importance. One unit of D outweighs the largest possible change in A and R together. One unit of A outweighs the longest diagonal.

| Play one Black reply and one permitted White response | How to build the child |
| --- | --- |
| White reaches a lock | Draw a leaf labelled 0. |
| Black moves nearer, or White inverts | D falls. Calculate the child's label using its current corner. |
| Black trades and the queen follows | The queen takes one step along the ray, so R falls by one. She has advanced one square on the towards axis while our king stayed still, so A can only stay the same or fall. |
| Black trades and our king waits | Before the wait A was 1, since our king lay inside the proposed rectangle, at least one square ahead on the towards axis. The ray now reverses. In the coordinates above our king can finish no farther right than file x, while the reversed ray travels right from x. So A becomes 0, whatever legal waiting step White chose. Count R afresh in the reversed direction. |

In the blocked example above the successive triples **(D, A, R)** are **(6,1,3)** before …Ke5, **(6,0,2)** after Kc6, **(6,0,1)** after Qe2 and **(6,0,0)** after Qf1. Now the next trade **…Kh2** gets the response **Qf3**, an inversion. Black on h2 is only one rank from the new corner h1, so D falls **from six to one**.

The construction is recursive. For a positive label, draw every legal Black reply and under it every permitted White response. Attach the tree already constructed by induction for each smaller label, using a single leaf for a lock. Each joined pair of moves consumes at least one unit of the label. Thus a root labelled N has its entire tree built to depth at most N such pairs, and **every leaf is a queen cage lock**. Stopping each branch when it first has a one-line cage constructs the tree for first arrival as well. The bound N is deliberately generous.

The [one-round checker](../tools/checks/knight_follow_geometric_countdown.py) checks the formula against the written-rule model. It tries every Black-to-move knight-distance position in a valid unlocked cage, reflecting and interchanging axes to place Black one file right and two ranks above the queen. It needs only the current position and one reply-and-response pair. Run `python tools/checks/knight_follow_geometric_countdown.py` from the repository root.

## 4. What changes if we keep the first one-line cage?

Up to the first one-line cage the experimental method follows the adopted procedure. It can also take over immediately at the start or during preparation. Rotate its first one-line cage so Black is on the a-file heading towards a8. The queen is on the b-file below Black. The lock is **b5**.

On White's turn in an unlocked cage, Black is at least two ranks above the queen. A gap of one would put Black in check on White's turn. Use the safe direct lock whenever permitted. In particular with Black on a7 or a8, the queen can reach b5 along her wall. She is below b5 in an unlocked valid position, since b6 would give the invalid six-square cage and b7 would already check a king on a8.

Otherwise, if the gap is **greater than two**, move the queen along her wall to the square two ranks below Black. The route lies on the old wall, clear of our king. If the gap is **already two**, that square is occupied by our queen, so White waits with the king. A step outside is always available. The outside is a union of whole files or ranks, and a king on an outside square can step along one of them.

After either choice, Black has exactly one move. The queen's diagonal closes the backward step on the a-file, her file closes every exit onto the b-file, and Black must step **one rank towards a8**. Our king cannot cover that forward square from outside the rectangle. The gap is now **three**. The queen advances one rank or takes the lock. Each ordinary advance again leaves two ranks between the pieces with **Black** to move.

This proves that the queen reaches b5 and that **at most one king wait** is needed between entry and lock. A wait is possible only when White first inherits the two-rank spacing. Thereafter Black inherits that spacing every time. This bound is specific to the one-line finishing rule.

## Entry, mate and the fifty-move guarantee

**Entry from a fresh start.** This part uses a finite check. From each of the 144,508 legal White-to-move starts, follow all preparation choices and replies, stopping at mate, the mating phase, or the first chase turn. At most four White preparation moves occur. At the first chase turn the following are all the possible absolute queen–Black offsets, with the shorter coordinate first.

| Black's square | Offsets at entry |
| --- | --- |
| Corner | (1,4), (1,5), (2,3), (2,4) |
| Elsewhere | (1,2), (1,3), (1,4), (1,5), (2,3), (2,4) |

At the corner each listed offset can be reduced to the lock offset (1,3) by a single straight or diagonal queen move inside the old rectangle. Elsewhere, (1,2) is already knight distance. For each remaining pair the queen can move along the longer axis to leave (1,2) or (2,1), preserving the corner. If the first turn already starts at knight distance, an inversion, ordinary follow or wait leaves knight distance for Black's turn. A wait is legal whenever needed because an outside square shares a whole outside file or rank with another outside square. These cases supply precisely the starting point used in section 1, or enter the target cage directly.

**Mate after the lock.** Take the b5 lock as an example. After Black's reply the two remaining squares are a7 and a8. While the queen holds b5, Black must shuttle and White's king can approach c7. Outside this cage means file c or farther right, or rank 4 or lower. On the same rank or file as c7, the direct path stays outside. Otherwise a diagonal step towards c7 shortens both coordinate gaps. From a4 the diagonal step would land on b5 inside the rectangle. The straight step to b4 stays outside and shortens the file gap instead. Thus the sum of our king's two gaps to c7 decreases on every approach step. On c7 it guards b7, and Qb7 mates against either a7 or a8. Rotations and reflections cover the other seven locks.

**Scope of verification.** The chase and the one-line finish above use board geometry. The preparation table uses the [entry checker](../tools/checks/knight_follow_chase_entry.py) on the adopted export. It follows only preparation edges and does not use the stored distances to mate. The [separate full-game comparison](kqk-knight-follow-one-line-trial.md) supplies the numerical fifty-move and repetition results. For both procedures it found at most **32 White moves** from a fresh legal start and no possible third occurrence. The geometric termination argument alone does not give that numerical bound.

To reproduce the entry table, generate the baseline graph as described in the comparison and run `python tools/checks/knight_follow_chase_entry.py target/knight-follow-one-line-comparison/baseline/graph.tsv`.
