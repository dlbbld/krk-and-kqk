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
| The rook separates the kings. Black has replied; choose rank play now. The cage has depth five. | Black retreats after the mate-trap check. The rank cage is now down to depth two. | Opposition plus the rook check ends the game. |

The overview pictures are checkpoints after Black's reply (or at mate). Each walkthrough diagram is before White's decision: the orange arrow shows White's move, and the smaller blue arrow shows Black's following reply. These are successive moves. A mating diagram shows the result after White's move, with no reply arrow. Pale shading marks the current cage. In a mating diagram Black's king stands on the rook's rank or file, so there is no half cage; any pale squares are that rank or file. A green ring marks the king approach square when the illustrated rule uses it.

Both games start without a cage and keep the chosen direction after building it. Game 2 exchanges ranks and files in Game 1. The overview checkpoints come from Game 1.

Each of the two games builds a cage and shows all seven rules in its chosen direction. At move 10, first follow the refusal variation to mate; then return to the main line, where Black retreats and play continues to an opposition mate. The first two king approach moves are diagonal, then straight. Short entry cases cover phase zero and alternative cage-building routes.

Read each move with its phase and rule label. The reason describes that move; the linked instruction document supplies the full priority order and all permitted choices. The Black replies are selected illustrations, not longest-defence claims. The longest defence is shown after the short entry cases.

## Game 1: Rank play: build, shrink and mate

White king c3, rook e7; Black king c5. White to move.

[Download the complete annotated PGN](../examples/krk-half-illustrated-complete-rank.pgn)

This complete game takes 12 White moves in the main line.

### Game 1, move 1: Re4

**Phase 1 - 1.1: Half cage now.**

![KRK half-board, game 1, move 1; White to move](images/krk-half-board/krk-half-illustrated-complete-rank-01.svg)

No half cage exists initially. Move the rook between the kings to e4. After Black replies, select rank play: the first rank cage has depth five.

Black replies **1... Kd5**.

### Game 1, move 2: Rh4

**Phase 2 - 2.R3: Evade rook.**

![KRK half-board, game 1, move 2; White to move](images/krk-half-board/krk-half-illustrated-complete-rank-02.svg)

Black attacks the rook on e4. Evade along the fence to h4, the edge farthest from Black. Keep rank play.

Black replies **2... Kc6**.

### Game 1, move 3: Rh5

**Phase 2 - 2.R1: Tighten the rank cage.**

![KRK half-board, game 1, move 3; White to move](images/krk-half-board/krk-half-illustrated-complete-rank-03.svg)

Tighten the fence from h4 to h5. The destination is safe; the square beyond it is attacked by Black. The rank cage now has depth four.

Black replies **3... Kd6**.

### Game 1, move 4: Kd4

**Phase 2 - 2.R6: King approach.**

![KRK half-board, game 1, move 4; White to move](images/krk-half-board/krk-half-illustrated-complete-rank-04.svg)

Determine the king approach square: e4. From c3, move diagonally towards it to d4. The rook keeps the fence.

Black replies **4... Ke6**.

### Game 1, move 5: Ra5

**Phase 2 - 2.R7: Rook waiting move.**

![KRK half-board, game 1, move 5; White to move](images/krk-half-board/krk-half-illustrated-complete-rank-05.svg)

After Black moves, our king is already on the newly determined approach square d4. Move the rook along the fence to the far edge a5; Black replies ...Kd6.

Black replies **5... Kd6**.

### Game 1, move 6: Ra6+

**Phase 2 - 2.R4: Check in king opposition.**

![KRK half-board, game 1, move 6; White to move](images/krk-half-board/krk-half-illustrated-complete-rank-06.svg)

The kings on d4 and d6 are in opposition. Check on Black's line. Every legal reply retreats, leaving a smaller rank cage of depth three.

Black replies **6... Kc7**.

### Game 1, move 7: Kd5

**Phase 2 - 2.R6: King approach.**

![KRK half-board, game 1, move 7; White to move](images/krk-half-board/krk-half-illustrated-complete-rank-07.svg)

