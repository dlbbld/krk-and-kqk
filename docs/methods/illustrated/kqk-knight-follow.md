# KQK Knight Follow: an illustrated companion

Build a cage. Follow at knight distance. Finish.

[Printable PDF](../../../output/pdf/kqk-knight-follow-illustrated.pdf) | [Exact playing instructions](../kqk-knight-follow-method.md)

Development companion. Practical usability has not been tested. These examples explain the existing instructions and add no playing rule.

## See the plan

First the queen and two board edges confine Black to a valid quarter cage. One queen move then makes that cage as small as possible, if it can be made smaller. Phase three reaches the final cage, where Black is confined to two neighbouring edge squares: with Black in a corner, the queen moves to a cage lock square; with the queen on an edge and Black's king at knight distance, the queen inverts along its file or rank; otherwise the queen restores knight distance or follows to another square at knight distance. Our king makes a waiting move only when no queen rule supplies a move. With the queen on a cage lock square, our king walks to the support mating square and the queen mates.

Phase 1 builds the quarter cage; phase 2 shrinks it once, if it can be made smaller; phase 3 follows Black's king at knight distance until the final cage; phase 4 brings king support and mates.

| Build and shrink | Follow at knight distance | Reach the final cage |
| --- | --- | --- |
| ![Build and shrink](images/kqk-knight-follow/overview-1.svg) | ![Follow at knight distance](images/kqk-knight-follow/overview-2.svg) | ![Reach the final cage](images/kqk-knight-follow/overview-3.svg) |
| Black is in the quarter cage; our king is outside it. | The queen is a knight's move away from Black's king, and the quarter cage holds. | The queen is on a cage lock square. King support and mate follow. |

The overview pictures are checkpoints after Black's reply (or at mate). Each walkthrough diagram is before White's decision: the orange arrow shows White's move, and the smaller blue arrow shows Black's following reply. These are successive moves. A mating diagram shows the result after White's move, with no reply arrow. Pale shading marks the current cage. A green ring marks the approach or waiting target only when that rule uses it.

These games use the adopted Knight Follow method, which has no rank play or file play to choose. A quarter cage with the queen a knight's move from its corner is invalid; building, shrinking and following use valid quarter cages.

The two main games show ten of the twelve rules. The short entry cases add both edge inversions and the king step around the final cage.

Read each move with its phase and rule label. The reason describes that move; the linked instruction document supplies the full priority order and all permitted choices. The Black replies are selected illustrations, not longest-defence claims.

## Game 1: Build, shrink once and follow to the final cage

White king f2, queen g2; Black king c4. White to move.

[Download the complete annotated PGN](../examples/kqk-knight-follow-illustrated-follow.pgn)

This complete game takes 12 White moves.

### Game 1, move 1: Qh3

**Phase 1 - 1.1: Build a quarter cage.**

![KQK Knight Follow, game 1, move 1; White to move](images/kqk-knight-follow/kqk-knight-follow-illustrated-follow-01.svg)

Our king stands on the queen's rank, so there is no quarter cage yet. Qh3 builds a valid quarter cage with corner a8: ranks 3 to 8, with Black inside and our king outside on the second rank. h3 is not attacked by Black's king. Qf3 and Qg3 are also permitted.

Black replies **1... Kd4**. Resume according to the selected rule's continuation.

### Game 1, move 2: Qe3+

**Phase 2 - 2.1: Shrink as much as possible.**

![KQK Knight Follow, game 1, move 2; White to move](images/kqk-knight-follow/kqk-knight-follow-illustrated-follow-02.svg)

Shrink once, as far as possible: e3 gives the smallest valid quarter cage available with the same corner a8, 30 squares instead of 48. Black's king attacks e3, but our king guards it. After Black's reply, continue with phase three; there is no second shrink.

Black replies **2... Kd5**. Resume according to the selected rule's continuation.

### Game 1, move 3: Qf4

**Phase 3 - 3.5: Follow.**

![KQK Knight Follow, game 1, move 3; White to move](images/kqk-knight-follow/kqk-knight-follow-illustrated-follow-03.svg)

The queen on e3 is at knight distance from Black's king on d5. Follow: move it to another square at knight distance, f4, keeping a valid quarter cage with corner a8. The queen's rank moves up from the third to the fourth.

Black replies **3... Ke6**. Resume according to the selected rule's continuation.

### Game 1, move 4: Qg5

**Phase 3 - 3.5: Follow.**

