# KRK quarter-board: an illustrated companion

Connect the pieces. Reduce the rectangle. Prepare mate.

[Printable PDF](../../../output/pdf/krk-quarter-board-illustrated.pdf) | [Exact playing instructions](../krk-quarter-board-method.md)

Development companion. These examples explain the existing instructions and add no playing rule.

## See the plan

First connect the king and rook: our king guards the rook. This guard is the central feature of the cage play. Once connected, the pieces stay connected except during the rare corner start mate and on the mating move of phase five. The rook and two board edges confine Black to a rectangle. The rectangle is reduced to one line. The pieces then reach their cage lock squares, leaving Black two neighbouring edge squares. A waiting move forces the corner when necessary; then the rook mates.

Phase 1 connects the pieces; phase 2 builds a cage if needed; phase 3 reduces it to one line; phase 4 builds the target cage; phase 5 mates.

| Connect first | Build the first cage | Shrink with the rook |
| --- | --- | --- |
| ![Connect first](images/krk-quarter-board/overview-1.svg) | ![Build the first cage](images/krk-quarter-board/overview-2.svg) | ![Shrink with the rook](images/krk-quarter-board/overview-3.svg) |
| The king now guards the rook, but there is still no quarter cage. | After 2.Rc6 Ke2 there is still no cage. Then 3.Rc4 Kd3 leaves a valid cage of 24 squares. | Black moves away. The rook shrinks the valid cage from 24 to 20 squares while our king stays put. |

The overview pictures are checkpoints after Black's reply (or at mate). Each walkthrough diagram is before White's decision: the orange arrow shows White's move, and the smaller blue arrow shows Black's following reply. These are successive moves. A mating diagram shows the result after White's move, with no reply arrow. A one-move entry case shows the position before the mating move. Pale shading marks the current cage. The mated king’s square is light orange. A green ring marks the shrink target our king reaches under 3.2 or the attacked target that explains why 3.2 was skipped before 3.4. Soft red rings mark both fixed cage lock squares during one-line cage preparation and before the rook waiting move. Mating diagrams have no target rings.

1.1 and 2.1 start the rare corner start mate: a three-move rook manoeuvre, or a single mating move. No tactical mate search is required. A quarter cage of two times two squares is invalid; ordinary building and shrinking require valid quarter cages.

Both main games start unconnected and without a quarter cage. Connect on move 1, step the rook off the shared line on move 2, and build a 24-square cage on move 3. Move 5 shows a direct rook shrink after Black moves away; later moves show the king-and-rook manoeuvre and every other reduction and finishing rule. Game 2 exchanges ranks and files in Game 1. Short entry diagrams cover alternative entries and finishes.

Read each move with its phase and rule label. The reason describes that move; the linked instruction document supplies the full priority order and all permitted choices. The Black replies are selected illustrations, not longest-defence claims. The longest defence is shown last.

## Game 1: Rank finish: connect, build and shrink

White king d5, rook f6; Black king e3. White to move.

[Download the complete annotated PGN](../examples/krk-quarter-illustrated-complete-rank.pgn)

This complete game takes 18 White moves in the main line.

### Game 1, move 1: Rd6

**Phase 1 - 1.3: Connect.**

![KRK quarter-board, game 1, move 1; White to move](images/krk-quarter-board/krk-quarter-illustrated-complete-rank-01.svg)

The pieces are not connected and there is no quarter cage. No guarded rook move builds one. Rd6 connects our king and rook; after ...Kd3 there is still no cage. Rc6 and Re6+ also connect.

Black replies **1... Kd3**.

### Game 1, move 2: Rc6

**Phase 2 - 2.3: Step the rook off the shared line.**

![KRK quarter-board, game 1, move 2; White to move](images/krk-quarter-board/krk-quarter-illustrated-complete-rank-02.svg)

No guarded rook move yet builds a valid cage. The rook shares our king's file: step it off that line to c6, keeping it guarded. Re6 is also possible. After ...Ke2 there is still no quarter cage.

Black replies **2... Ke2**.

### Game 1, move 3: Rc4

**Phase 2 - 2.2: Build a valid quarter cage.**

