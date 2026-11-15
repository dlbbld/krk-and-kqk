# KQK quarter-board: an illustrated companion

Build a cage. Shrink it to one line. Lock it and mate.

[Printable PDF](../../../output/pdf/kqk-quarter-board-illustrated.pdf) | [Exact playing instructions](../kqk-quarter-board-method.md)

Development companion. Practical usability has not been tested. These examples explain the existing instructions and add no playing rule.

## See the plan

The queen and two board edges confine Black to a valid quarter cage; our king stays outside it. One queen move shrinks the cage as far as possible. Then the queen steps closer one square at a time. When it has no safe step, our king approaches a queen shrink target and steps onto it, and the queen restores a smaller cage on its next move. Once the cage is one-line, the queen goes to its cage lock square: that is the final cage, in which Black has two neighbouring edge squares. Our king walks to the support mating square and the queen mates on the mating square.

Phase 1 builds the quarter cage; phase 2 shrinks it once, as far as possible; phase 3 reduces it to one line; phase 4 reaches the final cage; phase 5 brings king support and mates.

| Build and shrink | Reach the final cage | Support and mate |
| --- | --- | --- |
| ![Build and shrink](images/kqk-quarter-board/overview-1.svg) | ![Reach the final cage](images/kqk-quarter-board/overview-2.svg) | ![Support and mate](images/kqk-quarter-board/overview-3.svg) |
| Black is in the quarter cage; our king is outside it. | The queen is on a cage lock square. Black has two squares. | Our king is on the support mating square; the queen mates. |

The overview pictures are checkpoints after Black's reply (or at mate). Each walkthrough diagram is before White's decision: the orange arrow shows White's move, and the smaller blue arrow shows Black's following reply. These are successive moves. A mating diagram shows the result after White's move, with no reply arrow. Pale shading marks the current cage. A green ring marks the target square of the illustrated rule only when that rule names one.

These games use the KQK quarter-board method as written. A quarter cage with the queen a knight's move from its corner is invalid; building and shrinking use valid quarter cages.

The two main games show thirteen of the sixteen rules and the second step of 3.3. The short entry cases add 1.4, 3.5 and 4.4.

Read each move with its phase and rule label. The reason describes that move; the linked instruction document supplies the full priority order and all permitted choices. The Black replies are selected illustrations, not longest-defence claims.

## Game 1: Build, shrink and the king-and-queen manoeuvre

White king a3, queen c1; Black king b5. White to move.

[Download the complete annotated PGN](../examples/kqk-quarter-illustrated-shrink.pgn)

This complete game takes 9 White moves.

### Game 1, move 1: Qf4

**Phase 1 - 1.1: Build with the queen.**

![KQK quarter-board, game 1, move 1; White to move](images/kqk-quarter-board/kqk-quarter-illustrated-shrink-01.svg)

There is no quarter cage: with the queen on c1, our king a3 stands inside the block towards a8. Qf4 makes a valid quarter cage at a8, files a to f and ranks 4 to 8. Black's king is inside it and our king is outside. Qc4+ would also make one, but Black's king attacks c4.

Black replies **1... Kc6**.

### Game 1, move 2: Qd4

**Phase 2 - 2.1: Shrink as much as possible.**

![KQK quarter-board, game 1, move 2; White to move](images/kqk-quarter-board/kqk-quarter-illustrated-shrink-02.svg)

Phase two shrinks the quarter cage once, as far as possible, keeping the corner a8. Qd4 and Qe5 both make a quarter cage of 20 squares, the smallest available. This game plays Qd4.

Black replies **2... Kc7**.

### Game 1, move 3: Qd5

**Phase 3 - 3.2: Shrink by one square.**

![KQK quarter-board, game 1, move 3; White to move](images/kqk-quarter-board/kqk-quarter-illustrated-shrink-03.svg)

The quarter cage has four files and five ranks, so no single step makes it one-line. The queen shrinks it by one square. Qc5 and Qc4 would put the queen on Black's file and lose the cage. Qd5 keeps it.

Black replies **3... Kb6**.

### Game 1, move 4: Kb4

**Phase 3 - 3.4: Approach a queen shrink target.**

![KQK quarter-board, game 1, move 4; White to move](images/kqk-quarter-board/kqk-quarter-illustrated-shrink-04.svg)

The queen has no safe step: c5 and c6 are attacked by Black's king and our king does not guard them, and Qd6+ would share Black's rank. The queen shrink targets are c5 and d6. Our king is nearer to c5 (green ring) and approaches it, staying outside the quarter cage.

Black replies **4... Kc7**.

### Game 1, move 5: Kc5

**Phase 3 - 3.3: Shrink with king and queen.**

![KQK quarter-board, game 1, move 5; White to move](images/kqk-quarter-board/kqk-quarter-illustrated-shrink-05.svg)

Again the queen has no step: c6 and d6 are attacked by Black's king, and c5 is on Black's file. Our king can reach the queen shrink target c5, and Black's king is not on an edge. Our king steps onto c5. It now stands inside the block, so there is no quarter cage for one move; the queen step that follows is compulsory.

Black replies **5... Kb8**.