![KQK Knight Follow, game 1, move 4; White to move](images/kqk-knight-follow/kqk-knight-follow-illustrated-follow-04.svg)

Knight distance again: f4 and e6. Follow to g5, the one other knight-distance square the queen can reach that keeps a valid quarter cage with corner a8. Black's king is now held to ranks 6 to 8.

Black replies **4... Kd7**. Resume according to the selected rule's continuation.

### Game 1, move 5: Qf6

**Phase 3 - 3.4: Restore knight distance.**

![KQK Knight Follow, game 1, move 5; White to move](images/kqk-knight-follow/kqk-knight-follow-illustrated-follow-05.svg)

Black has stepped out of knight distance: g5 and d7 are three files apart. Restore it with Qf6, keeping a valid quarter cage with corner a8. Qe5 is also permitted.

Black replies **5... Kc7**. Resume according to the selected rule's continuation.

### Game 1, move 6: Qe6

**Phase 3 - 3.4: Restore knight distance.**

![KQK Knight Follow, game 1, move 6; White to move](images/kqk-knight-follow/kqk-knight-follow-illustrated-follow-06.svg)

Black steps away along the seventh rank. Restore knight distance: Qe6. The valid quarter cage now has 15 squares.

Black replies **6... Kb8**. Resume according to the selected rule's continuation.

### Game 1, move 7: Qd7

**Phase 3 - 3.4: Restore knight distance.**

![KQK Knight Follow, game 1, move 7; White to move](images/kqk-knight-follow/kqk-knight-follow-illustrated-follow-07.svg)

Restore knight distance once more. d7 is a cage lock square of a8, so this move also creates the final cage: Black's king has only a8 and b8. Qc6 is also permitted and would continue phase three. After Black's reply, continue with 4.1.

Black replies **7... Ka8**. Resume according to the selected rule's continuation.

### Game 1, move 8: Ke3

**Phase 4 - 4.1: Reach the support mating square.**

![KQK Knight Follow, game 1, move 8; White to move](images/kqk-knight-follow/kqk-knight-follow-illustrated-follow-08.svg)

The final cage is ready and the queen stays on d7. The table row of d7 gives the support mating square b6 and the mating square b7. Our king shares neither rank nor file with b6, so it steps diagonally towards it, outside the quarter cage.

Black replies **8... Kb8**. Resume according to the selected rule's continuation.

### Game 1, move 9: Kd4

**Phase 4 - 4.1: Reach the support mating square.**

![KQK Knight Follow, game 1, move 9; White to move](images/kqk-knight-follow/kqk-knight-follow-illustrated-follow-09.svg)

Another diagonal step towards b6. Black's king can only move between a8 and b8.

Black replies **9... Ka8**. Resume according to the selected rule's continuation.

### Game 1, move 10: Kc5

**Phase 4 - 4.1: Reach the support mating square.**

![KQK Knight Follow, game 1, move 10; White to move](images/kqk-knight-follow/kqk-knight-follow-illustrated-follow-10.svg)

Diagonally again; b6 is one step away.

Black replies **10... Kb8**. Resume according to the selected rule's continuation.

### Game 1, move 11: Kb6

**Phase 4 - 4.1: Reach the support mating square.**

![KQK Knight Follow, game 1, move 11; White to move](images/kqk-knight-follow/kqk-knight-follow-illustrated-follow-11.svg)

Our king reaches the support mating square b6. From there it guards the mating square b7.

Black replies **11... Ka8**. Resume according to the selected rule's continuation.

### Game 1, move 12: Qb7#

**Phase 4 - 4.2: Mate.**

![KQK Knight Follow, game 1, move 12; after checkmate](images/kqk-knight-follow/kqk-knight-follow-illustrated-follow-12.svg)

Our king is on the support mating square. Move the queen to the mating square b7, diagonally next to the corner: checkmate.

**After White's move: checkmate.**

## Game 2: An interior queen, a waiting move and the corner finish

White king d4, queen b6; Black king c2. White to move.

[Download the complete annotated PGN](../examples/kqk-knight-follow-illustrated-interior.pgn)

This complete game takes 11 White moves.

### Game 2, move 1: Qd8

**Phase 1 - 1.2: Reach an empty edge line.**

![KQK Knight Follow, game 2, move 1; White to move](images/kqk-knight-follow/kqk-knight-follow-illustrated-interior-01.svg)