![KRK quarter-board, game 1, move 3; White to move](images/krk-quarter-board/krk-quarter-illustrated-complete-rank-03.svg)

Now build with the rook: Rc4 is guarded by our king d5 and creates a valid quarter cage with corner h1. Its four ranks and six files contain 24 squares, including the rook boundaries.

Black replies **3... Kd3**.

### Game 1, move 4: Kc5

**Phase 3 - 3.4: King waiting move.**

![KRK quarter-board, game 1, move 4; White to move](images/krk-quarter-board/krk-quarter-illustrated-complete-rank-04.svg)

The king shrink targets are c3 and d4. Black attacks d4, so 3.2 supplies no move. The kings are in opposition: make the king waiting move out of opposition to c5, keeping the rook guarded. Black retreats to e3.

Black replies **4... Ke3**.

### Game 1, move 5: Rd4

**Phase 3 - 3.1: Shrink.**

![KRK quarter-board, game 1, move 5; White to move](images/krk-quarter-board/krk-quarter-illustrated-complete-rank-05.svg)

Black has moved away from d3 to e3. Shrink directly with Rd4: our king stays on c5 and guards the rook. The same-corner valid cage shrinks from 24 to 20 squares. No king-to-target manoeuvre is needed.

Black replies **5... Ke2**.

### Game 1, move 6: Kd5

**Phase 3 - 3.3: Approach.**

![KRK quarter-board, game 1, move 6; White to move](images/krk-quarter-board/krk-quarter-illustrated-complete-rank-06.svg)

The rook cannot shrink, and our king is two king steps from both king shrink targets, e4 and d3. Approach: move our king along its rank to d5, onto the rook's file. Kc4, along its file onto the rook's rank, is also permitted. The rook stays guarded.

Black replies **6... Ke1**.

### Game 1, move 7: Ke4

**Phase 3 - 3.2(1): King to shrink target.**

![KRK quarter-board, game 1, move 7; White to move](images/krk-quarter-board/krk-quarter-illustrated-complete-rank-07.svg)

Begin the two-move shrinking manoeuvre. Move our king to the shrink target e4. The king now stands on the cage wall. The cage disappears until the rook completes the manoeuvre after Black replies.

Black replies **7... Ke2**.

### Game 1, move 8: Rd3

**Phase 3 - 3.2(2): Shrink with rook.**

![KRK quarter-board, game 1, move 8; White to move](images/krk-quarter-board/krk-quarter-illustrated-complete-rank-08.svg)

Complete the manoeuvre: our king is on the rook's rank, so step the rook along its file towards Black to d3. It remains guarded and reduces the valid cage from 20 to 15 squares.

Black replies **8... Ke1**.

### Game 1, move 9: Ke3

**Phase 3 - 3.2(1): King to shrink target.**

![KRK quarter-board, game 1, move 9; White to move](images/krk-quarter-board/krk-quarter-illustrated-complete-rank-09.svg)

Begin another two-move manoeuvre by moving our king to the shrink target e3. The cage disappears again. Complete the rook step after Black replies.

Black replies **9... Kf1**.

### Game 1, move 10: Rd2

**Phase 3 - 3.2(2): Shrink with rook.**

![KRK quarter-board, game 1, move 10; White to move](images/krk-quarter-board/krk-quarter-illustrated-complete-rank-10.svg)

Step the rook from d3 to d2. The cage now occupies only ranks 1 and 2, so enter rank finishing. Fix the rook cage lock square f2 and king cage lock square g3 for this h1 cage.

Black replies **10... Ke1**.

### Game 1, move 11: Kd3

**Phase 4 - 4.R3: King backward step to force shrinking.**

![KRK quarter-board, game 1, move 11; White to move](images/krk-quarter-board/krk-quarter-illustrated-complete-rank-11.svg)

The kings share a file with one square between them. Move our king back to d3, onto the rook's file, still guarding it. Black's only legal reply leaves the shared file, which allows further shrinking. The king move is not a check.

Black replies **11... Kf1**.

### Game 1, move 12: Re2

**Phase 4 - 4.R1: Approach or reach the rook cage lock square.**

![KRK quarter-board, game 1, move 12; White to move](images/krk-quarter-board/krk-quarter-illustrated-complete-rank-12.svg)