The new approach square is d5. From d4, move straight along the file to d5. Our first two king approach moves have been diagonal, then straight.

Black replies **7... Kb8**.

### Game 1, move 8: Rh6

**Phase 2 - 2.R2: Tightening square attacked.**

![KRK half-board, game 1, move 8; White to move](images/krk-half-board/krk-half-illustrated-complete-rank-08.svg)

The tightening square a7 is attacked by Black on b8. Move the rook along its current fence to h6, the edge farthest from Black. Do not tighten on this move.

Black replies **8... Ka7**.

### Game 1, move 9: Kc5

**Phase 2 - 2.R6: King approach.**

![KRK half-board, game 1, move 9; White to move](images/krk-half-board/krk-half-illustrated-complete-rank-09.svg)

Determine the new approach square b5. Move straight from d5 towards it to c5. Black replies ...Kb7, giving the mate-trap checking position.

Black replies **9... Kb7**.

### Game 1, move 10: Rh7+

**Phase 2 - 2.R5: Check with mate trap.**

![KRK half-board, game 1, move 10; White to move](images/krk-half-board/krk-half-illustrated-complete-rank-10.svg)

Check with the mate trap. If Black refuses the smaller cage with 10...Ka6, follow the variation below to mate. In the main line Black retreats with 10...Ka8, leaving a depth-two rank cage.

Black replies **10... Ka8**.

### Game 1, variation after 10... Ka6: 11. Rg7

**Phase 2 - 2.R5(1): Rook waiting move.**

![KRK half-board, game 1, move 11; White to move](images/krk-half-board/krk-half-illustrated-complete-rank-variation-10-1-11.svg)

After 10...Ka6, complete the prescribed refusal manoeuvre. The rook is already on the far edge h7, so move it one square inward to g7. Black has only ...Ka5.

Black replies **11... Ka5**.

### Game 1, variation after 10... Ka6: 12. Ra7#

**Phase 2 - 2.R5(2): File mate.**

![KRK half-board, game 1, move 12; after checkmate](images/krk-half-board/krk-half-illustrated-complete-rank-variation-10-1-12.svg)

Move the rook onto Black's file. Our king c5 covers b4, b5 and b6: Ra7 is mate. This ends the variation. Return to 10...Ka8 for the main line.

**After White's move: checkmate.**

### Game 1, move 11: Kb6

**Phase 2 - 2.R6: King approach.**

![KRK half-board, game 1, move 11; White to move](images/krk-half-board/krk-half-illustrated-complete-rank-11.svg)

Return to the main line after 10...Ka8. The cage remains. The approach square is b6; move diagonally from c5 to b6. Black replies ...Kb8.

Black replies **11... Kb8**.

### Game 1, move 12: Rh8#

**Phase 2 - 2.R4: Check in king opposition.**

![KRK half-board, game 1, move 12; after checkmate](images/krk-half-board/krk-half-illustrated-complete-rank-12.svg)

The kings on b6 and b8 are in opposition. Check on the edge: Rh8 is mate.

**After White's move: checkmate.**

## Game 2: File play: build, shrink and mate

White king c3, rook g5; Black king e3. White to move.

[Download the complete annotated PGN](../examples/krk-half-illustrated-complete-file.pgn)

This complete game takes 12 White moves in the main line.

### Game 2, move 1: Rd5

**Phase 1 - 1.1: Half cage now.**

![KRK half-board, game 2, move 1; White to move](images/krk-half-board/krk-half-illustrated-complete-file-01.svg)

No half cage exists initially. Move the rook between the kings to d5. After Black replies, select file play: the first file cage has depth five.

Black replies **1... Ke4**.

### Game 2, move 2: Rd8

**Phase 2 - 2.F3: Evade rook.**

![KRK half-board, game 2, move 2; White to move](images/krk-half-board/krk-half-illustrated-complete-file-02.svg)

Black attacks the rook on d5. Evade along the fence to d8, the edge farthest from Black. Keep file play.

Black replies **2... Kf3**.

### Game 2, move 3: Re8

**Phase 2 - 2.F1: Tighten the file cage.**

