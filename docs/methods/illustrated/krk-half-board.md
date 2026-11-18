# KRK half-board: an illustrated companion

Build a fence. Keep it. Drive Black to the edge.

[Printable PDF](../../../output/pdf/krk-half-board-illustrated.pdf) | [Exact playing instructions](../krk-half-board-method.md)

Development companion. These examples explain the existing instructions and add no playing rule.

## See the plan

A rook fence (the rook's rank or file, which bounds the half cage) separates the kings. Our king approaches behind it. Both checking techniques can shrink the cage. A check in king opposition forces Black to retreat into a smaller cage; at the edge, it is mate. A check with mate trap either makes Black retreat into a smaller cage or, if Black refuses, allows the prescribed two-move finish: a rook waiting move, then mate. The mate-trap check itself is not the mating move. The games show how to build the fence, approach with the king, shrink the cage and complete the mate. Tightening, evading and waiting prepare the checks.

Phase 0 prevents the corner stalemate and mates with three rook moves. Phase 1 builds the half cage. Phase 2 selects and keeps rank or file play, shrinks the cage and mates.

| Build the fence | Shrink with the mate trap | Check at the edge |
| --- | --- | --- |
| ![Build the fence](images/krk-half-board/overview-1.svg) | ![Shrink with the mate trap](images/krk-half-board/overview-2.svg) | ![Check at the edge](images/krk-half-board/overview-3.svg) |
| First reach a king-free edge line, then a corner. Move 3 builds the depth-five cage. | Black retreats after the mate-trap check. The rank cage is now down to depth two. | Opposition plus the rook check ends the game. |

The overview pictures are checkpoints after Black's reply (or at mate). Each walkthrough diagram is before White's decision: the orange arrow shows White's move, and the smaller blue arrow shows Black's following reply. These are successive moves. A mating diagram shows the result after White's move, with no reply arrow. Pale shading marks the current cage. In a mating diagram Black's king stands on the rook's rank or file, so there is no half cage; any pale squares are that rank or file. A green ring marks the king approach square when the illustrated rule uses it.

Both games start without a cage and keep the chosen direction after building it. Game 2 exchanges ranks and files in Game 1. The overview checkpoints come from Game 1.

First follow the two phase-zero examples, each shown in three diagrams. The second exchanges ranks and files in the first. The two ordinary games then begin with 1.2, 1.3 and 1.1: reach a king-free edge line, reach a corner, then build the first cage on move 3. All seven rules of the chosen direction follow. At move 12, first follow the refusal variation to mate; then return to the main line with Black retreating. The first two king approach moves are diagonal, then straight.

Read each move with its phase and rule label. The reason describes that move; the linked instruction document supplies the full priority order and all permitted choices. The Black replies are selected illustrations, not longest-defence claims. The longest defence is shown last.

## Phase zero examples

Check phase zero before building or shrinking a cage. When its entry condition holds, follow the three rook moves to mate. The second example is the exact rank/file transpose of the first.

### 0.1 Stalemate prevention - sharing a file

White king a3, rook b6; Black king a1. White to move.

[Complete annotated PGN](../examples/krk-half-illustrated-trap.pgn)

#### 1. Prepare rook waiting move

White plays **Rc6**.

![0.1 Stalemate prevention - sharing a file, step 1; White to move](images/krk-half-board/krk-half-illustrated-trap-01.svg)

The kings share the a-file. Rb2 would be stalemate. The first move of the manoeuvre takes the rook along its rank one square further from the kings' file. Black has one reply.

Black replies **1... Kb1**.

#### 2. Rook waiting move

White plays **Rc7**.

![0.1 Stalemate prevention - sharing a file, step 2; White to move](images/krk-half-board/krk-half-illustrated-trap-02.svg)

The second move takes the rook one square along its file farther from Black's king's rank: Rc7. Black has one reply, back into the corner.

Black replies **2... Ka1**.

#### 3. Rank mate

White plays **Rc1#**.

![0.1 Stalemate prevention - sharing a file, step 3; after checkmate](images/krk-half-board/krk-half-illustrated-trap-03.svg)

The third move takes the rook along its file onto Black's rank: mate.

**Checkmate.**

### 0.2 Stalemate prevention - sharing a rank

White king c1, rook f2; Black king a1. White to move.

[Complete annotated PGN](../examples/krk-half-illustrated-phase-zero-file.pgn)

#### 1. Prepare rook waiting move

White plays **Rf3**.

![0.2 Stalemate prevention - sharing a rank, step 1; White to move](images/krk-half-board/krk-half-illustrated-phase-zero-file-01.svg)

The kings share the first rank. Rb2 would be stalemate. Move the rook one square along its file, farther from the kings' rank: Rf3. Black has only ...Ka2.

Black replies **1... Ka2**.

#### 2. Rook waiting move

White plays **Rg3**.

![0.2 Stalemate prevention - sharing a rank, step 2; White to move](images/krk-half-board/krk-half-illustrated-phase-zero-file-02.svg)

Move the rook one square along its rank, farther from Black's file: Rg3. Black has only ...Ka1, returning to the corner.

Black replies **2... Ka1**.

#### 3. File mate

White plays **Ra3#**.

![0.2 Stalemate prevention - sharing a rank, step 3; after checkmate](images/krk-half-board/krk-half-illustrated-phase-zero-file-03.svg)

Move the rook along its rank onto Black's file: Ra3 is mate. Our king c1 covers b1 and b2.

**Checkmate.**

## Game 1: Rank play: build, shrink and mate

White king c3, rook c2; Black king c5. White to move.

[Download the complete annotated PGN](../examples/krk-half-illustrated-complete-rank.pgn)

This complete game takes 14 White moves in the main line.

### Game 1, move 1: Rc1

**Phase 1 - 1.2: Reach a king-free edge line.**

![KRK half-board, game 1, move 1; White to move](images/krk-half-board/krk-half-illustrated-complete-rank-01.svg)

No half cage exists. Our king c3 blocks the rook from reaching c4 to separate the kings; they share a file, so no file cage can be built. Reach the king-free edge line with Rc1.

Black replies **1... Kb5**.

### Game 1, move 2: Ra1

**Phase 1 - 1.3: Go to a corner.**

![KRK half-board, game 1, move 2; White to move](images/krk-half-board/krk-half-illustrated-complete-rank-02.svg)

After ...Kb5, our king still blocks the route to c4, and the kings occupy adjacent files. No cage can be built yet. Move along the king-free edge line to the corner a1.

Black replies **2... Kc5**.

### Game 1, move 3: Ra4

**Phase 1 - 1.1: Half cage now.**

![KRK half-board, game 1, move 3; White to move](images/krk-half-board/krk-half-illustrated-complete-rank-03.svg)

From the corner, the rook can now reach a4 without crossing our king. Build the first rank cage on move three. After Black replies, choose rank play; the cage has depth five.

Black replies **3... Kb5**.

### Game 1, move 4: Rh4

**Phase 2 - 2.R3: Evade rook.**

![KRK half-board, game 1, move 4; White to move](images/krk-half-board/krk-half-illustrated-complete-rank-04.svg)

Black attacks the rook on a4. Evade along the fence to h4, the edge farthest from Black. Keep rank play.

Black replies **4... Kc5**.

### Game 1, move 5: Rh5+

**Phase 2 - 2.R4: Check in king opposition.**

![KRK half-board, game 1, move 5; White to move](images/krk-half-board/krk-half-illustrated-complete-rank-05.svg)

The kings on c3 and c5 are in opposition. Check on Black's line. Every legal reply retreats, leaving a smaller rank cage of depth four.

Black replies **5... Kd6**.

### Game 1, move 6: Kd4

**Phase 2 - 2.R6: King approach.**

![KRK half-board, game 1, move 6; White to move](images/krk-half-board/krk-half-illustrated-complete-rank-06.svg)

Determine the king approach square: e4. From c3, move diagonally towards it to d4. The rook keeps the fence.

Black replies **6... Ke6**.

### Game 1, move 7: Ra5

**Phase 2 - 2.R7: Rook waiting move.**

![KRK half-board, game 1, move 7; White to move](images/krk-half-board/krk-half-illustrated-complete-rank-07.svg)

After Black moves, our king is already on the newly determined approach square d4. Move the rook along the fence to the far edge a5; Black replies ...Kd7.

Black replies **7... Kd7**.

### Game 1, move 8: Ra6

**Phase 2 - 2.R1: Tighten the rank cage.**

![KRK half-board, game 1, move 8; White to move](images/krk-half-board/krk-half-illustrated-complete-rank-08.svg)

Tighten the fence from a5 to a6. This is the furthest safe rank that still separates the kings. The rank cage now has depth three.

Black replies **8... Kc7**.

### Game 1, move 9: Kd5

**Phase 2 - 2.R6: King approach.**

![KRK half-board, game 1, move 9; White to move](images/krk-half-board/krk-half-illustrated-complete-rank-09.svg)

The new approach square is d5. From d4, move straight along the file to d5. Our first two king approach moves have been diagonal, then straight.

Black replies **9... Kb8**.

### Game 1, move 10: Rh6

**Phase 2 - 2.R2: Tightening square attacked.**

![KRK half-board, game 1, move 10; White to move](images/krk-half-board/krk-half-illustrated-complete-rank-10.svg)

The tightening square a7 is attacked by Black on b8. Move the rook along its current fence to h6, the edge farthest from Black. Do not tighten on this move.

Black replies **10... Kb7**.

### Game 1, move 11: Kc5

**Phase 2 - 2.R6: King approach.**

![KRK half-board, game 1, move 11; White to move](images/krk-half-board/krk-half-illustrated-complete-rank-11.svg)

Determine the new approach square c5 and move straight from d5 to c5. Black replies ...Ka7, giving the mate-trap checking position.

Black replies **11... Ka7**.

### Game 1, move 12: Rh7+

**Phase 2 - 2.R5: Check with mate trap.**

![KRK half-board, game 1, move 12; White to move](images/krk-half-board/krk-half-illustrated-complete-rank-12.svg)

Check with the mate trap. If Black refuses the smaller cage with 12...Ka6, follow the variation below to mate. In the main line Black retreats with 12...Ka8, leaving a depth-two rank cage.

Black replies **12... Ka8**.

### Game 1, variation after 12... Ka6: 13. Rg7

**Phase 2 - 2.R5(1): Rook waiting move.**

![KRK half-board, game 1, move 13; White to move](images/krk-half-board/krk-half-illustrated-complete-rank-variation-12-1-13.svg)

After 12...Ka6, complete the prescribed refusal manoeuvre. The rook is already on the far edge h7, so move it one square inward to g7. Black has only ...Ka5.

Black replies **13... Ka5**.

### Game 1, variation after 12... Ka6: 14. Ra7#

**Phase 2 - 2.R5(2): File mate.**

![KRK half-board, game 1, move 14; after checkmate](images/krk-half-board/krk-half-illustrated-complete-rank-variation-12-1-14.svg)

Move the rook onto Black's file. Our king c5 covers b4, b5 and b6: Ra7 is mate. This ends the variation. Return to 12...Ka8 for the main line.

**After White's move: checkmate.**

### Game 1, move 13: Kb6

**Phase 2 - 2.R6: King approach.**

![KRK half-board, game 1, move 13; White to move](images/krk-half-board/krk-half-illustrated-complete-rank-13.svg)

Return to the main line after 12...Ka8. The cage remains. The approach square is b6; move diagonally from c5 to b6. Black replies ...Kb8.

Black replies **13... Kb8**.

### Game 1, move 14: Rh8#

**Phase 2 - 2.R4: Check in king opposition.**

![KRK half-board, game 1, move 14; after checkmate](images/krk-half-board/krk-half-illustrated-complete-rank-14.svg)

The kings on b6 and b8 are in opposition. Check on the edge: Rh8 is mate.

**After White's move: checkmate.**

## Game 2: File play: build, shrink and mate

White king c3, rook b3; Black king e3. White to move.

[Download the complete annotated PGN](../examples/krk-half-illustrated-complete-file.pgn)

This complete game takes 14 White moves in the main line.

### Game 2, move 1: Ra3

**Phase 1 - 1.2: Reach a king-free edge line.**

![KRK half-board, game 2, move 1; White to move](images/krk-half-board/krk-half-illustrated-complete-file-01.svg)

No half cage exists. Our king c3 blocks the rook from reaching d3 to separate the kings; they share a rank, so no rank cage can be built. Reach the king-free edge line with Ra3.

Black replies **1... Ke2**.

### Game 2, move 2: Ra1

**Phase 1 - 1.3: Go to a corner.**

![KRK half-board, game 2, move 2; White to move](images/krk-half-board/krk-half-illustrated-complete-file-02.svg)

After ...Ke2, our king still blocks the route to d3, and the kings occupy adjacent ranks. No cage can be built yet. Move along the king-free edge line to the corner a1.

Black replies **2... Ke3**.

### Game 2, move 3: Rd1

**Phase 1 - 1.1: Half cage now.**

![KRK half-board, game 2, move 3; White to move](images/krk-half-board/krk-half-illustrated-complete-file-03.svg)

From the corner, the rook can now reach d1 without crossing our king. Build the first file cage on move three. After Black replies, choose file play; the cage has depth five.

Black replies **3... Ke2**.

### Game 2, move 4: Rd8

**Phase 2 - 2.F3: Evade rook.**

![KRK half-board, game 2, move 4; White to move](images/krk-half-board/krk-half-illustrated-complete-file-04.svg)

Black attacks the rook on d1. Evade along the fence to d8, the edge farthest from Black. Keep file play.

Black replies **4... Ke3**.

### Game 2, move 5: Re8+

**Phase 2 - 2.F4: Check in king opposition.**

![KRK half-board, game 2, move 5; White to move](images/krk-half-board/krk-half-illustrated-complete-file-05.svg)

The kings on c3 and e3 are in opposition. Check on Black's line. Every legal reply retreats, leaving a smaller file cage of depth four.

Black replies **5... Kf4**.

### Game 2, move 6: Kd4

**Phase 2 - 2.F6: King approach.**

![KRK half-board, game 2, move 6; White to move](images/krk-half-board/krk-half-illustrated-complete-file-06.svg)

Determine the king approach square: d5. From c3, move diagonally towards it to d4. The rook keeps the fence.

Black replies **6... Kf5**.

### Game 2, move 7: Re1

**Phase 2 - 2.F7: Rook waiting move.**

![KRK half-board, game 2, move 7; White to move](images/krk-half-board/krk-half-illustrated-complete-file-07.svg)

After Black moves, our king is already on the newly determined approach square d4. Move the rook along the fence to the far edge e1; Black replies ...Kg4.

Black replies **7... Kg4**.

### Game 2, move 8: Rf1

**Phase 2 - 2.F1: Tighten the file cage.**

![KRK half-board, game 2, move 8; White to move](images/krk-half-board/krk-half-illustrated-complete-file-08.svg)

Tighten the fence from e1 to f1. This is the furthest safe file that still separates the kings. The file cage now has depth three.

Black replies **8... Kg3**.

### Game 2, move 9: Ke4

**Phase 2 - 2.F6: King approach.**

![KRK half-board, game 2, move 9; White to move](images/krk-half-board/krk-half-illustrated-complete-file-09.svg)

The new approach square is e4. From d4, move straight along the rank to e4. Our first two king approach moves have been diagonal, then straight.

Black replies **9... Kh2**.

### Game 2, move 10: Rf8

**Phase 2 - 2.F2: Tightening square attacked.**

![KRK half-board, game 2, move 10; White to move](images/krk-half-board/krk-half-illustrated-complete-file-10.svg)

The tightening square g1 is attacked by Black on h2. Move the rook along its current fence to f8, the edge farthest from Black. Do not tighten on this move.

Black replies **10... Kg2**.

### Game 2, move 11: Ke3

**Phase 2 - 2.F6: King approach.**

![KRK half-board, game 2, move 11; White to move](images/krk-half-board/krk-half-illustrated-complete-file-11.svg)

Determine the new approach square e3 and move straight from e4 to e3. Black replies ...Kg1, giving the mate-trap checking position.

Black replies **11... Kg1**.

### Game 2, move 12: Rg8+

**Phase 2 - 2.F5: Check with mate trap.**

![KRK half-board, game 2, move 12; White to move](images/krk-half-board/krk-half-illustrated-complete-file-12.svg)

Check with the mate trap. If Black refuses the smaller cage with 12...Kf1, follow the variation below to mate. In the main line Black retreats with 12...Kh1, leaving a depth-two file cage.

Black replies **12... Kh1**.

### Game 2, variation after 12... Kf1: 13. Rg7

**Phase 2 - 2.F5(1): Rook waiting move.**

![KRK half-board, game 2, move 13; White to move](images/krk-half-board/krk-half-illustrated-complete-file-variation-12-1-13.svg)

After 12...Kf1, complete the prescribed refusal manoeuvre. The rook is already on the far edge g8, so move it one square inward to g7. Black has only ...Ke1.

Black replies **13... Ke1**.

### Game 2, variation after 12... Kf1: 14. Rg1#

**Phase 2 - 2.F5(2): Rank mate.**

![KRK half-board, game 2, move 14; after checkmate](images/krk-half-board/krk-half-illustrated-complete-file-variation-12-1-14.svg)

Move the rook onto Black's rank. Our king e3 covers d2, e2 and f2: Rg1 is mate. This ends the variation. Return to 12...Kh1 for the main line.

**After White's move: checkmate.**

### Game 2, move 13: Kf2

**Phase 2 - 2.F6: King approach.**

![KRK half-board, game 2, move 13; White to move](images/krk-half-board/krk-half-illustrated-complete-file-13.svg)

Return to the main line after 12...Kh1. The cage remains. The approach square is f2; move diagonally from e3 to f2. Black replies ...Kh2.

Black replies **13... Kh2**.

### Game 2, move 14: Rh8#

**Phase 2 - 2.F4: Check in king opposition.**

![KRK half-board, game 2, move 14; after checkmate](images/krk-half-board/krk-half-illustrated-complete-file-14.svg)

The kings on f2 and h2 are in opposition. Check on the edge: Rh8 is mate.

**After White's move: checkmate.**

## The longest defence: 37 White moves

White king a1, rook c1; Black king b3. White to move.

![The longest defence: 37 White moves; White to move](images/krk-half-board/krk-half-illustrated-longest-01.svg)

Rc2 would build a rank cage, but Black's king could capture the rook there. Rh1 reaches a king-free edge file. After 1... Kc2, Rb1 builds the file cage; after Black's reply, choose and keep file play. This complete line ends on White move 37, the longest game the method permits when all permitted White choices and legal Black replies are considered.

**Complete line, with the rule of each White move:** 1. Rh1 (1.2) Kc2 2. Rb1 (1.1) Kd2 3. Rb8 (2.F2) Kc3 4. Ka2 (2.F6) Kc4 5. Ka3 (2.F6) Kc5 6. Ka4 (2.F6) Kc6 7. Ka5 (2.F6) Kc7 8. Rb1 (2.F3) Kc6 9. Rb2 (2.F7) Kc5 10. Rc2+ (2.F4) Kd4 11. Kb5 (2.F6) Kd3 12. Rc8 (2.F3) Kd2 13. Kb4 (2.F6) Kd3 14. Rc7 (2.F7) Kd2 15. Kb3 (2.F6) Kd3 16. Rd7+ (2.F4) Ke4 17. Kc4 (2.F6) Ke5 18. Rd1 (2.F7) Ke6 19. Kc5 (2.F6) Ke5 20. Re1+ (2.F4) Kf4 21. Kd5 (2.F6) Kf3 22. Kd4 (2.F6) Kf2 23. Re8 (2.F3) Kf3 24. Re7 (2.F7) Kf2 25. Kd3 (2.F6) Kf3 26. Rf7+ (2.F4) Kg4 27. Ke4 (2.F6) Kg5 28. Rf1 (2.F7) Kg6 29. Ke5 (2.F6) Kg5 30. Rg1+ (2.F4) Kh4 31. Kf5 (2.F6) Kh3 32. Kf4 (2.F6) Kh2 33. Rg8 (2.F3) Kh1 34. Kf3 (2.F6) Kh2 35. Rg7 (2.F7) Kh1 36. Kf2 (2.F6) Kh2 37. Rh7# (2.F4)

[Annotated PGN](../examples/krk-half-illustrated-longest.pgn)


## Scope and sources

These are selected legal examples. Rule coverage is not a proof of correctness over all starts. They use White to move with a zero half-move clock. The complete PGNs are checked against the current stateful controllers and an independent chess library.

Each annotated PGN records its original source commit and runtime identity. The diagrams and captions are generated from the PGNs by [the guide builder](../../../tools/build_illustrated_guides.py). See [reproduction and artwork credits](README.md).