The rook cannot yet reach its cage lock square f2 while guarded. Move it to e2, the guarded destination that makes the smallest valid cage with the same corner.

Black replies **12... Kg1**.

### Game 1, move 13: Ke3

**Phase 4 - 4.R4: Approach the king cage lock square.**

![KRK quarter-board, game 1, move 13; White to move](images/krk-quarter-board/krk-quarter-illustrated-complete-rank-13.svg)

Our king on d3 already shares the rank of the lock square g3. Step along that rank to e3.

Black replies **13... Kh1**.

### Game 1, move 14: Rf2

**Phase 4 - 4.R1: Approach or reach the rook cage lock square.**

![KRK quarter-board, game 1, move 14; White to move](images/krk-quarter-board/krk-quarter-illustrated-complete-rank-14.svg)

The rook can now reach its fixed cage lock square f2 while guarded by our king e3. Shrink to that square.

Black replies **14... Kg1**.

### Game 1, move 15: Kf3

**Phase 4 - 4.R4: Approach the king cage lock square.**

![KRK quarter-board, game 1, move 15; White to move](images/krk-quarter-board/krk-quarter-illustrated-complete-rank-15.svg)

Our king on e3 already shares the rank of the lock square g3. Step along that rank to f3.

Black replies **15... Kh1**.

### Game 1, move 16: Kg3

**Phase 4 - 4.R2: Build the target cage.**

![KRK quarter-board, game 1, move 16; White to move](images/krk-quarter-board/krk-quarter-illustrated-complete-rank-16.svg)

The rook is on its cage lock square f2 and our king can reach g3 in one move. Build the target cage with Kg3. Black replies ...Kg1, outside the corner.

Black replies **16... Kg1**.

### Game 1, move 17: Rf3

**Phase 5 - 5.R2(1): Rook waiting move.**

![KRK quarter-board, game 1, move 17; White to move](images/krk-quarter-board/krk-quarter-illustrated-complete-rank-17.svg)

Black is not in the corner yet. Move the rook one square along its file to f3, guarded by our king. Black has only ...Kh1.

Black replies **17... Kh1**.

### Game 1, move 18: Rf1#

**Phase 5 - 5.R2(2): Rank mate.**

![KRK quarter-board, game 1, move 18; after checkmate](images/krk-quarter-board/krk-quarter-illustrated-complete-rank-18.svg)

Complete the manoeuvre by moving the rook onto Black's rank. Rf1 is mate; our king g3 covers f2, g2 and h2.

**After White's move: checkmate.**

## Game 2: File finish: the same game transposed

White king e4, rook f6; Black king c5. White to move.

[Download the complete annotated PGN](../examples/krk-quarter-illustrated-complete-file.pgn)

This complete game takes 18 White moves in the main line.

### Game 2, move 1: Rf4

**Phase 1 - 1.3: Connect.**

![KRK quarter-board, game 2, move 1; White to move](images/krk-quarter-board/krk-quarter-illustrated-complete-file-01.svg)

The pieces are not connected and there is no quarter cage. No guarded rook move builds one. Rf4 connects our king and rook; after ...Kc4 there is still no cage. Rf3 and Rf5+ also connect.

Black replies **1... Kc4**.

### Game 2, move 2: Rf3

**Phase 2 - 2.3: Step the rook off the shared line.**

![KRK quarter-board, game 2, move 2; White to move](images/krk-quarter-board/krk-quarter-illustrated-complete-file-02.svg)

No guarded rook move yet builds a valid cage. The rook shares our king's rank: step it off that line to f3, keeping it guarded. Rf5 is also possible. After ...Kb5 there is still no quarter cage.

Black replies **2... Kb5**.

### Game 2, move 3: Rd3

**Phase 2 - 2.2: Build a valid quarter cage.**

![KRK quarter-board, game 2, move 3; White to move](images/krk-quarter-board/krk-quarter-illustrated-complete-file-03.svg)

Now build with the rook: Rd3 is guarded by our king e4 and creates a valid quarter cage with corner a8. Its four files and six ranks contain 24 squares, including the rook boundaries.

Black replies **3... Kc4**.

### Game 2, move 4: Ke3

