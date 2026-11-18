# KRK half-board: an illustrated companion

Build a fence. Keep it. Drive Black to the edge.

[Printable PDF](../../../output/pdf/krk-half-board-illustrated.pdf) | [Exact playing instructions](../krk-half-board-method.md)

Development companion. These examples explain the existing instructions and add no playing rule.

## See the plan

A rook fence (the rook's rank or file, which bounds the half cage) separates the kings. Our king approaches behind it; opposition lets the rook check and make Black retreat. The first game starts with a cage already built: the king approaches diagonally and then straight, an opposition check forces a retreat, and a later mate-trap check leads to mate. The next games show how edge and corner moves build the fence when our king blocks the direct route. Once the fence exists, tightening, evading and waiting prepare the next check. A check in king opposition mates at the edge. A check with mate trap either shrinks the cage or is followed by a two-move manoeuvre that mates.

Phase 0 prevents the corner stalemate and mates with three rook moves. Phase 1 builds the half cage. Phase 2 selects and keeps rank or file play, shrinks the cage and mates.

| Build the fence | Tighten the fence | Check at the edge |
| --- | --- | --- |
| ![Build the fence](images/krk-half-board/overview-1.svg) | ![Tighten the fence](images/krk-half-board/overview-2.svg) | ![Check at the edge](images/krk-half-board/overview-3.svg) |
| The rook separates the kings. Black has replied; choose rank play now. | The rank cage is down to depth two: the rook's rank and rank 1. | Opposition plus the rook check ends the game. |

The overview pictures are checkpoints after Black's reply (or at mate). Each walkthrough diagram is before White's decision: the orange arrow shows White's move, and the smaller blue arrow shows Black's following reply. These are successive moves. A mating diagram shows the result after White's move, with no reply arrow. Pale shading marks the current cage. In a mating diagram Black's king stands on the rook's rank or file, so there is no half cage; any pale squares are that rank or file. A green ring marks the king approach square when the illustrated rule uses it.

These games use the core method and keep the chosen direction. The overview checkpoints come from Game 2.

Game 1 combines the diagonal-then-straight king approach, an opposition-check shrink and the mate-trap refusal finish. Its move-5 caption and PGN also show the retreat alternative. The following walkthroughs show all seven rules in each direction, including both replies to the mate trap. The short cases add phase zero, rule 1.4 and another interior opposition check.

Read each move with its phase and rule label. The reason describes that move; the linked instruction document supplies the full priority order and all permitted choices. The Black replies are selected illustrations, not longest-defence claims. The longest defence is shown after the short entry cases.

## Game 1: Both checking techniques in one game

White king a2, rook d5; Black king b6. White to move.

[Download the complete annotated PGN](../examples/krk-half-illustrated-both-checks.pgn)

This complete game takes 7 White moves.

### Game 1, move 1: Kb3

**Phase 2 - 2.R6: King approach.**

![KRK half-board, game 1, move 1; White to move](images/krk-half-board/krk-half-illustrated-both-checks-01.svg)

Black's king is on b6, so the current king approach square is c4, behind the rook's fifth-rank fence. From a2 our king shares neither rank nor file with c4: take the diagonal step to b3.

Black replies **1... Ka6**.

### Game 1, move 2: Kb4

**Phase 2 - 2.R6: King approach.**

![KRK half-board, game 1, move 2; White to move](images/krk-half-board/krk-half-illustrated-both-checks-02.svg)

Recompute the approach square after Black's move: with Black on a6, it is now b4. Our king on b3 shares its file, so step straight up the b-file. The first two king moves are diagonal, then straight; the approach square is determined anew each turn.

Black replies **2... Kb6**.

### Game 1, move 3: Rd6+

**Phase 2 - 2.R4: Check in king opposition.**

![KRK half-board, game 1, move 3; White to move](images/krk-half-board/krk-half-illustrated-both-checks-03.svg)

The kings on b4 and b6 are in opposition. Check on Black's rank. Our king excludes the fifth-rank escapes, and the rook controls the sixth rank, so every legal reply retreats to rank 7. After the selected ...Kb7, the rank cage has shrunk from depth four to depth three.

Black replies **3... Kb7**.

### Game 1, move 4: Kc5

**Phase 2 - 2.R6: King approach.**

![KRK half-board, game 1, move 4; White to move](images/krk-half-board/krk-half-illustrated-both-checks-04.svg)

The rook now holds the sixth rank. Recompute the king approach square: c5. From b4, step diagonally to c5. Black's reply ...Ka7 creates the mate-trap position.

Black replies **4... Ka7**.

### Game 1, move 5: Rd7+

**Phase 2 - 2.R5: Check with mate trap.**

![KRK half-board, game 1, move 5; White to move](images/krk-half-board/krk-half-illustrated-both-checks-05.svg)

Use the second checking technique: our king is on file c, Black on file a, with the rook on the rank between them. After 5...Ka8 or 5...Kb8, the seventh-rank fence leaves a depth-two cage. Here Black refuses that retreat with 5...Ka6, losing the rank cage but allowing the prescribed mate in two. The PGN also includes the complete retreat variation: 5...Ka8 6.Kb6 Kb8 7.Rd8#.

Black replies **5... Ka6**.

### Game 1, move 6: Rh7

**Phase 2 - 2.R5(1): Rook waiting move.**

![KRK half-board, game 1, move 6; White to move](images/krk-half-board/krk-half-illustrated-both-checks-06.svg)

Continue the mate-trap manoeuvre directly. Move the rook along its rank to h7, the edge file farthest from Black's a-file. Our king excludes the b-file escapes; Black can only reply ...Ka5.

Black replies **6... Ka5**.

### Game 1, move 7: Ra7#

**Phase 2 - 2.R5(2): File mate.**

![KRK half-board, game 1, move 7; after checkmate](images/krk-half-board/krk-half-illustrated-both-checks-07.svg)

Complete the manoeuvre: move the rook along its rank onto Black's a-file. Our king c5 covers b4, b5 and b6. This is file mate, reached in the same game as the earlier opposition-check shrink.

**After White's move: checkmate.**

## Game 2: Rank play: the horizontal fence

White king c4, rook c5; Black king b2. White to move.

[Download the complete annotated PGN](../examples/krk-half-illustrated-rank.pgn)

This complete game takes 12 White moves.

### Game 2, move 1: Rc8

**Phase 1 - 1.2: Reach a king-free edge line.**

![KRK half-board, game 2, move 1; White to move](images/krk-half-board/krk-half-illustrated-rank-01.svg)

Our king c4 blocks Rc3, the only rank fence between the kings. Their adjacent files leave no file fence. Rc8 begins the edge preparation.

Black replies **1... Kc1**.

### Game 2, move 2: Rh8

**Phase 1 - 1.3: Go to a corner.**

![KRK half-board, game 2, move 2; White to move](images/krk-half-board/krk-half-illustrated-rank-02.svg)

After ...Kc1, our king c4 still blocks the rook's descent. Rh8 changes to an unobstructed file; after the reply the rook can descend to h3.

Black replies **2... Kd2**.

### Game 2, move 3: Rh3

**Phase 1 - 1.1: Half cage now.**

![KRK half-board, game 2, move 3; White to move](images/krk-half-board/krk-half-illustrated-rank-03.svg)

From h8 the rook can descend past our king. Rh3 separates our king c4 from Black's king d2. After ...Ke2, choose rank play.

Black replies **3... Ke2**.

### Game 2, move 4: Kd4

**Phase 2 - 2.R6: King approach.**

![KRK half-board, game 2, move 4; White to move](images/krk-half-board/krk-half-illustrated-rank-04.svg)

Recompute the king approach square from the current position: d4. Step towards it while the rook holds its fence.

Black replies **4... Kf2**.

### Game 2, move 5: Ke4

**Phase 2 - 2.R6: King approach.**

![KRK half-board, game 2, move 5; White to move](images/krk-half-board/krk-half-illustrated-rank-05.svg)

Recompute the king approach square from the current position: e4. Step towards it while the rook holds its fence.

Black replies **5... Kg1**.

### Game 2, move 6: Ra3

**Phase 2 - 2.R2: Tightening square attacked.**

![KRK half-board, game 2, move 6; White to move](images/krk-half-board/krk-half-illustrated-rank-06.svg)

The one-square tightening destination is attacked. Move along the fence to the edge farthest from Black; do not tighten yet.

Black replies **6... Kf2**.

### Game 2, move 7: Rb3

**Phase 2 - 2.R7: Rook waiting move.**

![KRK half-board, game 2, move 7; White to move](images/krk-half-board/krk-half-illustrated-rank-07.svg)

Our king is already on its approach square. The rook is at the far end, so move it one square inward along the fence.

Black replies **7... Ke1**.

### Game 2, move 8: Rb2

**Phase 2 - 2.R1: Tighten the rank cage.**

![KRK half-board, game 2, move 8; White to move](images/krk-half-board/krk-half-illustrated-rank-08.svg)

Move the fence towards Black as far as the safe tightening permits. The held playing direction stays the same.

Black replies **8... Kd1**.

### Game 2, move 9: Ke3

**Phase 2 - 2.R6: King approach.**

![KRK half-board, game 2, move 9; White to move](images/krk-half-board/krk-half-illustrated-rank-09.svg)

Recompute the king approach square from the current position: e3. Step towards it while the rook holds its fence.

Black replies **9... Kc1**.

### Game 2, move 10: Rh2

**Phase 2 - 2.R3: Evade rook.**

![KRK half-board, game 2, move 10; White to move](images/krk-half-board/krk-half-illustrated-rank-10.svg)

Black attacks the rook. Evade along the fence to the specified far edge before considering a check or king approach.

Black replies **10... Kd1**.

### Game 2, move 11: Rg2

**Phase 2 - 2.R7: Rook waiting move.**

![KRK half-board, game 2, move 11; White to move](images/krk-half-board/krk-half-illustrated-rank-11.svg)

Our king is already on its approach square. The rook is at the far end, so move it one square inward along the fence.

Black replies **11... Ke1**.

### Game 2, move 12: Rg1#

**Phase 2 - 2.R4: Check in king opposition.**

![KRK half-board, game 2, move 12; after checkmate](images/krk-half-board/krk-half-illustrated-rank-12.svg)

The kings are in opposition. The rook moves along its file onto Black's rank to check; on the edge rank this is checkmate.

**After White's move: checkmate.**

## Game 3: File play: the same plan turned sideways

White king d3, rook e3; Black king b2. White to move.

[Download the complete annotated PGN](../examples/krk-half-illustrated-file.pgn)

This complete game takes 12 White moves.

### Game 3, move 1: Rh3

**Phase 1 - 1.2: Reach a king-free edge line.**

![KRK half-board, game 3, move 1; White to move](images/krk-half-board/krk-half-illustrated-file-01.svg)

Our king d3 blocks Rc3, the only file fence between the kings. Their adjacent ranks leave no rank fence. Rh3 begins the edge preparation.

Black replies **1... Ka3**.

### Game 3, move 2: Rh8

**Phase 1 - 1.3: Go to a corner.**

![KRK half-board, game 3, move 2; White to move](images/krk-half-board/krk-half-illustrated-file-02.svg)

After ...Ka3, our king d3 still blocks the rook's route left. Rh8 changes to an unobstructed rank; after the reply the rook can reach c8.

Black replies **2... Kb4**.

### Game 3, move 3: Rc8

**Phase 1 - 1.1: Half cage now.**

![KRK half-board, game 3, move 3; White to move](images/krk-half-board/krk-half-illustrated-file-03.svg)

From h8 the rook can cross past our king. Rc8 separates our king d3 from Black's king b4. After ...Kb5, choose file play.

Black replies **3... Kb5**.

### Game 3, move 4: Kd4

**Phase 2 - 2.F6: King approach.**

![KRK half-board, game 3, move 4; White to move](images/krk-half-board/krk-half-illustrated-file-04.svg)

Recompute the king approach square from the current position: d4. Step towards it while the rook holds its fence.

Black replies **4... Kb6**.

### Game 3, move 5: Kd5

**Phase 2 - 2.F6: King approach.**

![KRK half-board, game 3, move 5; White to move](images/krk-half-board/krk-half-illustrated-file-05.svg)

Recompute the king approach square from the current position: d5. Step towards it while the rook holds its fence.

Black replies **5... Ka7**.

### Game 3, move 6: Rc1

**Phase 2 - 2.F2: Tightening square attacked.**

![KRK half-board, game 3, move 6; White to move](images/krk-half-board/krk-half-illustrated-file-06.svg)

The one-square tightening destination is attacked. Move along the fence to the edge farthest from Black; do not tighten yet.

Black replies **6... Kb6**.

### Game 3, move 7: Rc2

**Phase 2 - 2.F7: Rook waiting move.**

![KRK half-board, game 3, move 7; White to move](images/krk-half-board/krk-half-illustrated-file-07.svg)

Our king is already on its approach square. The rook is at the far end, so move it one square inward along the fence.

Black replies **7... Ka5**.

### Game 3, move 8: Rb2

**Phase 2 - 2.F1: Tighten the file cage.**

![KRK half-board, game 3, move 8; White to move](images/krk-half-board/krk-half-illustrated-file-08.svg)

Move the fence towards Black as far as the safe tightening permits. The held playing direction stays the same.

Black replies **8... Ka4**.

### Game 3, move 9: Kc5

**Phase 2 - 2.F6: King approach.**

![KRK half-board, game 3, move 9; White to move](images/krk-half-board/krk-half-illustrated-file-09.svg)

Recompute the king approach square from the current position: c5. Step towards it while the rook holds its fence.

Black replies **9... Ka3**.

### Game 3, move 10: Rb8

**Phase 2 - 2.F3: Evade rook.**

![KRK half-board, game 3, move 10; White to move](images/krk-half-board/krk-half-illustrated-file-10.svg)

Black attacks the rook. Evade along the fence to the specified far edge before considering a check or king approach.

Black replies **10... Ka4**.

### Game 3, move 11: Rb7

**Phase 2 - 2.F7: Rook waiting move.**

![KRK half-board, game 3, move 11; White to move](images/krk-half-board/krk-half-illustrated-file-11.svg)

Our king is already on its approach square. The rook is at the far end, so move it one square inward along the fence.

Black replies **11... Ka5**.

### Game 3, move 12: Ra7#

**Phase 2 - 2.F4: Check in king opposition.**

![KRK half-board, game 3, move 12; after checkmate](images/krk-half-board/krk-half-illustrated-file-12.svg)

The kings are in opposition. The rook moves along its rank onto Black's file to check; on the edge file this is checkmate.

**After White's move: checkmate.**

## Game 4: Rank mate trap: Black retreats

White king c5, rook h6; Black king a7. White to move.

[Download the complete annotated PGN](../examples/krk-half-illustrated-rank-retreat.pgn)

This complete game takes 3 White moves.

### Game 4, move 1: Rh7+

**Phase 2 - 2.R5: Check with mate trap.**

![KRK half-board, game 4, move 1; White to move](images/krk-half-board/krk-half-illustrated-rank-retreat-01.svg)

The rank cage has depth three. Black's king is two ranks from ours with the rook's rank between them, and our king is on the c-file with Black on the a-file: Check with mate trap. Rh7+ checks on Black's rank. Here Black retreats to a8, on the far side of the rook's rank, leaving a rank cage of depth two: resume with 2.R1. The other replies are Kb8, where the same holds, and Ka6, on our king's side: see game 5.

Black replies **1... Ka8**.

### Game 4, move 2: Kb6

**Phase 2 - 2.R6: King approach.**

![KRK half-board, game 4, move 2; White to move](images/krk-half-board/krk-half-illustrated-rank-retreat-02.svg)

The earlier rules supply no move. Recompute the king approach square (b6) and move our king there while the rook holds the rank cage.

Black replies **2... Kb8**.

### Game 4, move 3: Rh8#

**Phase 2 - 2.R4: Check in king opposition.**

![KRK half-board, game 4, move 3; after checkmate](images/krk-half-board/krk-half-illustrated-rank-retreat-03.svg)

The kings are in opposition. The rook checks on the edge rank and mates.

**After White's move: checkmate.**

## Game 5: Rank mate trap: Black refuses to retreat

White king c3, rook h4; Black king a5. White to move.

[Download the complete annotated PGN](../examples/krk-half-illustrated-rank-refusal.pgn)

This complete game takes 3 White moves.

### Game 5, move 1: Rh5+

**Phase 2 - 2.R5: Check with mate trap.**

![KRK half-board, game 5, move 1; White to move](images/krk-half-board/krk-half-illustrated-rank-refusal-01.svg)

The rank cage has depth five. Black's king is two ranks from ours with the rook's rank between them, and our king is on the c-file with Black on the a-file: Check with mate trap. Rh5+ checks on Black's rank. Here Black steps to a4, on our king's side of the rook's rank, so there is no rank cage now: continue with the two-move manoeuvre. The other replies, Ka6 and Kb6, are on the far side: see game 4.

Black replies **1... Ka4**.

### Game 5, move 2: Rg5

**Phase 2 - 2.R5(1): Rook waiting move.**

![KRK half-board, game 5, move 2; White to move](images/krk-half-board/krk-half-illustrated-rank-refusal-02.svg)

The rook is already on the h-file, the edge file farthest from Black's file, so it moves one square inward: Rg5. Black has just one reply.

Black replies **2... Ka3**.

### Game 5, move 3: Ra5#

**Phase 2 - 2.R5(2): File mate.**

![KRK half-board, game 5, move 3; after checkmate](images/krk-half-board/krk-half-illustrated-rank-refusal-03.svg)

Move the rook along its rank onto Black's file: Ra5 mate. Our king on c3 covers b2, b3 and b4.

**After White's move: checkmate.**

## Game 6: File mate trap: Black retreats

White king e3, rook f8; Black king g1. White to move.

[Download the complete annotated PGN](../examples/krk-half-illustrated-file-retreat.pgn)

This complete game takes 3 White moves.

### Game 6, move 1: Rg8+

**Phase 2 - 2.F5: Check with mate trap.**

![KRK half-board, game 6, move 1; White to move](images/krk-half-board/krk-half-illustrated-file-retreat-01.svg)

The file cage has depth three. Black's king is two files from ours with the rook's file between them, and our king is on rank 3 with Black on rank 1: Check with mate trap. Rg8+ checks on Black's file. Here Black retreats to h1, on the far side of the rook's file, leaving a file cage of depth two: resume with 2.F1. The other replies are Kh2, where the same holds, and Kf1, on our king's side: see game 7.

Black replies **1... Kh1**.

### Game 6, move 2: Kf2

**Phase 2 - 2.F6: King approach.**

![KRK half-board, game 6, move 2; White to move](images/krk-half-board/krk-half-illustrated-file-retreat-02.svg)

The earlier rules supply no move. Recompute the king approach square (f2) and move our king there while the rook holds the file cage.

Black replies **2... Kh2**.

### Game 6, move 3: Rh8#

**Phase 2 - 2.F4: Check in king opposition.**

![KRK half-board, game 6, move 3; after checkmate](images/krk-half-board/krk-half-illustrated-file-retreat-03.svg)

The kings are in opposition. The rook checks on the edge file and mates.

**After White's move: checkmate.**

## Game 7: File mate trap: Black refuses to retreat

White king c3, rook d8; Black king e1. White to move.

[Download the complete annotated PGN](../examples/krk-half-illustrated-file-refusal.pgn)

This complete game takes 3 White moves.

### Game 7, move 1: Re8+

**Phase 2 - 2.F5: Check with mate trap.**

![KRK half-board, game 7, move 1; White to move](images/krk-half-board/krk-half-illustrated-file-refusal-01.svg)

The file cage has depth five. Black's king is two files from ours with the rook's file between them, and our king is on rank 3 with Black on rank 1: Check with mate trap. Re8+ checks on Black's file. Here Black steps to d1, on our king's side of the rook's file, so there is no file cage now: continue with the two-move manoeuvre. The other replies, Kf1 and Kf2, are on the far side: see game 6.

Black replies **1... Kd1**.

### Game 7, move 2: Re7

**Phase 2 - 2.F5(1): Rook waiting move.**

![KRK half-board, game 7, move 2; White to move](images/krk-half-board/krk-half-illustrated-file-refusal-02.svg)

The rook is already on rank 8, the edge rank farthest from Black's rank, so it moves one square inward: Re7. Black has just one reply.

Black replies **2... Kc1**.

### Game 7, move 3: Re1#

**Phase 2 - 2.F5(2): Rank mate.**

![KRK half-board, game 7, move 3; after checkmate](images/krk-half-board/krk-half-illustrated-file-refusal-03.svg)

Move the rook along its file onto Black's rank: Re1 mate. Our king on c3 covers b2, c2 and d2.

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

### 2.R4: an interior opposition check

White king c5, rook a6; Black king c7. White to move.

![2.R4: an interior opposition check; White to move](images/krk-half-board/krk-half-illustrated-interior-check-01.svg)

Only a rank cage exists, so select rank play. The kings are in opposition. Ra7+ checks on an interior rank: it does not mate. Black must retreat to rank 8; the selected reply is ...Kc8. Continue with 2.R1 after the reply.

**Complete line:** 1. Ra7+ Kc8 2. Kd6 Kd8 3. Ra8# 1-0

[Annotated PGN](../examples/krk-half-illustrated-interior-check.pgn)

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
| 1.1 - Half cage now | Game 2, move 3 |
| 1.2 - Reach a king-free edge line | Game 2, move 1 |
| 1.3 - Go to a corner | Game 2, move 2 |
| 1.4 - Go to another corner | 1.4: the rook already occupies a corner |
| 2.R1 - Tighten the rank cage | Game 2, move 8 |
| 2.R2 - Tightening square attacked | Game 2, move 6 |
| 2.R3 - Evade rook | Game 2, move 10 |
| 2.R4 - Check in king opposition | Game 1, move 3 |
| 2.R5 - Check with mate trap | Game 1, move 5 |
| 2.R5(1) - Rook waiting move | Game 1, move 6 |
| 2.R5(2) - File mate | Game 1, move 7 |
| 2.R6 - King approach | Game 1, move 1 |
| 2.R7 - Rook waiting move | Game 2, move 7 |
| 2.F1 - Tighten the file cage | Game 3, move 8 |
| 2.F2 - Tightening square attacked | Game 3, move 6 |
| 2.F3 - Evade rook | Game 3, move 10 |
| 2.F4 - Check in king opposition | Game 3, move 12 |
| 2.F5 - Check with mate trap | Game 6, move 1 |
| 2.F5(1) - Rook waiting move | Game 7, move 2 |
| 2.F5(2) - Rank mate | Game 7, move 3 |
| 2.F6 - King approach | Game 3, move 4 |
| 2.F7 - Rook waiting move | Game 3, move 7 |

## Scope and sources

These are selected legal examples. Rule coverage is not a proof of correctness over all starts and is not a human usability trial. They use White to move with a zero half-move clock. The complete PGNs are checked against the current stateful controllers and an independent chess library.

Each annotated PGN records its original source commit and runtime identity. The diagrams and captions are generated from the PGNs by [the guide builder](../../../tools/build_illustrated_guides.py). See [reproduction and artwork credits](README.md).