A wall that keeps our king outside must run along the third rank. Qb3+ would be captured: b3 is attacked by Black's king and not guarded by ours. Qe3 is blocked by our own king on d4. No move builds a valid quarter cage, so the queen goes to an empty edge line; this game chooses rank 8.

Black replies **1... Kc1**. Resume according to the selected rule's continuation.

### Game 2, move 2: Qa8

**Phase 1 - 1.3: Reach a corner.**

![KQK Knight Follow, game 2, move 2; White to move](images/kqk-knight-follow/kqk-knight-follow-illustrated-interior-02.svg)

Still no building move: the queen would need the second or third rank, and our king blocks the d-file. The queen already stands on an empty edge line, so it moves to a free corner not attacked by Black's king, a8. Qh8 is also permitted.

Black replies **2... Kc2**. Resume according to the selected rule's continuation.

### Game 2, move 3: Qa3

**Phase 1 - 1.1: Build a quarter cage.**

![KQK Knight Follow, game 2, move 3; White to move](images/kqk-knight-follow/kqk-knight-follow-illustrated-interior-03.svg)

From the corner the a-file is open. Qa3 puts the queen's rank between the kings and builds a valid quarter cage with corner h1: ranks 1 to 3, with our king outside on the fourth rank. a3 is not attacked by Black's king. Qf3 is also permitted.

Black replies **3... Kd2**. Resume according to the selected rule's continuation.

### Game 2, move 4: Qc3+

**Phase 2 - 2.1: Shrink as much as possible.**

![KQK Knight Follow, game 2, move 4; White to move](images/kqk-knight-follow/kqk-knight-follow-illustrated-interior-04.svg)

Shrink once, as far as possible: c3 gives the smallest valid quarter cage available with the same corner h1, 18 squares instead of 24. Black's king attacks c3, but our king guards it.

Black replies **4... Ke2**. Resume according to the selected rule's continuation.

### Game 2, move 5: Ke4

**Phase 3 - 3.6: Waiting move.**

![KQK Knight Follow, game 2, move 5; White to move](images/kqk-knight-follow/kqk-knight-follow-illustrated-interior-05.svg)

The queen is at knight distance, but no other knight-distance square it can reach keeps a valid quarter cage with corner h1. No queen rule supplies a move. Waiting move: our king steps to any square outside the quarter cage; this game chooses Ke4.

Black replies **5... Kf1**. Resume according to the selected rule's continuation.

### Game 2, move 6: Qe3

**Phase 3 - 3.4: Restore knight distance.**

![KQK Knight Follow, game 2, move 6; White to move](images/kqk-knight-follow/kqk-knight-follow-illustrated-interior-06.svg)

Black's reply left knight distance. Restore it with Qe3, keeping a valid quarter cage with corner h1. Qd2 is also permitted. Black's only reply is Kg2.

Black replies **6... Kg2**. Resume according to the selected rule's continuation.

### Game 2, move 7: Qf4

**Phase 3 - 3.5: Follow.**

![KQK Knight Follow, game 2, move 7; White to move](images/kqk-knight-follow/kqk-knight-follow-illustrated-interior-07.svg)

Knight distance again: e3 and g2. Follow to f4. The valid quarter cage keeps its corner h1 and its 12 squares; it is now three files wide.

Black replies **7... Kh1**. Resume according to the selected rule's continuation.

### Game 2, move 8: Qg4

**Phase 3 - 3.1: Corner finish.**

![KQK Knight Follow, game 2, move 8; White to move](images/kqk-knight-follow/kqk-knight-follow-illustrated-interior-08.svg)

Black's king is in the corner. The knight-distance squares f2 and g3 would leave it without a legal move: stalemate. Corner finish instead: move the queen to a cage lock square of h1, g4. This is the final cage; Black's king has only h1 and h2.

Black replies **8... Kh2**. Resume according to the selected rule's continuation.

### Game 2, move 9: Kf3

**Phase 4 - 4.1: Reach the support mating square.**

![KQK Knight Follow, game 2, move 9; White to move](images/kqk-knight-follow/kqk-knight-follow-illustrated-interior-09.svg)

The table row of g4 gives the support mating square f2 and the mating square g2. Our king shares neither rank nor file with f2, so it steps diagonally towards it: Kf3, outside the quarter cage.

Black replies **9... Kh1**. Resume according to the selected rule's continuation.

### Game 2, move 10: Kf2

**Phase 4 - 4.1: Reach the support mating square.**

