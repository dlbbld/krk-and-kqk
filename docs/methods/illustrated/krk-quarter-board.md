# KRK quarter-board: an illustrated companion

Connect the pieces. Reduce the rectangle. Prepare mate.

[Printable PDF](../../../output/pdf/krk-quarter-board-illustrated.pdf) | [Exact playing instructions](../krk-quarter-board-method.md)

Development companion. Practical usability has not been tested. These examples explain the existing instructions and add no playing rule.

## See the plan

The king guards the rook while the rook and two board edges confine Black to a rectangle. The rectangle is reduced to one line. The pieces then reach their final targets, leaving Black two neighbouring edge squares. A waiting move forces the corner when necessary; then the rook mates.

Phase 1 connects the pieces; phase 2 builds a cage if needed; phase 3 reduces it to one line; phase 4 builds the target cage; phase 5 mates.

| Connect and confine | Reduce to one line | Build the target cage |
| --- | --- | --- |
| ![Connect and confine](images/krk-quarter-board/overview-1.svg) | ![Reduce to one line](images/krk-quarter-board/overview-2.svg) | ![Build the target cage](images/krk-quarter-board/overview-3.svg) |
| The guarded rook and the board edges define a rectangular cage. | Only one rank remains for Black inside the rook boundary. | The final piece targets confine Black to two edge squares. |

The overview pictures are checkpoints after Black's reply (or at mate). Each walkthrough diagram is before White's decision: the orange arrow shows White's move, and the smaller blue arrow shows Black's following reply. These are successive moves. A mating diagram shows the result after White's move, with no reply arrow. A one-move entry case shows the position before the mating move. Pale shading marks the current cage. A green ring marks the target square of the illustrated rule only when that rule names one.

1.1 and 2.1 start the mating task: a three-move rook manoeuvre, or a single mating move. No tactical mate search is required. A quarter cage of two times two squares is invalid; ordinary building and shrinking require valid quarter cages.

The two main games show ordinary connection, rook building, every reduction rule and both finishing directions. Six short entry cases cover the remaining rules. 5.R2(2) and 5.F2(2) identify the second move of 5.R2 and 5.F2.

Read each move with its phase and rule label. The reason describes that move; the linked instruction document supplies the full priority order and all permitted choices. The Black replies are selected illustrations, not longest-defence claims.

## Game 1: Rank finish: from connection to the target cage

White king a3, rook c5; Black king b1. White to move.

[Download the complete annotated PGN](../examples/krk-quarter-illustrated-rank.pgn)

This complete game takes 19 White moves.

### Game 1, move 1: Rb5+

**Phase 1 - 1.4: Prepare the connection.**

![KRK quarter-board, game 1, move 1; White to move](images/krk-quarter-board/krk-quarter-illustrated-rank-01.svg)

No rook move from c5 can reach a square next to our king a3. Rb5+ reaches the adjacent b-file. After the illustrated ...Kc2, Rb4 can connect and build the rectangle.

Black replies **1... Kc2**. Resume according to the selected rule's continuation.

### Game 1, move 2: Rb4

**Phase 1 - 1.2: Build the quarter cage.**

![KRK quarter-board, game 1, move 2; White to move](images/krk-quarter-board/krk-quarter-illustrated-rank-02.svg)

Connect the pieces and build a valid quarter cage in the same move. After Black replies, proceed directly to reduction in phase three.

Black replies **2... Kd3**. Resume according to the selected rule's continuation.

### Game 1, move 3: Kb3

**Phase 3 - 3.2: Shrink with king and rook.**

![KRK quarter-board, game 1, move 3; White to move](images/krk-quarter-board/krk-quarter-illustrated-rank-03.svg)

Begin the two-move manoeuvre: our king reaches a king shrink target. After Black replies, complete the prescribed rook step.

Black replies **3... Kd2**. Resume according to the selected rule's continuation.

### Game 1, move 4: Rc4

**Phase 3 - 3.2(2): Restore the quarter cage.**

