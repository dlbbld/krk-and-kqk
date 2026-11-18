# KRK quarter-board: an illustrated companion

Connect the pieces. Reduce the rectangle. Prepare mate.

[Printable PDF](../../../output/pdf/krk-quarter-board-illustrated.pdf) | [Exact playing instructions](../krk-quarter-board-method.md)

Development companion. These examples explain the existing instructions and add no playing rule.

## See the plan

First connect the king and rook: our king guards the rook. This guard is the central feature of the cage play. Keep the rook guarded while building and reducing the cage and preparing the final mate. The rook and two board edges confine Black to a rectangle. The rectangle is reduced to one line. The pieces then reach their cage lock squares, leaving Black two neighbouring edge squares. A waiting move forces the corner when necessary; then the rook mates.

Phase 1 connects the pieces; phase 2 builds a cage if needed; phase 3 reduces it to one line; phase 4 builds the target cage; phase 5 mates.

| Connect and confine | Reduce to one line | Build the target cage |
| --- | --- | --- |
| ![Connect and confine](images/krk-quarter-board/overview-1.svg) | ![Reduce to one line](images/krk-quarter-board/overview-2.svg) | ![Build the target cage](images/krk-quarter-board/overview-3.svg) |
| The guarded rook and the board edges define a rectangular cage. | Only one rank remains for Black inside the rook boundary. | The cage lock squares position the pieces to confine Black to two edge squares. |

The overview pictures are checkpoints after Black's reply (or at mate). Each walkthrough diagram is before White's decision: the orange arrow shows White's move, and the smaller blue arrow shows Black's following reply. These are successive moves. A mating diagram shows the result after White's move, with no reply arrow. A one-move entry case shows the position before the mating move. Pale shading marks the current cage. A green ring marks the target square of the illustrated rule only when that rule names one.

1.1 and 2.1 start the mating task: a three-move rook manoeuvre, or a single mating move. No tactical mate search is required. A quarter cage of two times two squares is invalid; ordinary building and shrinking require valid quarter cages.

The two main games show ordinary connection, rook building, every reduction rule and both finishing directions. Six short entry cases cover the remaining rules. 5.R2(2) and 5.F2(2) identify the second move of 5.R2 and 5.F2.

Read each move with its phase and rule label. The reason describes that move; the linked instruction document supplies the full priority order and all permitted choices. The Black replies are selected illustrations, not longest-defence claims. The longest defence is shown after the short entry cases.

## Game 1: Rank finish: from connection to the target cage

White king a3, rook c5; Black king b1. White to move.

[Download the complete annotated PGN](../examples/krk-quarter-illustrated-rank.pgn)

This complete game takes 19 White moves in the main line.

### Game 1, move 1: Rb5+

**Phase 1 - 1.4: Prepare the connection.**

![KRK quarter-board, game 1, move 1; White to move](images/krk-quarter-board/krk-quarter-illustrated-rank-01.svg)

No rook move from c5 can reach a square next to our king a3. Rb5+ reaches the adjacent b-file; Ra5, Rc4 and Rc3 are also permitted. After the illustrated ...Kc2, Rb4 can connect the pieces with a valid quarter cage.

Black replies **1... Kc2**.

### Game 1, move 2: Rb4

**Phase 1 - 1.2: Build the quarter cage.**

![KRK quarter-board, game 1, move 2; White to move](images/krk-quarter-board/krk-quarter-illustrated-rank-02.svg)

Move the rook to a square guarded by our king so that there is a valid quarter cage; Rb3 is also permitted. After Black replies, proceed directly to reduction in phase three.

Black replies **2... Kd3**.

### Game 1, move 3: Kb3

**Phase 3 - 3.2: King to shrink target.**

![KRK quarter-board, game 1, move 3; White to move](images/krk-quarter-board/krk-quarter-illustrated-rank-03.svg)

Begin the two-move manoeuvre: our king reaches a king shrink target. Across Black's reply, remember only that the second move of 3.2 is still to be played. After Black replies, complete the prescribed rook step; its direction is read from the position then.

Black replies **3... Kd2**.

### Game 1, move 4: Rc4

**Phase 3 - 3.2(2): Shrink with rook.**

![KRK quarter-board, game 1, move 4; White to move](images/krk-quarter-board/krk-quarter-illustrated-rank-04.svg)

Complete 3.2: our king is on the rook's file, so the rook moves one square along its rank towards Black's king's file. This restores a smaller valid quarter cage. Do not restart 3.1 before this step.

Black replies **4... Ke3**.