**Phase 3 - 3.4: King waiting move.**

![KRK quarter-board, game 2, move 4; White to move](images/krk-quarter-board/krk-quarter-illustrated-complete-file-04.svg)

The king shrink targets are c3 and d4. Black attacks d4, so 3.2 supplies no move. The kings are in opposition: make the king waiting move out of opposition to e3, keeping the rook guarded. Black retreats to c5.

Black replies **4... Kc5**.

### Game 2, move 5: Rd4

**Phase 3 - 3.1: Shrink.**

![KRK quarter-board, game 2, move 5; White to move](images/krk-quarter-board/krk-quarter-illustrated-complete-file-05.svg)

Black has moved away from c4 to c5. Shrink directly with Rd4: our king stays on e3 and guards the rook. The same-corner valid cage shrinks from 24 to 20 squares. No king-to-target manoeuvre is needed.

Black replies **5... Kb5**.

### Game 2, move 6: Ke4

**Phase 3 - 3.3: Approach.**

![KRK quarter-board, game 2, move 6; White to move](images/krk-quarter-board/krk-quarter-illustrated-complete-file-06.svg)

The rook cannot shrink, and our king is two king steps from both king shrink targets, c4 and d5. Approach: move our king along its file to e4, onto the rook's rank. Kd3, along its rank onto the rook's file, is also permitted. The rook stays guarded.

Black replies **6... Ka5**.

### Game 2, move 7: Kd5

**Phase 3 - 3.2(1): King to shrink target.**

![KRK quarter-board, game 2, move 7; White to move](images/krk-quarter-board/krk-quarter-illustrated-complete-file-07.svg)

Begin the two-move shrinking manoeuvre. Move our king to the shrink target d5. The king now stands on the cage wall. The cage disappears until the rook completes the manoeuvre after Black replies.

Black replies **7... Kb5**.

### Game 2, move 8: Rc4

**Phase 3 - 3.2(2): Shrink with rook.**

![KRK quarter-board, game 2, move 8; White to move](images/krk-quarter-board/krk-quarter-illustrated-complete-file-08.svg)

Complete the manoeuvre: our king is on the rook's file, so step the rook along its rank towards Black to c4. It remains guarded and reduces the valid cage from 20 to 15 squares.

Black replies **8... Ka5**.

### Game 2, move 9: Kc5

**Phase 3 - 3.2(1): King to shrink target.**

![KRK quarter-board, game 2, move 9; White to move](images/krk-quarter-board/krk-quarter-illustrated-complete-file-09.svg)

Begin another two-move manoeuvre by moving our king to the shrink target c5. The cage disappears again. Complete the rook step after Black replies.

Black replies **9... Ka6**.

### Game 2, move 10: Rb4

**Phase 3 - 3.2(2): Shrink with rook.**

![KRK quarter-board, game 2, move 10; White to move](images/krk-quarter-board/krk-quarter-illustrated-complete-file-10.svg)

Step the rook from c4 to b4. The cage now occupies only files a and b, so enter file finishing. Fix the rook cage lock square b6 and king cage lock square c7 for this a8 cage.

Black replies **10... Ka5**.

### Game 2, move 11: Kc4

**Phase 4 - 4.F3: King backward step to force shrinking.**

![KRK quarter-board, game 2, move 11; White to move](images/krk-quarter-board/krk-quarter-illustrated-complete-file-11.svg)

The kings share a rank with one square between them. Move our king back to c4, onto the rook's rank, still guarding it. Black's only legal reply leaves the shared rank, which allows further shrinking. The king move is not a check.

Black replies **11... Ka6**.

### Game 2, move 12: Rb5

**Phase 4 - 4.F1: Approach or reach the rook cage lock square.**

![KRK quarter-board, game 2, move 12; White to move](images/krk-quarter-board/krk-quarter-illustrated-complete-file-12.svg)

The rook cannot yet reach its cage lock square b6 while guarded. Move it to b5, the guarded destination that makes the smallest valid cage with the same corner.

Black replies **12... Ka7**.

### Game 2, move 13: Kc5

**Phase 4 - 4.F4: Approach the king cage lock square.**