![KQK Knight Follow, game 2, move 10; White to move](images/kqk-knight-follow/kqk-knight-follow-illustrated-interior-10.svg)

Our king now shares the f-file with the support mating square: step along that file to f2.

Black replies **10... Kh2**. Resume according to the selected rule's continuation.

### Game 2, move 11: Qg2#

**Phase 4 - 4.2: Mate.**

![KQK Knight Follow, game 2, move 11; after checkmate](images/kqk-knight-follow/kqk-knight-follow-illustrated-interior-11.svg)

Our king is on the support mating square f2. Move the queen to the mating square g2: checkmate.

**After White's move: checkmate.**

## Short entry cases

These cases explain entries that cannot all occur in the same ordinary game. Each diagram shows the first decision; the linked PGN contains the complete continuation to mate.

### 3.2: invert from an edge rank

White king c4, queen d1; Black king f2. White to move.

![3.2: invert from an edge rank; White to move](images/kqk-knight-follow/kqk-knight-follow-illustrated-edge-rank-01.svg)

Phase two is skipped because no permitted move shrinks the cage with the same corner, h8. The queen stands on an edge rank with Black's king at knight distance: invert. Qd3 moves along the queen's file to knight distance and shrinks the cage by changing its corner to h1.

**Complete line:** 1. Qd3 Kg1 2. Qe2 Kh1 3. Kd3 Kg1 4. Ke3 Kh1 5. Kf3 Kg1 6. Kg3 Kh1 7. Qg2# 1-0

[Annotated PGN](../examples/kqk-knight-follow-illustrated-edge-rank.pgn)

### 3.3: invert from an edge file

White king d3, queen a4; Black king b6. White to move.

![3.3: invert from an edge file; White to move](images/kqk-knight-follow/kqk-knight-follow-illustrated-edge-file-01.svg)

Phase two is skipped because no permitted move shrinks the cage with the same corner, h8. The queen stands on an edge file with Black's king at knight distance: invert. Qc4 moves along the queen's rank to knight distance and shrinks the cage by changing its corner to a8.

**Complete line:** 1. Qc4 Ka7 2. Qb5 Ka8 3. Kc4 Ka7 4. Kc5 Ka8 5. Kc6 Ka7 6. Kc7 Ka8 7. Qb7# 1-0

[Annotated PGN](../examples/kqk-knight-follow-illustrated-edge-file.pgn)

### 4.1: go around the final cage

White king e8, queen d7; Black king a8. White to move.

![4.1: go around the final cage; White to move](images/kqk-knight-follow/kqk-knight-follow-illustrated-king-detour-01.svg)

The final cage is ready and the support mating square is b6. The diagonal step to d7 enters the cage. Of the two straight steps towards b6, d8 also enters the cage. Play Ke7, which stays outside it.

**Complete line:** 1. Ke7 Kb8 2. Kd6 Ka8 3. Kc6 Kb8 4. Kb6 Ka8 5. Qb7# 1-0

[Annotated PGN](../examples/kqk-knight-follow-illustrated-king-detour.pgn)

## Rule map

Every rule has an illustrated occurrence below.

| Rule | First illustrated occurrence |
| --- | --- |
| 1.1 - Build a quarter cage | Game 1, move 1 |
| 1.2 - Reach an empty edge line | Game 2, move 1 |
| 1.3 - Reach a corner | Game 2, move 2 |
| 2.1 - Shrink as much as possible | Game 1, move 2 |
| 3.1 - Corner finish | Game 2, move 8 |
| 3.2 - Invert from edge rank | 3.2: invert from an edge rank |
| 3.3 - Invert from edge file | 3.3: invert from an edge file |
| 3.4 - Restore knight distance | Game 1, move 5 |
| 3.5 - Follow | Game 1, move 3 |
| 3.6 - Waiting move | Game 2, move 5 |
| 4.1 - Reach the support mating square | Game 1, move 8 |
| 4.2 - Mate | Game 1, move 12 |

## Scope and sources

These are selected legal examples. Rule coverage is not a proof of correctness over all starts and is not a human usability trial. They use White to move with a zero half-move clock. The complete PGNs are checked against the current stateful controllers and an independent chess library.

Production source commit: `dac56a25171ad71dfec54f7a67fcf5f4934c3788`. Runtime source identity: `ec2f249b4d53e004`. The diagrams and captions are generated from the PGNs by [the guide builder](../../../tools/build_illustrated_guides.py). See [reproduction and artwork credits](README.md).