### Game 1, move 5: Kc3

**Phase 3 - 3.2: King to shrink target.**

![KRK quarter-board, game 1, move 5; White to move](images/krk-quarter-board/krk-quarter-illustrated-rank-05.svg)

Begin the two-move manoeuvre: our king reaches a king shrink target. After Black replies, complete the prescribed rook step.

Black replies **5... Ke2**.

### Game 1, move 6: Rd4

**Phase 3 - 3.2(2): Shrink with rook.**

![KRK quarter-board, game 1, move 6; White to move](images/krk-quarter-board/krk-quarter-illustrated-rank-06.svg)

Complete 3.2: our king is on the rook's file, so the rook moves one square along its rank towards Black's king's file. This restores a smaller valid quarter cage. Do not restart 3.1 before this step.

Black replies **6... Ke3**.

### Game 1, move 7: Kc4

**Phase 3 - 3.3: King waiting move.**

![KRK quarter-board, game 1, move 7; White to move](images/krk-quarter-board/krk-quarter-illustrated-rank-07.svg)

Black attacks the king shrink target next to our king. Step our king aside to a square that guards the rook, staying next to that same target.

Black replies **7... Ke2**.

### Game 1, move 8: Rd3

**Phase 3 - 3.1: Shrink.**

![KRK quarter-board, game 1, move 8; White to move](images/krk-quarter-board/krk-quarter-illustrated-rank-08.svg)

The rook remains guarded and keeps the same corner. This is the smallest available shrink: the rectangular block falls from 20 to 15 squares, including its boundaries.

Black replies **8... Kf1**.

### Game 1, move 9: Kd4

**Phase 3 - 3.4: Approach.**

![KRK quarter-board, game 1, move 9; White to move](images/krk-quarter-board/krk-quarter-illustrated-rank-09.svg)

Our king steps along its rank onto the rook's file. Kc3, along its file onto the rook's rank, is also permitted. Resume 3.1 after Black replies.

Black replies **9... Ke1**.

### Game 1, move 10: Ke3

**Phase 3 - 3.2: King to shrink target.**

![KRK quarter-board, game 1, move 10; White to move](images/krk-quarter-board/krk-quarter-illustrated-rank-10.svg)

Begin the two-move manoeuvre: our king reaches a king shrink target. After Black replies, complete the prescribed rook step.

Black replies **10... Kf1**.

### Game 1, move 11: Rd2

**Phase 3 - 3.2(2): Shrink with rook.**

![KRK quarter-board, game 1, move 11; White to move](images/krk-quarter-board/krk-quarter-illustrated-rank-11.svg)

Complete 3.2: our king is on the rook's rank, so the rook moves one square along its file towards Black's king's rank. This restores a smaller valid quarter cage. Do not restart 3.1 before this step.

Black replies **11... Ke1**.

### Game 1, move 12: Kd3

**Phase 4 - 4.R3: King backward step to force shrinking.**

![KRK quarter-board, game 1, move 12; White to move](images/krk-quarter-board/krk-quarter-illustrated-rank-12.svg)

Phase four begins: the rook cage lock square is f2 and the king cage lock square is g3. Both stay fixed throughout the phase. The kings are in the specified opposition. Step our king onto the rook's file while guarding it, then restart the target-building rules.

Black replies **12... Kf1**.

### Game 1, move 13: Re2

**Phase 4 - 4.R1: Approach or reach the rook cage lock square.**

![KRK quarter-board, game 1, move 13; White to move](images/krk-quarter-board/krk-quarter-illustrated-rank-13.svg)

The rook cage lock square is f2. The rook cannot reach it on a guarded square yet: shrink the quarter cage as far as a guarded square allows, keeping the same corner.

Black replies **13... Kg1**.

### Game 1, move 14: Ke3

**Phase 4 - 4.R4: Approach the king cage lock square.**

![KRK quarter-board, game 1, move 14; White to move](images/krk-quarter-board/krk-quarter-illustrated-rank-14.svg)

Our king approaches the king cage lock square, g3, while staying outside the valid quarter cage and next to the rook.

Black replies **14... Kf1**.

### Game 1, move 15: Kf3

**Phase 4 - 4.R4: Approach the king cage lock square.**

![KRK quarter-board, game 1, move 15; White to move](images/krk-quarter-board/krk-quarter-illustrated-rank-15.svg)

Our king approaches the king cage lock square, g3, while staying outside the valid quarter cage and next to the rook.

Black replies **15... Kg1**.

### Game 1, move 16: Rf2