### Game 1, move 6: Qd6+

**Phase 3 - 3.3(2): Restore the quarter cage.**

![KQK quarter-board, game 1, move 6; White to move](images/kqk-quarter-board/kqk-quarter-illustrated-shrink-06.svg)

Step 2 of rule 3.3. Black's king is on the a8 side of the queen's rank and file. Qd6+, guarded by our king, restores a valid quarter cage at a8: four files and three ranks.

Black replies **6... Ka8**.

### Game 1, move 7: Qd7

**Phase 3 - 3.1: Make the one-line quarter cage.**

![KQK quarter-board, game 1, move 7; White to move](images/kqk-quarter-board/kqk-quarter-illustrated-shrink-07.svg)

One step now makes a one-line quarter cage. Qc7 would be a knight's move from the corner a8: an invalid quarter cage, in which Black would have no move. Qd7 makes a one-rank quarter cage. d7 is a cage lock square of a8, so this is already the final cage, and play continues with 5.1.

Black replies **7... Kb8**.

### Game 1, move 8: Kb6

**Phase 5 - 5.1: Reach the support mating square.**

![KQK quarter-board, game 1, move 8; White to move](images/kqk-quarter-board/kqk-quarter-illustrated-shrink-08.svg)

The support mating square of the final cage is b6 (green ring). Our king steps onto it.

Black replies **8... Ka8**.

### Game 1, move 9: Qb7#

**Phase 5 - 5.2: Mate.**

![KQK quarter-board, game 1, move 9; after checkmate](images/kqk-quarter-board/kqk-quarter-illustrated-shrink-09.svg)

The queen moves to the mating square b7, guarded by our king.

**After White's move: checkmate.**

## Game 2: Edge and corner preparation, then phase four

White king d5, queen b3; Black king c7. White to move.

[Download the complete annotated PGN](../examples/kqk-quarter-illustrated-edge.pgn)

This complete game takes 8 White moves.

### Game 2, move 1: Qd1

**Phase 1 - 1.2: Enter an empty edge line.**

![KQK quarter-board, game 2, move 1; White to move](images/kqk-quarter-board/kqk-quarter-illustrated-edge-01.svg)

No safe queen move makes a quarter cage. Qb6+ would make one, but Black's king attacks b6. Every other queen move leaves our king d5 inside the block or puts the queen on Black's rank or file. The queen goes to an empty edge line instead. All four edge lines are empty, and any safe square on them is permitted. This game plays Qd1.

Black replies **1... Kd7**.

### Game 2, move 2: Qa1

**Phase 1 - 1.3: Go to a corner.**

![KQK quarter-board, game 2, move 2; White to move](images/kqk-quarter-board/kqk-quarter-illustrated-edge-02.svg)

Black's king has stepped onto the queen's file, and still no queen move makes a quarter cage. The queen is on an edge line but not in a corner, so it goes to a corner. Qa1 and Qh1 are both permitted.

Black replies **2... Kd8**.

### Game 2, move 3: Qg7

**Phase 1 - 1.1: Build with the queen.**

![KQK quarter-board, game 2, move 3; White to move](images/kqk-quarter-board/kqk-quarter-illustrated-edge-03.svg)

From the corner the long diagonal reaches g7. Qg7 makes a valid quarter cage at a8: files a to g, ranks 7 and 8. Our king d5 is outside it. It has only two ranks, so it is a one-rank quarter cage, and rule 1.1 proceeds straight to phase four. Qa6, Qa7 and Qf6+ are the other permitted moves.

Black replies **3... Ke8**.

### Game 2, move 4: Kc6

**Phase 4 - 4.3: Approach the support mating square.**

![KQK quarter-board, game 2, move 4; White to move](images/kqk-quarter-board/kqk-quarter-illustrated-edge-04.svg)

The cage lock square on the queen's rank is d7, and its support mating square is b6 (green ring). The queen cannot move along rank 7 yet: d7 and f7 are attacked by Black's king and not guarded by ours, and e7 is on Black's file. Our king approaches b6 from outside the quarter cage. Kc5 and Kc6 are both one step from b6; this game plays Kc6.

Black replies **4... Kd8**.

### Game 2, move 5: Qf7

**Phase 4 - 4.2: Follow along the line.**

![KQK quarter-board, game 2, move 5; White to move](images/kqk-quarter-board/kqk-quarter-illustrated-edge-05.svg)

Qd7+ is guarded now, but it would put the queen on Black's file and so would not make the final cage. The queen follows along rank 7 instead: Qf7 comes nearer to d7 and keeps the quarter cage. Qe7+ is attacked by Black's king.

Black replies **5... Kc8**.

### Game 2, move 6: Qd7+

**Phase 4 - 4.1: Reach the cage lock square.**

![KQK quarter-board, game 2, move 6; White to move](images/kqk-quarter-board/kqk-quarter-illustrated-edge-06.svg)

Black's king has left the d-file. Qd7+, guarded by our king, reaches the cage lock square and makes the final cage.

Black replies **6... Kb8**.

### Game 2, move 7: Kb6

**Phase 5 - 5.1: Reach the support mating square.**