![KRK quarter-board, game 1, move 4; White to move](images/krk-quarter-board/krk-quarter-illustrated-rank-04.svg)

Complete 3.2: our king is on the rook's file, so the rook moves one square along its rank towards Black's king's file. This restores a smaller valid quarter cage. Do not restart 3.1 before this step.

Black replies **4... Ke3**. Resume according to the selected rule's continuation.

### Game 1, move 5: Kc3

**Phase 3 - 3.2: Shrink with king and rook.**

![KRK quarter-board, game 1, move 5; White to move](images/krk-quarter-board/krk-quarter-illustrated-rank-05.svg)

Begin the two-move manoeuvre: our king reaches a king shrink target. After Black replies, complete the prescribed rook step.

Black replies **5... Ke2**. Resume according to the selected rule's continuation.

### Game 1, move 6: Rd4

**Phase 3 - 3.2(2): Restore the quarter cage.**

![KRK quarter-board, game 1, move 6; White to move](images/krk-quarter-board/krk-quarter-illustrated-rank-06.svg)

Complete 3.2: our king is on the rook's file, so the rook moves one square along its rank towards Black's king's file. This restores a smaller valid quarter cage. Do not restart 3.1 before this step.

Black replies **6... Ke3**. Resume according to the selected rule's continuation.

### Game 1, move 7: Kc4

**Phase 3 - 3.3: Move aside.**

![KRK quarter-board, game 1, move 7; White to move](images/krk-quarter-board/krk-quarter-illustrated-rank-07.svg)

Black attacks the king shrink target next to our king. Step our king aside to a square that guards the rook, staying next to that same target.

Black replies **7... Ke2**. Resume according to the selected rule's continuation.

### Game 1, move 8: Rd3

**Phase 3 - 3.1: Shrink.**

![KRK quarter-board, game 1, move 8; White to move](images/krk-quarter-board/krk-quarter-illustrated-rank-08.svg)

The rook remains guarded and keeps the same corner. This is the smallest available shrink: the rectangular block falls from 20 to 15 squares, including its boundaries.

Black replies **8... Kf1**. Resume according to the selected rule's continuation.

### Game 1, move 9: Kd4

**Phase 3 - 3.4: Approach.**

![KRK quarter-board, game 1, move 9; White to move](images/krk-quarter-board/krk-quarter-illustrated-rank-09.svg)

Move our king to another square that guards the rook. Resume 3.1 after Black replies.

Black replies **9... Ke1**. Resume according to the selected rule's continuation.

### Game 1, move 10: Ke3

**Phase 3 - 3.2: Shrink with king and rook.**

![KRK quarter-board, game 1, move 10; White to move](images/krk-quarter-board/krk-quarter-illustrated-rank-10.svg)

Begin the two-move manoeuvre: our king reaches a king shrink target. After Black replies, complete the prescribed rook step.

Black replies **10... Kf1**. Resume according to the selected rule's continuation.

### Game 1, move 11: Rd2

**Phase 3 - 3.2(2): Restore the quarter cage.**

![KRK quarter-board, game 1, move 11; White to move](images/krk-quarter-board/krk-quarter-illustrated-rank-11.svg)

Complete 3.2: our king is on the rook's rank, so the rook moves one square along its file towards Black's king's rank. This restores a smaller valid quarter cage. Do not restart 3.1 before this step.

Black replies **11... Ke1**. Resume according to the selected rule's continuation.

### Game 1, move 12: Kd3

**Phase 4 - 4.R3: Temporary backward step for king opposition.**

![KRK quarter-board, game 1, move 12; White to move](images/krk-quarter-board/krk-quarter-illustrated-rank-12.svg)

The kings are in the specified opposition. Step our king onto the rook's file while guarding it, then restart the target-building rules.

Black replies **12... Kf1**. Resume according to the selected rule's continuation.

### Game 1, move 13: Re2

**Phase 4 - 4.R1: Reach the final rook target.**

![KRK quarter-board, game 1, move 13; White to move](images/krk-quarter-board/krk-quarter-illustrated-rank-13.svg)