**Phase 4 - 4.R1: Approach or reach the rook cage lock square.**

![KRK quarter-board, game 1, move 16; White to move](images/krk-quarter-board/krk-quarter-illustrated-rank-16.svg)

The rook can now reach the rook cage lock square, f2, on a guarded square. This is the smallest valid quarter cage with the same corner.

Black replies **16... Kh1**.

### Game 1, move 17: Kg3

**Phase 4 - 4.R2: Build the target cage.**

![KRK quarter-board, game 1, move 17; White to move](images/krk-quarter-board/krk-quarter-illustrated-rank-17.svg)

The rook is on the rook cage lock square. Move our king to g3; this builds the target cage. Continue with the mating rules.

Black replies **17... Kg1**.

### Game 1, move 18: Rf3

**Phase 5 - 5.R2: Rook waiting move.**

![KRK quarter-board, game 1, move 18; White to move](images/krk-quarter-board/krk-quarter-illustrated-rank-18.svg)

Black is not in the quarter cage's corner. Begin the two-move manoeuvre: move the rook one square along its file to f3, the square guarded by our king. Black's only reply is into the corner.

Black replies **18... Kh1**.

### Game 1, move 19: Rf1#

**Phase 5 - 5.R2(2): Rank mate.**

![KRK quarter-board, game 1, move 19; after checkmate](images/krk-quarter-board/krk-quarter-illustrated-rank-19.svg)

Complete 5.R2: move the rook along its file onto the black king's edge rank. Checkmate.

**After White's move: checkmate.**

## Game 2: File finish: connect first, then build the cage

White king c2, rook d4; Black king a3. White to move.

[Download the complete annotated PGN](../examples/krk-quarter-illustrated-file.pgn)

This complete game takes 17 White moves in the main line.

### Game 2, move 1: Rd1

**Phase 1 - 1.3: Connect.**

![KRK quarter-board, game 2, move 1; White to move](images/krk-quarter-board/krk-quarter-illustrated-file-01.svg)

Guarded rook moves are available, but none creates a valid quarter cage. Rd1 connects the pieces; Rd2 and Rd3+ are also permitted. Phase two is still needed to build the rectangle.

Black replies **1... Kb4**.

### Game 2, move 2: Rd3

**Phase 2 - 2.2: Build with the rook.**

![KRK quarter-board, game 2, move 2; White to move](images/krk-quarter-board/krk-quarter-illustrated-file-02.svg)

Move the rook to a guarded square that creates a valid quarter cage. After Black replies, proceed to phase three.

Black replies **2... Kc5**.

### Game 2, move 3: Kc3

**Phase 3 - 3.2: King to shrink target.**

![KRK quarter-board, game 2, move 3; White to move](images/krk-quarter-board/krk-quarter-illustrated-file-03.svg)

Begin the two-move manoeuvre: our king reaches a king shrink target. After Black replies, complete the prescribed rook step.

Black replies **3... Kb5**.

### Game 2, move 4: Rd4

**Phase 3 - 3.2(2): Shrink with rook.**

![KRK quarter-board, game 2, move 4; White to move](images/krk-quarter-board/krk-quarter-illustrated-file-04.svg)

Complete 3.2: our king is on the rook's rank, so the rook moves one square along its file towards Black's king's rank. This restores a smaller valid quarter cage. Do not restart 3.1 before this step.

Black replies **4... Kc5**.

### Game 2, move 5: Kd3

**Phase 3 - 3.3: King waiting move.**

![KRK quarter-board, game 2, move 5; White to move](images/krk-quarter-board/krk-quarter-illustrated-file-05.svg)

Black attacks the king shrink target next to our king. Step our king aside to a square that guards the rook, staying next to that same target.

Black replies **5... Kb5**.

### Game 2, move 6: Rc4

**Phase 3 - 3.1: Shrink.**

![KRK quarter-board, game 2, move 6; White to move](images/krk-quarter-board/krk-quarter-illustrated-file-06.svg)

The rook remains guarded and keeps the same corner. This is the smallest available shrink: the rectangular block falls from 20 to 15 squares, including its boundaries.

Black replies **6... Ka6**.

### Game 2, move 7: Kd4

**Phase 3 - 3.4: Approach.**

![KRK quarter-board, game 2, move 7; White to move](images/krk-quarter-board/krk-quarter-illustrated-file-07.svg)

Our king steps along its file onto the rook's rank. Kc3, along its rank onto the rook's file, is also permitted. Resume 3.1 after Black replies.