![KQK quarter-board, game 2, move 7; White to move](images/kqk-quarter-board/kqk-quarter-illustrated-edge-07.svg)

Our king steps onto the support mating square b6.

Black replies **7... Ka8**.

### Game 2, move 8: Qb7#

**Phase 5 - 5.2: Mate.**

![KQK quarter-board, game 2, move 8; after checkmate](images/kqk-quarter-board/kqk-quarter-illustrated-edge-08.svg)

The queen moves to the mating square b7.

**After White's move: checkmate.**

## Short entry cases

These cases explain entries that cannot all occur in the same ordinary game. Each diagram shows the first decision; the linked PGN contains the complete continuation to mate.

### 1.4: the queen already stands in a corner

White king c1, queen a1; Black king b3. White to move.

![1.4: the queen already stands in a corner; White to move](images/kqk-quarter-board/kqk-quarter-illustrated-another-corner-01.svg)

No safe queen move makes a quarter cage: Qa2+ is attacked by Black's king, and every other queen move leaves our king c1 inside the block or puts the queen on Black's rank or file. The queen stands in a corner, on the empty a-file, so 1.2 and 1.3 supply no move. It goes to another corner: Qa8 or Qh8.

**Complete line:** 1. Qh8 Ka2 2. Qb8 Ka1 3. Qb4 Ka2 4. Kc2 Ka1 5. Qb2# 1-0

[Annotated PGN](../examples/kqk-quarter-illustrated-another-corner.pgn)

### 3.5: stepping onto the target would stalemate

White king d1, queen c1; Black king a2. White to move.

![3.5: stepping onto the target would stalemate; White to move](images/kqk-quarter-board/kqk-quarter-illustrated-keep-support-01.svg)

The queen has no safe step. Our king could step onto the queen shrink target c2, but with Black's king on an edge that would put the kings in opposition and leave Black without a move. Our king moves to d2 instead: it still guards c2 (green ring) and stays outside the quarter cage.

**Complete line:** 1. Kd2 Kb3 2. Qc2+ Kb4 3. Qc3+ Kb5 4. Kd3 Ka6 5. Qb4 Ka7 6. Qb5 Ka8 7. Kc4 Ka7 8. Kc5 Ka8 9. Kc6 Ka7 10. Kc7 Ka8 11. Qb7# 1-0

[Annotated PGN](../examples/kqk-quarter-illustrated-keep-support.pgn)

### 4.4: step off the support mating square for one move

White king c2, queen b5; Black king a3. White to move.

![4.4: step off the support mating square for one move; White to move](images/kqk-quarter-board/kqk-quarter-illustrated-leave-support-01.svg)

There is a one-file quarter cage at a1. Its cage lock square is b4, and our king stands on the support mating square c2 (green ring). The queen cannot go to b4: Black's king attacks it and our king does not guard it. So our king steps aside for one move, to a square next to c2 outside the quarter cage; Kc1 is one of five permitted moves. Black must reply Ka2, and b4 is no longer attacked.

**Complete line:** 1. Kc1 Ka2 2. Qb4 Ka1 3. Kc2 Ka2 4. Qb2# 1-0

[Annotated PGN](../examples/kqk-quarter-illustrated-leave-support.pgn)

## Rule map

Every rule has an illustrated occurrence below. 3.3(2) identifies step 2 of rule 3.3.

| Rule | First illustrated occurrence |
| --- | --- |
| 1.1 - Build with the queen | Game 1, move 1 |
| 1.2 - Enter an empty edge line | Game 2, move 1 |
| 1.3 - Go to a corner | Game 2, move 2 |
| 1.4 - Go to another corner | 1.4: the queen already stands in a corner |
| 2.1 - Shrink as much as possible | Game 1, move 2 |
| 3.1 - Make the one-line quarter cage | Game 1, move 7 |
| 3.2 - Shrink by one square | Game 1, move 3 |
| 3.3 - Shrink with king and queen | Game 1, move 5 |
| 3.3(2) - Restore the quarter cage | Game 1, move 6 |
| 3.4 - Approach a queen shrink target | Game 1, move 4 |
| 3.5 - Keep supporting a queen shrink target | 3.5: stepping onto the target would stalemate |
| 4.1 - Reach the cage lock square | Game 2, move 6 |
| 4.2 - Follow along the line | Game 2, move 5 |
| 4.3 - Approach the support mating square | Game 2, move 4 |
| 4.4 - Temporarily leave the support mating square | 4.4: step off the support mating square for one move |
| 5.1 - Reach the support mating square | Game 1, move 8 |
| 5.2 - Mate | Game 1, move 9 |

## Scope and sources

These are selected legal examples. Rule coverage is not a proof of correctness over all starts and is not a human usability trial. They use White to move with a zero half-move clock. The complete PGNs are checked against the current stateful controllers and an independent chess library.

Production source commit: `dac56a25171ad71dfec54f7a67fcf5f4934c3788`. Runtime source identity: `ec2f249b4d53e004`. The diagrams and captions are generated from the PGNs by [the guide builder](../../../tools/build_illustrated_guides.py). See [reproduction and artwork credits](README.md).