The final rook target is f2. The rook cannot reach it on a guarded square yet: shrink the quarter cage as far as a guarded square allows, keeping the same corner.

Black replies **13... Kg1**. Resume according to the selected rule's continuation.

### Game 1, move 14: Ke3

**Phase 4 - 4.R4: Approach.**

![KRK quarter-board, game 1, move 14; White to move](images/krk-quarter-board/krk-quarter-illustrated-rank-14.svg)

Our king approaches the final king target, g3, while staying outside the valid quarter cage and next to the rook.

Black replies **14... Kf1**. Resume according to the selected rule's continuation.

### Game 1, move 15: Kf3

**Phase 4 - 4.R4: Approach.**

![KRK quarter-board, game 1, move 15; White to move](images/krk-quarter-board/krk-quarter-illustrated-rank-15.svg)

Our king approaches the final king target, g3, while staying outside the valid quarter cage and next to the rook.

Black replies **15... Kg1**. Resume according to the selected rule's continuation.

### Game 1, move 16: Rf2

**Phase 4 - 4.R1: Reach the final rook target.**

![KRK quarter-board, game 1, move 16; White to move](images/krk-quarter-board/krk-quarter-illustrated-rank-16.svg)

The rook can now reach its final target, f2, on a guarded square. This is the smallest valid quarter cage with the same corner.

Black replies **16... Kh1**. Resume according to the selected rule's continuation.

### Game 1, move 17: Kg3

**Phase 4 - 4.R2: Build the target cage.**

![KRK quarter-board, game 1, move 17; White to move](images/krk-quarter-board/krk-quarter-illustrated-rank-17.svg)

The rook is on its final target. Move our king to g3; this builds the target cage. Continue with the mating rules.

Black replies **17... Kg1**. Resume according to the selected rule's continuation.

### Game 1, move 18: Rf3

**Phase 5 - 5.R2: Wait and mate.**

![KRK quarter-board, game 1, move 18; White to move](images/krk-quarter-board/krk-quarter-illustrated-rank-18.svg)

Black is not in the quarter cage's corner. Begin the two-move manoeuvre: move the rook one square along its file to f3, the square guarded by our king. Black's only reply is into the corner.

Black replies **18... Kh1**. Resume according to the selected rule's continuation.

### Game 1, move 19: Rf1#

**Phase 5 - 5.R2(2): Wait and mate.**

![KRK quarter-board, game 1, move 19; after checkmate](images/krk-quarter-board/krk-quarter-illustrated-rank-19.svg)

Complete 5.R2: move the rook along its file onto the black king's edge rank. Checkmate.

**After White's move: checkmate.**

## Game 2: File finish: connect first, then build the cage

White king c2, rook d4; Black king a3. White to move.

[Download the complete annotated PGN](../examples/krk-quarter-illustrated-file.pgn)

This complete game takes 17 White moves.

### Game 2, move 1: Rd1

**Phase 1 - 1.3: Connect.**

![KRK quarter-board, game 2, move 1; White to move](images/krk-quarter-board/krk-quarter-illustrated-file-01.svg)

Guarded rook moves are available, but none creates a valid quarter cage. Rd1 connects the pieces; phase two is still needed to build the rectangle.

Black replies **1... Kb4**. Resume according to the selected rule's continuation.

### Game 2, move 2: Rd3

**Phase 2 - 2.2: Build with the rook.**

![KRK quarter-board, game 2, move 2; White to move](images/krk-quarter-board/krk-quarter-illustrated-file-02.svg)

Move the rook to a guarded square that creates a valid quarter cage. After Black replies, proceed to phase three.

Black replies **2... Kc5**. Resume according to the selected rule's continuation.

### Game 2, move 3: Kc3

**Phase 3 - 3.2: Shrink with king and rook.**

![KRK quarter-board, game 2, move 3; White to move](images/krk-quarter-board/krk-quarter-illustrated-file-03.svg)

Begin the two-move manoeuvre: our king reaches a king shrink target. After Black replies, complete the prescribed rook step.