Black replies **7... Ka5**.

### Game 2, move 8: Kc5

**Phase 3 - 3.2: King to shrink target.**

![KRK quarter-board, game 2, move 8; White to move](images/krk-quarter-board/krk-quarter-illustrated-file-08.svg)

Begin the two-move manoeuvre: our king reaches a king shrink target. After Black replies, complete the prescribed rook step.

Black replies **8... Ka6**.

### Game 2, move 9: Rb4

**Phase 3 - 3.2(2): Shrink with rook.**

![KRK quarter-board, game 2, move 9; White to move](images/krk-quarter-board/krk-quarter-illustrated-file-09.svg)

Complete 3.2: our king is on the rook's file, so the rook moves one square along its rank towards Black's king's file. This restores a smaller valid quarter cage. Do not restart 3.1 before this step.

Black replies **9... Ka5**.

### Game 2, move 10: Kc4

**Phase 4 - 4.F3: King backward step to force shrinking.**

![KRK quarter-board, game 2, move 10; White to move](images/krk-quarter-board/krk-quarter-illustrated-file-10.svg)

Phase four begins: the rook cage lock square is b6 and the king cage lock square is c7. Both stay fixed throughout the phase. The kings are in the specified opposition. Step our king onto the rook's rank while guarding it, then restart the target-building rules.

Black replies **10... Ka6**.

### Game 2, move 11: Rb5

**Phase 4 - 4.F1: Approach or reach the rook cage lock square.**

![KRK quarter-board, game 2, move 11; White to move](images/krk-quarter-board/krk-quarter-illustrated-file-11.svg)

The rook cage lock square is b6. The rook cannot reach it on a guarded square yet: shrink the quarter cage as far as a guarded square allows, keeping the same corner.

Black replies **11... Ka7**.

### Game 2, move 12: Kc5

**Phase 4 - 4.F4: Approach the king cage lock square.**

![KRK quarter-board, game 2, move 12; White to move](images/krk-quarter-board/krk-quarter-illustrated-file-12.svg)

Our king approaches the king cage lock square, c7, while staying outside the valid quarter cage and next to the rook.

Black replies **12... Ka6**.

### Game 2, move 13: Kc6

**Phase 4 - 4.F4: Approach the king cage lock square.**

![KRK quarter-board, game 2, move 13; White to move](images/krk-quarter-board/krk-quarter-illustrated-file-13.svg)

Our king approaches the king cage lock square, c7, while staying outside the valid quarter cage and next to the rook.

Black replies **13... Ka7**.

### Game 2, move 14: Rb6

**Phase 4 - 4.F1: Approach or reach the rook cage lock square.**

![KRK quarter-board, game 2, move 14; White to move](images/krk-quarter-board/krk-quarter-illustrated-file-14.svg)

The rook can now reach the rook cage lock square, b6, on a guarded square. This is the smallest valid quarter cage with the same corner.

Black replies **14... Ka8**.

### Game 2, move 15: Kc7

**Phase 4 - 4.F2: Build the target cage.**

![KRK quarter-board, game 2, move 15; White to move](images/krk-quarter-board/krk-quarter-illustrated-file-15.svg)

The rook is on the rook cage lock square. Move our king to c7; this builds the target cage. Continue with the mating rules.

Black replies **15... Ka7**.

### Game 2, move 16: Rc6

**Phase 5 - 5.F2: Rook waiting move.**

![KRK quarter-board, game 2, move 16; White to move](images/krk-quarter-board/krk-quarter-illustrated-file-16.svg)

Black is not in the quarter cage's corner. Begin the two-move manoeuvre: move the rook one square along its rank to c6, the square guarded by our king. Black's only reply is into the corner.

Black replies **16... Ka8**.

### Game 2, move 17: Ra6#

**Phase 5 - 5.F2(2): File mate.**

![KRK quarter-board, game 2, move 17; after checkmate](images/krk-quarter-board/krk-quarter-illustrated-file-17.svg)

Complete 5.F2: move the rook along its rank onto the black king's edge file. Checkmate.

**After White's move: checkmate.**

## Short entry cases

These cases explain entries that cannot all occur in the same ordinary game. Each diagram shows the first decision; the linked PGN contains the complete continuation to mate.

### 1.1: the corner mating task before connection

White king c1, rook h2; Black king a1. White to move.

![1.1: the corner mating task before connection; White to move](images/krk-quarter-board/krk-quarter-illustrated-c1-01.svg)

The kings share a rank. The rook is on the adjacent rank: move it along its file to the rank two ranks away from the kings' edge rank. Black has only one reply.