![KRK half-board, game 2, move 3; White to move](images/krk-half-board/krk-half-illustrated-complete-file-03.svg)

Tighten the fence from d8 to e8. The destination is safe; the square beyond it is attacked by Black. The file cage now has depth four.

Black replies **3... Kf4**.

### Game 2, move 4: Kd4

**Phase 2 - 2.F6: King approach.**

![KRK half-board, game 2, move 4; White to move](images/krk-half-board/krk-half-illustrated-complete-file-04.svg)

Determine the king approach square: d5. From c3, move diagonally towards it to d4. The rook keeps the fence.

Black replies **4... Kf5**.

### Game 2, move 5: Re1

**Phase 2 - 2.F7: Rook waiting move.**

![KRK half-board, game 2, move 5; White to move](images/krk-half-board/krk-half-illustrated-complete-file-05.svg)

After Black moves, our king is already on the newly determined approach square d4. Move the rook along the fence to the far edge e1; Black replies ...Kf4.

Black replies **5... Kf4**.

### Game 2, move 6: Rf1+

**Phase 2 - 2.F4: Check in king opposition.**

![KRK half-board, game 2, move 6; White to move](images/krk-half-board/krk-half-illustrated-complete-file-06.svg)

The kings on d4 and f4 are in opposition. Check on Black's line. Every legal reply retreats, leaving a smaller file cage of depth three.

Black replies **6... Kg3**.

### Game 2, move 7: Ke4

**Phase 2 - 2.F6: King approach.**

![KRK half-board, game 2, move 7; White to move](images/krk-half-board/krk-half-illustrated-complete-file-07.svg)

The new approach square is e4. From d4, move straight along the rank to e4. Our first two king approach moves have been diagonal, then straight.

Black replies **7... Kh2**.

### Game 2, move 8: Rf8

**Phase 2 - 2.F2: Tightening square attacked.**

![KRK half-board, game 2, move 8; White to move](images/krk-half-board/krk-half-illustrated-complete-file-08.svg)

The tightening square g1 is attacked by Black on h2. Move the rook along its current fence to f8, the edge farthest from Black. Do not tighten on this move.

Black replies **8... Kg1**.

### Game 2, move 9: Ke3

**Phase 2 - 2.F6: King approach.**

![KRK half-board, game 2, move 9; White to move](images/krk-half-board/krk-half-illustrated-complete-file-09.svg)

Determine the new approach square e2. Move straight from e4 towards it to e3. Black replies ...Kg2, giving the mate-trap checking position.

Black replies **9... Kg2**.

### Game 2, move 10: Rg8+

**Phase 2 - 2.F5: Check with mate trap.**

![KRK half-board, game 2, move 10; White to move](images/krk-half-board/krk-half-illustrated-complete-file-10.svg)

Check with the mate trap. If Black refuses the smaller cage with 10...Kf1, follow the variation below to mate. In the main line Black retreats with 10...Kh1, leaving a depth-two file cage.

Black replies **10... Kh1**.

### Game 2, variation after 10... Kf1: 11. Rg7

**Phase 2 - 2.F5(1): Rook waiting move.**

![KRK half-board, game 2, move 11; White to move](images/krk-half-board/krk-half-illustrated-complete-file-variation-10-1-11.svg)

After 10...Kf1, complete the prescribed refusal manoeuvre. The rook is already on the far edge g8, so move it one square inward to g7. Black has only ...Ke1.

Black replies **11... Ke1**.

### Game 2, variation after 10... Kf1: 12. Rg1#

**Phase 2 - 2.F5(2): Rank mate.**

![KRK half-board, game 2, move 12; after checkmate](images/krk-half-board/krk-half-illustrated-complete-file-variation-10-1-12.svg)

Move the rook onto Black's rank. Our king e3 covers d2, e2 and f2: Rg1 is mate. This ends the variation. Return to 10...Kh1 for the main line.

**After White's move: checkmate.**

### Game 2, move 11: Kf2

**Phase 2 - 2.F6: King approach.**

![KRK half-board, game 2, move 11; White to move](images/krk-half-board/krk-half-illustrated-complete-file-11.svg)