Black replies **3... Kb5**. Resume according to the selected rule's continuation.

### Game 2, move 4: Rd4

**Phase 3 - 3.2(2): Restore the quarter cage.**

![KRK quarter-board, game 2, move 4; White to move](images/krk-quarter-board/krk-quarter-illustrated-file-04.svg)

Complete 3.2: our king is on the rook's rank, so the rook moves one square along its file towards Black's king's rank. This restores a smaller valid quarter cage. Do not restart 3.1 before this step.

Black replies **4... Kc5**. Resume according to the selected rule's continuation.

### Game 2, move 5: Kd3

**Phase 3 - 3.3: Move aside.**

![KRK quarter-board, game 2, move 5; White to move](images/krk-quarter-board/krk-quarter-illustrated-file-05.svg)

Black attacks the king shrink target next to our king. Step our king aside to a square that guards the rook, staying next to that same target.

Black replies **5... Kb5**. Resume according to the selected rule's continuation.

### Game 2, move 6: Rc4

**Phase 3 - 3.1: Shrink.**

![KRK quarter-board, game 2, move 6; White to move](images/krk-quarter-board/krk-quarter-illustrated-file-06.svg)

The rook remains guarded and keeps the same corner. This is the smallest available shrink: the rectangular block falls from 20 to 15 squares, including its boundaries.

Black replies **6... Ka6**. Resume according to the selected rule's continuation.

### Game 2, move 7: Kd4

**Phase 3 - 3.4: Approach.**

![KRK quarter-board, game 2, move 7; White to move](images/krk-quarter-board/krk-quarter-illustrated-file-07.svg)

Move our king to another square that guards the rook. Resume 3.1 after Black replies.

Black replies **7... Ka5**. Resume according to the selected rule's continuation.

### Game 2, move 8: Kc5

**Phase 3 - 3.2: Shrink with king and rook.**

![KRK quarter-board, game 2, move 8; White to move](images/krk-quarter-board/krk-quarter-illustrated-file-08.svg)

Begin the two-move manoeuvre: our king reaches a king shrink target. After Black replies, complete the prescribed rook step.

Black replies **8... Ka6**. Resume according to the selected rule's continuation.

### Game 2, move 9: Rb4

**Phase 3 - 3.2(2): Restore the quarter cage.**

![KRK quarter-board, game 2, move 9; White to move](images/krk-quarter-board/krk-quarter-illustrated-file-09.svg)

Complete 3.2: our king is on the rook's file, so the rook moves one square along its rank towards Black's king's file. This restores a smaller valid quarter cage. Do not restart 3.1 before this step.

Black replies **9... Ka5**. Resume according to the selected rule's continuation.

### Game 2, move 10: Kc4

**Phase 4 - 4.F3: Temporary backward step for king opposition.**

![KRK quarter-board, game 2, move 10; White to move](images/krk-quarter-board/krk-quarter-illustrated-file-10.svg)

The kings are in the specified opposition. Step our king onto the rook's rank while guarding it, then restart the target-building rules.

Black replies **10... Ka6**. Resume according to the selected rule's continuation.

### Game 2, move 11: Rb5

**Phase 4 - 4.F1: Reach the final rook target.**

![KRK quarter-board, game 2, move 11; White to move](images/krk-quarter-board/krk-quarter-illustrated-file-11.svg)

The final rook target is b6. The rook cannot reach it on a guarded square yet: shrink the quarter cage as far as a guarded square allows, keeping the same corner.

Black replies **11... Ka7**. Resume according to the selected rule's continuation.

### Game 2, move 12: Kc5

**Phase 4 - 4.F4: Approach.**

![KRK quarter-board, game 2, move 12; White to move](images/krk-quarter-board/krk-quarter-illustrated-file-12.svg)

Our king approaches the final king target, c7, while staying outside the valid quarter cage and next to the rook.

Black replies **12... Ka6**. Resume according to the selected rule's continuation.

### Game 2, move 13: Kc6

**Phase 4 - 4.F4: Approach.**