![KRK quarter-board, game 2, move 13; White to move](images/krk-quarter-board/krk-quarter-illustrated-complete-file-13.svg)

Our king on c4 already shares the file of the lock square c7. Step along that file to c5.

Black replies **13... Ka8**.

### Game 2, move 14: Rb6

**Phase 4 - 4.F1: Approach or reach the rook cage lock square.**

![KRK quarter-board, game 2, move 14; White to move](images/krk-quarter-board/krk-quarter-illustrated-complete-file-14.svg)

The rook can now reach its fixed cage lock square b6 while guarded by our king c5. Shrink to that square.

Black replies **14... Ka7**.

### Game 2, move 15: Kc6

**Phase 4 - 4.F4: Approach the king cage lock square.**

![KRK quarter-board, game 2, move 15; White to move](images/krk-quarter-board/krk-quarter-illustrated-complete-file-15.svg)

Our king on c5 already shares the file of the lock square c7. Step along that file to c6.

Black replies **15... Ka8**.

### Game 2, move 16: Kc7

**Phase 4 - 4.F2: Build the target cage.**

![KRK quarter-board, game 2, move 16; White to move](images/krk-quarter-board/krk-quarter-illustrated-complete-file-16.svg)

The rook is on its cage lock square b6 and our king can reach c7 in one move. Build the target cage with Kc7. Black replies ...Ka7, outside the corner.

Black replies **16... Ka7**.

### Game 2, move 17: Rc6

**Phase 5 - 5.F2(1): Rook waiting move.**

![KRK quarter-board, game 2, move 17; White to move](images/krk-quarter-board/krk-quarter-illustrated-complete-file-17.svg)

Black is not in the corner yet. Move the rook one square along its rank to c6, guarded by our king. Black has only ...Ka8.

Black replies **17... Ka8**.

### Game 2, move 18: Ra6#

**Phase 5 - 5.F2(2): File mate.**

![KRK quarter-board, game 2, move 18; after checkmate](images/krk-quarter-board/krk-quarter-illustrated-complete-file-18.svg)

Complete the manoeuvre by moving the rook onto Black's file. Ra6 is mate; our king c7 covers b6, b7 and b8.

**After White's move: checkmate.**

## Short entry cases

These cases explain entries that cannot all occur in the same ordinary game. Each diagram shows the first decision, or a later one where the case says so; the linked PGN contains the complete continuation to mate. A number in parentheses identifies the step within its manoeuvre. For example, 3.2(2) is the rook move after the king reaches a shrink target.

### 1.1: the rare corner start mate before connection

White king c1, rook h2; Black king a1. White to move.

![1.1: the rare corner start mate before connection; White to move](images/krk-quarter-board/krk-quarter-illustrated-c1-01.svg)

The kings share a rank. The rook is on the adjacent rank: the kings are on rank 1, so move it to rank 3. Black has only one reply.

**Complete line:** 1. Rh3 Ka2 2. Rg3 Ka1 3. Ra3# 1-0

[Annotated PGN](../examples/krk-quarter-illustrated-c1.pgn)

### 1.1: the rare corner start mate's single mating move

White king a3, rook d5; Black king a1. White to move.