Return to the main line after 10...Kh1. The cage remains. The approach square is f2; move diagonally from e3 to f2. Black replies ...Kh2.

Black replies **11... Kh2**.

### Game 2, move 12: Rh8#

**Phase 2 - 2.F4: Check in king opposition.**

![KRK half-board, game 2, move 12; after checkmate](images/krk-half-board/krk-half-illustrated-complete-file-12.svg)

The kings on f2 and h2 are in opposition. Check on the edge: Rh8 is mate.

**After White's move: checkmate.**

## Short entry cases

These cases explain entries that cannot all occur in the same ordinary game. Each diagram shows the first decision; the linked PGN contains the complete continuation to mate.

### 0.2: stalemate prevention first, although a file cage exists

White king c1, rook b2; Black king a1. White to move.

![0.2: stalemate prevention first, although a file cage exists; White to move](images/krk-half-board/krk-half-illustrated-trap-rank-01.svg)

A file cage already exists: the rook's b-file separates the kings. Phase zero is checked first, and its entry condition holds: Black's king is in a corner, the kings are in opposition on the first rank, and the rook is on the second. Phase zero ends in mate, so phases one and two are not entered. The first move takes the rook along its file one square further from the kings' rank. Black has one reply.

**Complete line:** 1. Rb3 Ka2 2. Rc3 Ka1 3. Ra3# 1-0

[Annotated PGN](../examples/krk-half-illustrated-trap-rank.pgn)

### 0.1: stalemate prevention with the kings sharing a file

White king a3, rook b6; Black king a1. White to move.

![0.1: stalemate prevention with the kings sharing a file; White to move](images/krk-half-board/krk-half-illustrated-trap-01.svg)

The kings share the a-file. Rb2 would be stalemate. The first move of the manoeuvre takes the rook along its rank one square further from the kings' file. Black has one reply.

**Complete line:** 1. Rc6 Kb1 2. Rc7 Ka1 3. Rc1# 1-0

[Annotated PGN](../examples/krk-half-illustrated-trap.pgn)

### 1.4: the rook already occupies a corner

White king e1, rook h1; Black king c1. White to move.

![1.4: the rook already occupies a corner; White to move](images/krk-half-board/krk-half-illustrated-corner-01.svg)

The rook is already in a corner. Move to another safe corner, then resume at 1.1.

**Complete line:** 1. Rh8 Kb1 2. Rc8 Ka1 3. Rb8 Ka2 4. Kd2 Ka1 5. Kc2 Ka2 6. Ra8# 1-0

[Annotated PGN](../examples/krk-half-illustrated-corner.pgn)

### 1.2 and 1.3: prepare an edge and a corner

White king c4, rook c5; Black king b2. White to move.

![1.2 and 1.3: prepare an edge and a corner; White to move](images/krk-half-board/krk-half-illustrated-rank-01.svg)

Our king c4 blocks Rc3, the only rank fence between the kings. Their adjacent files leave no file fence. Rc8 begins the edge preparation.

**Complete line:** 1. Rc8 Kc1 2. Rh8 Kd2 3. Rh3 Ke2 4. Kd4 Kf2 5. Ke4 Kg1 6. Ra3 Kf2 7. Rb3 Ke1 8. Rb2 Kd1 9. Ke3 Kc1 10. Rh2 Kd1 11. Rg2 Ke1 12. Rg1# 1-0

[Annotated PGN](../examples/krk-half-illustrated-rank.pgn)

## The longest defence: 37 White moves

White king a1, rook c1; Black king b3. White to move.

![The longest defence: 37 White moves; White to move](images/krk-half-board/krk-half-illustrated-longest-01.svg)

Rc2 would build a rank cage, but Black's king could capture the rook there. Rh1 reaches a king-free edge file. After 1... Kc2, Rb1 builds the file cage; after Black's reply, choose and keep file play. This complete line ends on White move 37, the longest game the method permits when all permitted White choices and legal Black replies are considered.