![KRK quarter-board, game 2, move 13; White to move](images/krk-quarter-board/krk-quarter-illustrated-file-13.svg)

Our king approaches the final king target, c7, while staying outside the valid quarter cage and next to the rook.

Black replies **13... Ka7**. Resume according to the selected rule's continuation.

### Game 2, move 14: Rb6

**Phase 4 - 4.F1: Reach the final rook target.**

![KRK quarter-board, game 2, move 14; White to move](images/krk-quarter-board/krk-quarter-illustrated-file-14.svg)

The rook can now reach its final target, b6, on a guarded square. This is the smallest valid quarter cage with the same corner.

Black replies **14... Ka8**. Resume according to the selected rule's continuation.

### Game 2, move 15: Kc7

**Phase 4 - 4.F2: Build the target cage.**

![KRK quarter-board, game 2, move 15; White to move](images/krk-quarter-board/krk-quarter-illustrated-file-15.svg)

The rook is on its final target. Move our king to c7; this builds the target cage. Continue with the mating rules.

Black replies **15... Ka7**. Resume according to the selected rule's continuation.

### Game 2, move 16: Rc6

**Phase 5 - 5.F2: Wait and mate.**

![KRK quarter-board, game 2, move 16; White to move](images/krk-quarter-board/krk-quarter-illustrated-file-16.svg)

Black is not in the quarter cage's corner. Begin the two-move manoeuvre: move the rook one square along its rank to c6, the square guarded by our king. Black's only reply is into the corner.

Black replies **16... Ka8**. Resume according to the selected rule's continuation.

### Game 2, move 17: Ra6#

**Phase 5 - 5.F2(2): Wait and mate.**

![KRK quarter-board, game 2, move 17; after checkmate](images/krk-quarter-board/krk-quarter-illustrated-file-17.svg)

Complete 5.F2: move the rook along its rank onto the black king's edge file. Checkmate.

**After White's move: checkmate.**

## Short entry cases

These cases explain entries that cannot all occur in the same ordinary game. Each diagram shows the first decision; the linked PGN contains the complete continuation to mate.

### 1.1: the mating task before connection

White king c1, rook h2; Black king a1. White to move.

![1.1: the mating task before connection; White to move](images/krk-quarter-board/krk-quarter-illustrated-c1-01.svg)

The kings share a rank. The rook is on the adjacent rank: move it along its file to the rank two ranks away from the kings' edge rank. Black has only one reply.

**Complete line:** 1. Rh3 Ka2 2. Rg3 Ka1 3. Ra3# 1-0

[Annotated PGN](../examples/krk-quarter-illustrated-c1.pgn)

### 2.1: the mating task after connection

White king a3, rook b2; Black king a1. White to move.

![2.1: the mating task after connection; White to move](images/krk-quarter-board/krk-quarter-illustrated-b1-01.svg)

The quarter cage of two times two squares is invalid. The kings share a file and the rook is on its adjacent file: move it along its rank to the file two files away from the kings' edge file.

**Complete line:** 1. Rc2 Kb1 2. Rc3 Ka1 3. Rc1# 1-0

[Annotated PGN](../examples/krk-quarter-illustrated-b1.pgn)

### 2.3: build the cage with the king

White king c2, rook d2; Black king a1. White to move.

![2.3: build the cage with the king; White to move](images/krk-quarter-board/krk-quarter-illustrated-b3-01.svg)

Move our king to guard the rook and create the valid quarter cage. After Black replies, proceed to phase three.

**Complete line:** 1. Kc3 Kb1 2. Rc2 Ka1 3. Kb3 Kb1 4. Rc3 Ka1 5. Rc1# 1-0

[Annotated PGN](../examples/krk-quarter-illustrated-b3.pgn)

### 2.4: step off the shared line

White king d1, rook e1; Black king b1. White to move.

![2.4: step off the shared line; White to move](images/krk-quarter-board/krk-quarter-illustrated-b4-01.svg)

The king and rook share a line. Step the rook one square off that line; after the reply, inspect whether a valid quarter cage exists.