![1.1: the rare corner start mate's single mating move; White to move](images/krk-quarter-board/krk-quarter-illustrated-c1-mate-01.svg)

Black's king is in the corner and the kings are in opposition on the a-file. The rook is not on the a-file or the b-file, so the three-move manoeuvre is not needed: move the rook onto Black's rank. That is checkmate.

**Complete line:** 1. Rd1# 1-0

[Annotated PGN](../examples/krk-quarter-illustrated-c1-mate.pgn)

### 1.1: the rare corner start mate with the kings sharing a file

White king a3, rook a5; Black king a1. White to move.

![1.1: the rare corner start mate with the kings sharing a file; White to move](images/krk-quarter-board/krk-quarter-illustrated-c1-file-01.svg)

Black's king is in the corner and the kings are in opposition on the a-file. The rook is on the kings' file, so the three-move manoeuvre applies. The kings are on file a, so move the rook to file c. Black has only one reply.

**Complete line:** 1. Rc5 Kb1 2. Rc6 Ka1 3. Rc1# 1-0

[Annotated PGN](../examples/krk-quarter-illustrated-c1-file.pgn)

### 1.1: the single mating move with the kings sharing a rank

White king c1, rook e4; Black king a1. White to move.

![1.1: the single mating move with the kings sharing a rank; White to move](images/krk-quarter-board/krk-quarter-illustrated-c1-rank-mate-01.svg)

Black's king is in the corner and the kings are in opposition on rank 1. The rook is not on rank 1 or rank 2, so the three-move manoeuvre is not needed: move the rook onto Black's file. That is checkmate.

**Complete line:** 1. Ra4# 1-0

[Annotated PGN](../examples/krk-quarter-illustrated-c1-rank-mate.pgn)

### 2.1: the rare corner start mate after connection

White king a3, rook b2; Black king a1. White to move.

![2.1: the rare corner start mate after connection; White to move](images/krk-quarter-board/krk-quarter-illustrated-b1-01.svg)

The quarter cage of two times two squares is invalid. The kings share a file and the rook is on its adjacent file: the kings are on file a, so move it to file c.

**Complete line:** 1. Rc2 Kb1 2. Rc3 Ka1 3. Rc1# 1-0

[Annotated PGN](../examples/krk-quarter-illustrated-b1.pgn)

### 2.3: two replies lead to different phases

White king c1, rook d1; Black king a2. White to move.

![2.3: two replies lead to different phases; White to move](images/krk-quarter-board/krk-quarter-illustrated-two-replies-01.svg)

After Ka1 the kings are in corner opposition. After Kb3 there is a valid cage. The variation follows that cage to mate.

**Complete line:** 1. Rd2+ Ka1 2. Rd3 Ka2 3. Re3 Ka1 4. Ra3# 1-0

[Annotated PGN](../examples/krk-quarter-illustrated-two-replies.pgn)

### 1.4: prepare the connection

White king a3, rook c5; Black king b1. White to move.

![1.4: prepare the connection; White to move](images/krk-quarter-board/krk-quarter-illustrated-rank-01.svg)

No rook move from c5 can reach a square next to our king a3. Rb5+ reaches the adjacent b-file; Ra5, Rc4 and Rc3 are also permitted. After the illustrated ...Kc2, Rb4 can connect the pieces with a valid quarter cage.

**Complete line:** 1. Rb5+ Kc2 2. Rb4 Kd3 3. Kb3 Kd2 4. Rc4 Ke3 5. Kc3 Ke2 6. Rd4 Ke3 7. Kc4 Ke2 8. Rd3 Kf1 9. Kd4 Ke1 10. Ke3 Kf1 11. Rd2 Ke1 12. Kd3 Kf1 13. Re2 Kg1 14. Ke3 Kf1 15. Kf3 Kg1 16. Rf2 Kh1 17. Kg3 Kg1 18. Rf3 Kh1 19. Rf1# 1-0

[Annotated PGN](../examples/krk-quarter-illustrated-rank.pgn)

### 1.2: connect with a valid quarter cage

White king a3, rook c5; Black king b1. White to move. The diagram shows the position after 1. Rb5+ Kc2.

![1.2: connect with a valid quarter cage; White to move](images/krk-quarter-board/krk-quarter-illustrated-rank-02.svg)

The rook on b5 already bounds a 35-square valid cage at h1. Rb4 connects it to our king on a3 and preserves a valid cage. Rb3 also connects. After Black replies, proceed directly to reduction in phase three.

**Complete line:** 1. Rb5+ Kc2 2. Rb4 Kd3 3. Kb3 Kd2 4. Rc4 Ke3 5. Kc3 Ke2 6. Rd4 Ke3 7. Kc4 Ke2 8. Rd3 Kf1 9. Kd4 Ke1 10. Ke3 Kf1 11. Rd2 Ke1 12. Kd3 Kf1 13. Re2 Kg1 14. Ke3 Kf1 15. Kf3 Kg1 16. Rf2 Kh1 17. Kg3 Kg1 18. Rf3 Kh1 19. Rf1# 1-0

[Annotated PGN](../examples/krk-quarter-illustrated-rank.pgn)

### 3.3: the other approach move, along the file

White king c5, rook d4; Black king e2. White to move.

![3.3: the other approach move, along the file; White to move](images/krk-quarter-board/krk-quarter-illustrated-approach-rank-01.svg)

This is the position before move 6 of the complete rank game. The rook cannot shrink, and our king is two king steps from both king shrink targets, d3 and e4. That game plays Kd5. This game plays the other permitted move: Kc4, along the king's file onto the rook's rank. The rook stays guarded.

**Complete line:** 1. Kc4 Ke1 2. Rd3 Ke2 3. Kc3 Ke1 4. Rd2 Kf1 5. Kd3 Ke1 6. Ke3 Kf1 7. Re2 Kg1 8. Rf2 Kh1 9. Kf3 Kg1 10. Kg3 Kh1 11. Rf1# 1-0

[Annotated PGN](../examples/krk-quarter-illustrated-approach-rank.pgn)

### 4.R4: the diagonal king step

White king f2, rook e2; Black king c1. White to move.

![4.R4: the diagonal king step; White to move](images/krk-quarter-board/krk-quarter-illustrated-diagonal-01.svg)

The pieces are connected and Black is confined to ranks 1 and 2: a one-rank quarter cage with corner a1. Its rook cage lock square is c2 and its king cage lock square is b3. The rook cannot shrink while guarded. Our king is not on rank 3, the lock square's rank, but it is on the rook's rank. Move it diagonally to e3, the square that guards the rook and is outside the valid quarter cage.

**Complete line:** 1. Ke3 Kb1 2. Rd2 Ka1 3. Kd3 Kb1 4. Rc2 Ka1 5. Kc3 Kb1 6. Kb3 Ka1 7. Rc1# 1-0

[Annotated PGN](../examples/krk-quarter-illustrated-diagonal.pgn)

### 5.R1: mate at once, one-rank quarter cage

White king b3, rook c2; Black king a1. White to move.

![5.R1: mate at once, one-rank quarter cage; White to move](images/krk-quarter-board/krk-quarter-illustrated-mr1-01.svg)

The start is already the target cage: our rook is on the rook cage lock square, c2, and our king on the king cage lock square, b3. Black is in the quarter cage's corner. Move the rook onto Black's king's rank: checkmate.

**Complete line:** 1. Rc1# 1-0

[Annotated PGN](../examples/krk-quarter-illustrated-mr1.pgn)

### 5.F1: mate at once, one-file quarter cage

White king c2, rook b3; Black king a1. White to move.

![5.F1: mate at once, one-file quarter cage; White to move](images/krk-quarter-board/krk-quarter-illustrated-mf1-01.svg)

The start is already the target cage: our rook is on the rook cage lock square, b3, and our king on the king cage lock square, c2. Black is in the quarter cage's corner. Move the rook onto Black's king's file: checkmate.

**Complete line:** 1. Ra3# 1-0

[Annotated PGN](../examples/krk-quarter-illustrated-mf1.pgn)

## Positions to compare

**Two replies to the same rook move.** With Kc1/Rd1 against Ka2, play 1.Rd2+ under 2.3. After 1...Ka1, 2.1 starts the corner mate with 2.Rd3 Ka2 3.Re3 Ka1 4.Ra3#. After 1...Kb3 there is already a valid cage, so 2.Rc2 shrinks it under 3.1. In the complete variation, 12.Rc7 finishes a shrink in the target cage and play passes directly to phase five.

**Corner opposition after preparation.** With Kc1/Re3 against Ka2, 1.Re2+ Ka1 brings play back to 1.1. Play 2.Re3 Ka2 3.Rf3 Ka1 4.Ra3#. Trying to connect instead with 2.Rb2 would stalemate Black.

**A phase whose work is already done.** With Kc2/Re3 against Ka1, 1.Rb3 connects the pieces and builds the target cage. After 1...Ka2, phases three and four are skipped. Under 5.F2, play 2.Rc3 Ka1 3.Ra3#. With Ka1/Rc2 against Kd1, 1.Rb2 Kc1 gives a one-line cage but the pieces still need their lock squares. Phase four begins with 2.Ka2.

**Shrinking by two squares.** With Kb1/Ra2 against Kd3, both b2 and c2 are guarded. Rule 3.1 plays Rc2 because it makes the smaller cage. With Kb3/Ra2 against Kd1 Black is already confined to rank 1. Here 4.R1 also plays Rc2, passing over b2.

### More annotated games

- [2.3 with a choice of direction](../examples/krk-quarter-illustrated-b3.pgn)
- [2.3 cage building](../examples/krk-quarter-illustrated-b4.pgn)
- [Connect directly into the target cage](../examples/krk-quarter-illustrated-connect-target.pgn)
- [connection first, then file play](../examples/krk-quarter-illustrated-file.pgn)

## The longest defence: 36 White moves

White king b1, rook h8; Black king e3. White to move.

![The longest defence: 36 White moves; White to move](images/krk-quarter-board/krk-quarter-illustrated-longest-01.svg)

No rook move from h8 can reach a square next to our king b1. Ra8 reaches the adjacent a-file; Rb8, Rc8, Rh1 and Rh2 are also permitted. From here on, this game takes at every turn a permitted White move and a Black reply that preserve the longest line. It ends on move 36, the longest game the method permits.

**Copyable PGN, including the starting position:**

The rule for each White move is a comment in curly braces. Copy the complete block, including the headers, into your chess program.

```pgn
[Event "KRK quarter-board - longest defence"]
[Site "?"]
[Date "2026.11.17"]
[Round "?"]
[White "KRK quarter-board method"]
[Black "Longest defence"]
[Result "1-0"]
[FEN "7R/8/8/8/8/4k3/8/1K6 w - - 0 1"]
[SetUp "1"]

1. Ra8 { 1.4 } 1... Kd2 2. Ra1 { 1.3 } 2... Kc3 3. Ra2 { 2.2 } 3... Kb3 4. Ka1 { 3.4 }
4... Kc4 5. Rb2 { 3.1 } 5... Kd4 6. Ka2 { 3.3 } 6... Kc3 7. Ka3 { 3.4 } 7... Kd3 8. Kb3
{ 3.2(1) } 8... Ke4 9. Rc2 { 3.2(2) } 9... Kd3 10. Kb2 { 3.4 } 10... Ke4 11. Rc3
{ 3.1 } 11... Ke5 12. Kb3 { 3.3 } 12... Kd4 13. Kb4 { 3.4 } 13... Ke4 14. Kc4
{ 3.2(1) } 14... Kf5 15. Rd3 { 3.2(2) } 15... Ke4 16. Kc3 { 3.4 } 16... Kf5 17. Rd4
{ 3.1 } 17... Kf6 18. Kc4 { 3.3 } 18... Ke5 19. Kc5 { 3.4 } 19... Kf5 20. Kd5
{ 3.2(1) } 20... Kg6 21. Re4 { 3.2(2) } 21... Kf5 22. Kd4 { 3.4 } 22... Kg6 23. Re5
{ 3.1 } 23... Kg7 24. Kd5 { 3.3 } 24... Kf6 25. Kd6 { 3.4 } 25... Kg6 26. Ke6
{ 3.2(1) } 26... Kh7 27. Rf5 { 3.2(2) } 27... Kg6 28. Ke5 { 3.4 } 28... Kh7 29. Rf6
{ 3.1 } 29... Kh8 30. Ke6 { 3.3 } 30... Kg7 31. Ke7 { 3.4 } 31... Kh8 32. Rf7 { 3.1 }
32... Kg8 33. Kf6 { 4.R4 } 33... Kh8 34. Kg6 { 4.R2 } 34... Kg8 35. Rf6 { 5.R2(1) }
35... Kh8 36. Rf8# { 5.R2(2) } 1-0
```

[Fully annotated PGN](../examples/krk-quarter-illustrated-longest.pgn)


## Scope and sources

These are selected legal examples. Rule coverage is not a proof of correctness over all starts. They use White to move with a zero half-move clock. The complete PGNs are checked against the current stateful controllers and an independent chess library.

Production source commit: `970a2904ed1a5c958729d3f1aa303e47f374c2d4`. Runtime source identity: `443117dacc17f82e`. The diagrams and captions are generated from the PGNs by [the guide builder](../../../tools/build_illustrated_guides.py). See [reproduction and artwork credits](README.md).