**Complete line:** 1. Rh3 Ka2 2. Rg3 Ka1 3. Ra3# 1-0

[Annotated PGN](../examples/krk-quarter-illustrated-c1.pgn)

### 1.1: the corner mating task's single mating move

White king a3, rook d5; Black king a1. White to move.

![1.1: the corner mating task's single mating move; White to move](images/krk-quarter-board/krk-quarter-illustrated-c1-mate-01.svg)

Black's king is in the corner and the kings are in opposition on the a-file. The rook is not on the a-file or the b-file, so the three-move manoeuvre is not needed: move the rook along its file onto Black's rank. That is checkmate.

**Complete line:** 1. Rd1# 1-0

[Annotated PGN](../examples/krk-quarter-illustrated-c1-mate.pgn)

### 2.1: the corner mating task after connection

White king a3, rook b2; Black king a1. White to move.

![2.1: the corner mating task after connection; White to move](images/krk-quarter-board/krk-quarter-illustrated-b1-01.svg)

The quarter cage of two times two squares is invalid. The kings share a file and the rook is on its adjacent file: move it along its rank to the file two files away from the kings' edge file.

**Complete line:** 1. Rc2 Kb1 2. Rc3 Ka1 3. Rc1# 1-0

[Annotated PGN](../examples/krk-quarter-illustrated-b1.pgn)

### 2.3: step off the shared line, in either direction

White king c2, rook d2; Black king a1. White to move.

![2.3: step off the shared line, in either direction; White to move](images/krk-quarter-board/krk-quarter-illustrated-b3-01.svg)

The rook is on our king's rank, and no rook move to a guarded square builds a valid quarter cage. Step the rook one square along its file; Rd3 is also permitted. After the reply, inspect whether a valid quarter cage exists.

**Complete line:** 1. Rd1+ Ka2 2. Rb1 Ka3 3. Rb2 Ka4 4. Rb3 Ka5 5. Kc3 Ka4 6. Kc4 Ka5 7. Rb4 Ka6 8. Rb5 Ka7 9. Kc5 Ka6 10. Kc6 Ka7 11. Rb6 Ka8 12. Kc7 Ka7 13. Rc6 Ka8 14. Ra6# 1-0

[Annotated PGN](../examples/krk-quarter-illustrated-b3.pgn)

### 2.3: step off the shared line

White king d1, rook e1; Black king b1. White to move.

![2.3: step off the shared line; White to move](images/krk-quarter-board/krk-quarter-illustrated-b4-01.svg)

The king and rook share a line. Step the rook one square off that line; after the reply, inspect whether a valid quarter cage exists.

**Complete line:** 1. Re2 Ka1 2. Rc2 Kb1 3. Kd2 Ka1 4. Kc3 Kb1 5. Kb3 Ka1 6. Rc1# 1-0

[Annotated PGN](../examples/krk-quarter-illustrated-b4.pgn)

### 5.R1: mate at once, one-rank quarter cage

White king b3, rook c2; Black king a1. White to move.

![5.R1: mate at once, one-rank quarter cage; White to move](images/krk-quarter-board/krk-quarter-illustrated-mr1-01.svg)

The start is already the target cage: our rook is on the rook cage lock square, c2, and our king on the king cage lock square, b3. Black is in the quarter cage's corner. Move the rook along its file onto the black king's edge rank: checkmate.

**Complete line:** 1. Rc1# 1-0

[Annotated PGN](../examples/krk-quarter-illustrated-mr1.pgn)

### 5.F1: mate at once, one-file quarter cage

White king c2, rook b3; Black king a1. White to move.

![5.F1: mate at once, one-file quarter cage; White to move](images/krk-quarter-board/krk-quarter-illustrated-mf1-01.svg)

The start is already the target cage: our rook is on the rook cage lock square, b3, and our king on the king cage lock square, c2. Black is in the quarter cage's corner. Move the rook along its rank onto the black king's edge file: checkmate.

**Complete line:** 1. Ra3# 1-0

[Annotated PGN](../examples/krk-quarter-illustrated-mf1.pgn)

## The longest defence: 36 White moves

White king b1, rook h8; Black king e3. White to move.

![The longest defence: 36 White moves; White to move](images/krk-quarter-board/krk-quarter-illustrated-longest-01.svg)

No rook move from h8 can reach a square next to our king b1. Ra8 reaches the adjacent a-file; Rb8, Rc8, Rh1 and Rh2 are also permitted. From here on, this game takes at every turn the permitted White move and the Black reply that make the game longest. It ends on move 36, the longest game the method permits.

**Complete line, with the rule of each White move:** 1. Ra8 (1.4) Kd2 2. Ra1 (1.3) Kc3 3. Ra2 (2.2) Kb3 4. Ka1 (3.3) Kc4 5. Rb2 (3.1) Kd4 6. Ka2 (3.4) Kc3 7. Ka3 (3.3) Kd3 8. Kb3 (3.2) Ke4 9. Rc2 (3.2(2)) Kd3 10. Kb2 (3.3) Ke4 11. Rc3 (3.1) Ke5 12. Kb3 (3.4) Kd4 13. Kb4 (3.3) Ke4 14. Kc4 (3.2) Kf5 15. Rd3 (3.2(2)) Ke4 16. Kc3 (3.3) Kf5 17. Rd4 (3.1) Kf6 18. Kc4 (3.4) Ke5 19. Kc5 (3.3) Kf5 20. Kd5 (3.2) Kg6 21. Re4 (3.2(2)) Kf5 22. Kd4 (3.3) Kg6 23. Re5 (3.1) Kg7 24. Kd5 (3.4) Kf6 25. Kd6 (3.3) Kg6 26. Ke6 (3.2) Kh7 27. Rf5 (3.2(2)) Kg6 28. Ke5 (3.3) Kh7 29. Rf6 (3.1) Kh8 30. Ke6 (3.4) Kg7 31. Ke7 (3.3) Kh8 32. Rf7 (3.1) Kg8 33. Kf6 (4.R4) Kh8 34. Kg6 (4.R2) Kg8 35. Rf6 (5.R2) Kh8 36. Rf8# (5.R2(2))

[Annotated PGN](../examples/krk-quarter-illustrated-longest.pgn)

## Rule map

Every core rule has an illustrated occurrence below. 3.2(2) identifies step 2 inside quarter-board rule 3.2. For the corner mating task, the diagram shows the first move and the complete line shows all three.

| Rule | First illustrated occurrence |
| --- | --- |
| 1.1(1) - Prepare rook waiting move | 1.1: the corner mating task before connection |
| 1.1(1) - Rank mate | 1.1: the corner mating task's single mating move |
| 1.2 - Build the quarter cage | Game 1, move 2 |
| 1.3 - Connect | Game 2, move 1 |
| 1.4 - Prepare the connection | Game 1, move 1 |
| 2.1(1) - Prepare rook waiting move | 2.1: the corner mating task after connection |
| 2.2 - Build with the rook | Game 2, move 2 |
| 2.3 - Step the rook off the shared line | 2.3: step off the shared line, in either direction |
| 3.1 - Shrink | Game 1, move 8 |
| 3.2 - King to shrink target | Game 1, move 3 |
| 3.2(2) - Shrink with rook | Game 1, move 4 |
| 3.3 - King waiting move | Game 1, move 7 |
| 3.4 - Approach | Game 1, move 9 |
| 4.R1 - Approach or reach the rook cage lock square | Game 1, move 13 |
| 4.R2 - Build the target cage | Game 1, move 17 |
| 4.R3 - King backward step to force shrinking | Game 1, move 12 |
| 4.R4 - Approach the king cage lock square | Game 1, move 14 |
| 4.F1 - Approach or reach the rook cage lock square | Game 2, move 11 |
| 4.F2 - Build the target cage | Game 2, move 15 |
| 4.F3 - King backward step to force shrinking | Game 2, move 10 |
| 4.F4 - Approach the king cage lock square | Game 2, move 12 |
| 5.R1 - Mate | 5.R1: mate at once, one-rank quarter cage |
| 5.R2 - Rook waiting move | Game 1, move 18 |
| 5.R2(2) - Rank mate | Game 1, move 19 |
| 5.F1 - Mate | 5.F1: mate at once, one-file quarter cage |
| 5.F2 - Rook waiting move | Game 2, move 16 |
| 5.F2(2) - File mate | Game 2, move 17 |

## Scope and sources

These are selected legal examples. Rule coverage is not a proof of correctness over all starts. They use White to move with a zero half-move clock. The complete PGNs are checked against the current stateful controllers and an independent chess library.

Production source commit: `f3d1549457614420079e56ba7d11615b324798b4`. Runtime source identity: `4d241a147da76bb8`. The diagrams and captions are generated from the PGNs by [the guide builder](../../../tools/build_illustrated_guides.py). See [reproduction and artwork credits](README.md).