**Complete line:** 1. Re2 Ka1 2. Rc2 Kb1 3. Kd2 Ka1 4. Kc3 Kb1 5. Kb3 Ka1 6. Rc1# 1-0

[Annotated PGN](../examples/krk-quarter-illustrated-b4.pgn)

### 5.R1: mate at once, one-rank quarter cage

White king b3, rook c2; Black king a1. White to move.

![5.R1: mate at once, one-rank quarter cage; White to move](images/krk-quarter-board/krk-quarter-illustrated-mr1-01.svg)

The start is already the target cage: our rook is on the final rook target, c2, and our king on the final king target, b3. Black is in the quarter cage's corner. Move the rook along its file onto the black king's edge rank: checkmate.

**Complete line:** 1. Rc1# 1-0

[Annotated PGN](../examples/krk-quarter-illustrated-mr1.pgn)

### 5.F1: mate at once, one-file quarter cage

White king c2, rook b3; Black king a1. White to move.

![5.F1: mate at once, one-file quarter cage; White to move](images/krk-quarter-board/krk-quarter-illustrated-mf1-01.svg)

The start is already the target cage: our rook is on the final rook target, b3, and our king on the final king target, c2. Black is in the quarter cage's corner. Move the rook along its rank onto the black king's edge file: checkmate.

**Complete line:** 1. Ra3# 1-0

[Annotated PGN](../examples/krk-quarter-illustrated-mf1.pgn)

## Rule map

Every core rule has an illustrated occurrence below. 3.2(2) identifies step 2 inside quarter-board rule 3.2. The optional half-board switching extension is not included.

| Rule | First illustrated occurrence |
| --- | --- |
| 1.1 - Stalemate trap | 1.1: the mating task before connection |
| 1.2 - Build the quarter cage | Game 1, move 2 |
| 1.3 - Connect | Game 2, move 1 |
| 1.4 - Prepare the connection | Game 1, move 1 |
| 2.1 - Stalemate trap | 2.1: the mating task after connection |
| 2.2 - Build with the rook | Game 2, move 2 |
| 2.3 - Build with the king | 2.3: build the cage with the king |
| 2.4 - Step the rook off the shared line | 2.4: step off the shared line |
| 3.1 - Shrink | Game 1, move 8 |
| 3.2 - Shrink with king and rook | Game 1, move 3 |
| 3.2(2) - Restore the quarter cage | Game 1, move 4 |
| 3.3 - Move aside | Game 1, move 7 |
| 3.4 - Approach | Game 1, move 9 |
| 4.R1 - Reach the final rook target | Game 1, move 13 |
| 4.R2 - Build the target cage | Game 1, move 17 |
| 4.R3 - Temporary backward step for king opposition | Game 1, move 12 |
| 4.R4 - Approach | Game 1, move 14 |
| 4.F1 - Reach the final rook target | Game 2, move 11 |
| 4.F2 - Build the target cage | Game 2, move 15 |
| 4.F3 - Temporary backward step for king opposition | Game 2, move 10 |
| 4.F4 - Approach | Game 2, move 12 |
| 5.R1 - Mate | 5.R1: mate at once, one-rank quarter cage |
| 5.R2 - Wait and mate | Game 1, move 18 |
| 5.R2(2) - Wait and mate | Game 1, move 19 |
| 5.F1 - Mate | 5.F1: mate at once, one-file quarter cage |
| 5.F2 - Wait and mate | Game 2, move 16 |
| 5.F2(2) - Wait and mate | Game 2, move 17 |

## Scope and sources

These are selected legal examples. Rule coverage is not a proof of correctness over all starts and is not a human usability trial. They use White to move with a zero half-move clock. The complete PGNs are checked against the current stateful controllers and an independent chess library.

Production source commit: `dac56a25171ad71dfec54f7a67fcf5f4934c3788`. Runtime source identity: `ec2f249b4d53e004`. The diagrams and captions are generated from the PGNs by [the guide builder](../../../tools/build_illustrated_guides.py). See [reproduction and artwork credits](README.md).