**Complete line, with the rule of each White move:** 1. Rh1 (1.2) Kc2 2. Rb1 (1.1) Kd2 3. Rb8 (2.F2) Kc3 4. Ka2 (2.F6) Kc4 5. Ka3 (2.F6) Kc5 6. Ka4 (2.F6) Kc6 7. Ka5 (2.F6) Kc7 8. Rb1 (2.F3) Kc6 9. Rb2 (2.F7) Kc5 10. Rc2+ (2.F4) Kd4 11. Kb5 (2.F6) Kd3 12. Rc8 (2.F3) Kd2 13. Kb4 (2.F6) Kd3 14. Rc7 (2.F7) Kd2 15. Kb3 (2.F6) Kd3 16. Rd7+ (2.F4) Ke4 17. Kc4 (2.F6) Ke5 18. Rd1 (2.F7) Ke6 19. Kc5 (2.F6) Ke5 20. Re1+ (2.F4) Kf4 21. Kd5 (2.F6) Kf3 22. Kd4 (2.F6) Kf2 23. Re8 (2.F3) Kf3 24. Re7 (2.F7) Kf2 25. Kd3 (2.F6) Kf3 26. Rf7+ (2.F4) Kg4 27. Ke4 (2.F6) Kg5 28. Rf1 (2.F7) Kg6 29. Ke5 (2.F6) Kg5 30. Rg1+ (2.F4) Kh4 31. Kf5 (2.F6) Kh3 32. Kf4 (2.F6) Kh2 33. Rg8 (2.F3) Kh1 34. Kf3 (2.F6) Kh2 35. Rg7 (2.F7) Kh1 36. Kf2 (2.F6) Kh2 37. Rh7# (2.F4)

[Annotated PGN](../examples/krk-half-illustrated-longest.pgn)

## Rule map

The map gives the first illustrated occurrence of each rule. For 0.1 and 0.2, the diagram shows the first move of the manoeuvre and the complete line shows all three. Parenthesized numbers such as 0.1(1) and 2.R5(1) denote the numbered steps of the manoeuvre within that rule.

| Rule | First illustrated occurrence |
| --- | --- |
| 0.1(1) - Prepare rook waiting move | 0.1: stalemate prevention with the kings sharing a file |
| 0.2(1) - Prepare rook waiting move | 0.2: stalemate prevention first, although a file cage exists |
| 1.1 - Half cage now | Game 1, move 1 |
| 1.2 - Reach a king-free edge line | 1.2 and 1.3: prepare an edge and a corner |
| 1.4 - Go to another corner | 1.4: the rook already occupies a corner |
| 2.R1 - Tighten the rank cage | Game 1, move 3 |
| 2.R2 - Tightening square attacked | Game 1, move 8 |
| 2.R3 - Evade rook | Game 1, move 2 |
| 2.R4 - Check in king opposition | Game 1, move 6 |
| 2.R5 - Check with mate trap | Game 1, move 10 |
| 2.R5(1) - Rook waiting move | Game 1, variation, move 11 |
| 2.R5(2) - File mate | Game 1, variation, move 12 |
| 2.R6 - King approach | Game 1, move 4 |
| 2.R7 - Rook waiting move | Game 1, move 5 |
| 2.F1 - Tighten the file cage | Game 2, move 3 |
| 2.F2 - Tightening square attacked | Game 2, move 8 |
| 2.F3 - Evade rook | Game 2, move 2 |
| 2.F4 - Check in king opposition | Game 2, move 6 |
| 2.F5 - Check with mate trap | Game 2, move 10 |
| 2.F5(1) - Rook waiting move | Game 2, variation, move 11 |
| 2.F5(2) - Rank mate | Game 2, variation, move 12 |
| 2.F6 - King approach | Game 2, move 4 |
| 2.F7 - Rook waiting move | Game 2, move 5 |

## Scope and sources

These are selected legal examples. Rule coverage is not a proof of correctness over all starts. They use White to move with a zero half-move clock. The complete PGNs are checked against the current stateful controllers and an independent chess library.

Each annotated PGN records its original source commit and runtime identity. The diagrams and captions are generated from the PGNs by [the guide builder](../../../tools/build_illustrated_guides.py). See [reproduction and artwork credits](README.md).
