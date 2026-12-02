# KRK half-board: an illustrated companion

Build a fence, then move it closer. Drive Black to the edge.

[Printable PDF](../../../output/pdf/krk-half-board-illustrated.pdf) | [Exact playing instructions](../krk-half-board-method.md)

Development companion. These examples explain the existing instructions and add no playing rule.

## See the plan

Check first for the rare corner start, where three rook moves mate. Otherwise a rook fence (the rook's rank or file, which bounds the half cage) separates the kings. Our king approaches behind it. A check in king opposition is answered by a retreat into a smaller cage; at the edge, it is mate. A check with mate trap is answered either by that retreat or, if Black refuses, by the trap mate: a rook waiting move, then mate. The mate-trap check itself is not the mating move. The games show how to build the fence, approach with the king, shrink the cage and complete the mate. Tightening, evading and waiting prepare the checks.

Phase 0, the rare corner start, mates with three rook moves. Phase 1 builds the half cage. Phase 2 selects and keeps rank or file play, shrinks the cage and mates.

| Build the fence | The early mate trap | Check at the edge |
| --- | --- | --- |
| ![Build the fence](images/krk-half-board/overview-1.svg) | ![The early mate trap](images/krk-half-board/overview-2.svg) | ![Check at the edge](images/krk-half-board/overview-3.svg) |
| First reach the edge, then a corner. Move 3 builds the depth-five cage. | After 5...Kc6 the rank cage has depth four. The refusal 5...Ka4 mates on move 7. | After Black retreats from the trap, further shrinking and king play lead to mate on move 15. |

The overview pictures are checkpoints after Black's reply (or at mate). Each walkthrough diagram is before White's decision: the orange arrow shows White's move, and the smaller blue arrow shows Black's following reply. These are successive moves. A mating diagram shows the result after White's move, with no reply arrow. Pale shading marks the current cage. In a mating diagram Black's king stands on the rook's rank or file, so there is no half cage. Pale squares show the mating line, and the square of Black’s king is light orange. A green ring marks the king approach square. On a rook waiting move it shows why the preceding king approach was skipped: our king is already there.

Both games start without a cage and keep the chosen direction after building it. Game 2 exchanges ranks and files in Game 1. The overview checkpoints come from Game 1.

First follow the two phase-zero examples, each shown in three diagrams. The second exchanges ranks and files in the first. The file-mate example is named for the mating line; the kings start on the same rank. The two ordinary games then reach an edge line and a corner before building the cage on move 3. The mate-trap check comes early, on move 5: refusal ends in mate on move 7, while retreat leaves a depth-four cage and the main line continues to move 15. Follow the refusal variation first, then resume the retreating main line. The opposition check comes later, and all seven rules occur. The first two king approach moves are diagonal, then straight.

Read each move with its phase and rule label. The reason describes that move; the linked instruction document supplies the full priority order and all permitted choices. The Black replies are selected illustrations, not longest-defence claims. The longest defence is shown last.

## Phase zero examples

Check phase zero before building or shrinking a cage. When its entry condition holds, follow the three rook moves to mate. The second example exchanges ranks and files. Its filename refers to the mating file. A PGN’s StartingAxis header records the playing direction at the start.

### 0.1 Kings sharing a file

White king a3, rook b6; Black king a1. White to move.

[Complete annotated PGN](../examples/krk-half-illustrated-trap.pgn)

#### 1. Prepare rook waiting move

White plays **Rc6**.

![0.1 Kings sharing a file, step 1; White to move](images/krk-half-board/krk-half-illustrated-trap-01.svg)

The kings share the a-file. The kings are on file a, so the first move of the manoeuvre takes the rook to file c. Black has one reply.

Black replies **1... Kb1**.

#### 2. Rook waiting move

White plays **Rc7**.

![0.1 Kings sharing a file, step 2; White to move](images/krk-half-board/krk-half-illustrated-trap-02.svg)

The second move takes the rook one square along its file farther from Black's king's rank: Rc7. Black has one reply, back into the corner.

Black replies **2... Ka1**.

#### 3. Rank mate

White plays **Rc1#**.

![0.1 Kings sharing a file, step 3; after checkmate](images/krk-half-board/krk-half-illustrated-trap-03.svg)

The third move takes the rook onto Black's rank: mate.

**Checkmate.**

### 0.2 Kings sharing a rank

White king c1, rook f2; Black king a1. White to move.

[Complete annotated PGN](../examples/krk-half-illustrated-phase-zero-file.pgn)

#### 1. Prepare rook waiting move

White plays **Rf3**.

![0.2 Kings sharing a rank, step 1; White to move](images/krk-half-board/krk-half-illustrated-phase-zero-file-01.svg)

The kings share the first rank. The kings are on rank 1, so move the rook to rank 3: Rf3. Black has only ...Ka2.

Black replies **1... Ka2**.

#### 2. Rook waiting move

White plays **Rg3**.

![0.2 Kings sharing a rank, step 2; White to move](images/krk-half-board/krk-half-illustrated-phase-zero-file-02.svg)

Move the rook one square along its rank, farther from Black's file: Rg3. Black has only ...Ka1, returning to the corner.

Black replies **2... Ka1**.

#### 3. File mate

White plays **Ra3#**.

![0.2 Kings sharing a rank, step 3; after checkmate](images/krk-half-board/krk-half-illustrated-phase-zero-file-03.svg)

Move the rook onto Black's file: Ra3 is mate. Our king c1 covers b1 and b2.

**Checkmate.**

## Game 1: Rank play: build, shrink and mate

White king c3, rook c2; Black king c5. White to move.

[Download the complete annotated PGN](../examples/krk-half-illustrated-complete-rank.pgn)

This complete game takes 15 White moves in the main line.

### Game 1, move 1: Rc1

**Phase 1 - 1.2: Reach the edge.**

![KRK half-board, game 1, move 1; White to move](images/krk-half-board/krk-half-illustrated-complete-rank-01.svg)

No half cage exists. Our king c3 blocks the rook from reaching c4 to separate the kings; they share a file, so no file cage can be built. Rc1, Ra2 and Rh2 reach the edge. Here White plays Rc1.

Black replies **1... Kc6**.

### Game 1, move 2: Ra1

**Phase 1 - 1.3: Go to a corner.**

![KRK half-board, game 1, move 2; White to move](images/krk-half-board/krk-half-illustrated-complete-rank-02.svg)

After ...Kc6, our king still blocks the rook's route along the line shared by the kings. No cage can be built yet. White chooses Ra1. Rh1 also reaches a safe corner.

Black replies **2... Kc5**.

### Game 1, move 3: Ra4

**Phase 1 - 1.1: Half cage now.**

![KRK half-board, game 1, move 3; White to move](images/krk-half-board/krk-half-illustrated-complete-rank-03.svg)

From the corner, the rook can reach a4 without crossing our king. Build the first rank cage on move three. After Black replies, only the rank cage exists. Use rank play; the cage has depth five.

Black replies **3... Kb6**.

### Game 1, move 4: Rh4

**Phase 2 - 2.R2: Tightening square attacked.**

![KRK half-board, game 1, move 4; White to move](images/krk-half-board/krk-half-illustrated-complete-rank-04.svg)

The tightening square a5 is attacked by Black's king b6. Move the rook along its fence to h4, the edge farthest from Black. Black replies ...Kb5, setting up the mate trap.

Black replies **4... Kb5**.

### Game 1, move 5: Rh5+

**Phase 2 - 2.R5: Check with mate trap.**

![KRK half-board, game 1, move 5; White to move](images/krk-half-board/krk-half-illustrated-complete-rank-05.svg)

Check with the mate trap while the rank cage still has depth five. If Black refuses to retreat with 5...Ka4, the variation ends in mate on move 7. In the main line, 5...Kc6 retreats into a depth-four cage; further shrinking and king play are needed, and mate comes on move 15.

Black replies **5... Kc6**.

### Game 1, variation after 5... Ka4: 6. Rg5

**Phase 2 - 2.R5(1): Rook waiting move.**

![KRK half-board, game 1, move 6; White to move](images/krk-half-board/krk-half-illustrated-complete-rank-variation-5-1-06.svg)

After 5...Ka4 there is no rank cage: perform the trap mate. The rook is already on the far edge h5, so move it one square inward to g5. Black has only ...Ka3.

Black replies **6... Ka3**.

### Game 1, variation after 5... Ka4: 7. Ra5#

**Phase 2 - 2.R5(2): File mate.**

![KRK half-board, game 1, move 7; after checkmate](images/krk-half-board/krk-half-illustrated-complete-rank-variation-5-1-07.svg)

Move the rook onto Black's file: Ra5 is mate. Our king c3 covers b2, b3 and b4. Refusing the retreat ended the game on move 7. Return to 5...Kc6 for the much longer main line.

**After White's move: checkmate.**

### Game 1, move 6: Kd4

**Phase 2 - 2.R6: King approach.**

![KRK half-board, game 1, move 6; White to move](images/krk-half-board/krk-half-illustrated-complete-rank-06.svg)

Return to the main line after 5...Kc6. The approach square is d4: move diagonally from c3 to d4. Black replies ...Kd6, bringing the kings into opposition.

Black replies **6... Kd6**.

### Game 1, move 7: Rh6+

**Phase 2 - 2.R4: Check in king opposition.**

![KRK half-board, game 1, move 7; White to move](images/krk-half-board/krk-half-illustrated-complete-rank-07.svg)

The kings on d4 and d6 are in opposition. Check on Black's rank with Rh6+. Black must retreat, shrinking the rank cage from depth four to three. This opposition check comes after the earlier mate trap.

Black replies **7... Ke7**.

### Game 1, move 8: Kd5

**Phase 2 - 2.R6: King approach.**

![KRK half-board, game 1, move 8; White to move](images/krk-half-board/krk-half-illustrated-complete-rank-08.svg)

The new approach square is d5. Move straight from d4 to d5 along the shared file. The first two king approach moves have been diagonal, then straight.

Black replies **8... Kf8**.

### Game 1, move 9: Rh7

**Phase 2 - 2.R1: Tighten the rank cage.**

![KRK half-board, game 1, move 9; White to move](images/krk-half-board/krk-half-illustrated-complete-rank-09.svg)

Tighten from h6 to h7, the furthest safe rank that still separates the kings. The rank cage now has depth two. Black replies ...Ke8.

Black replies **9... Ke8**.

### Game 1, move 10: Kd6

**Phase 2 - 2.R6: King approach.**

![KRK half-board, game 1, move 10; White to move](images/krk-half-board/krk-half-illustrated-complete-rank-10.svg)

The approach square is d6. Step straight from d5 to d6. Black replies ...Kf8.

Black replies **10... Kf8**.

### Game 1, move 11: Ke6

**Phase 2 - 2.R6: King approach.**

![KRK half-board, game 1, move 11; White to move](images/krk-half-board/krk-half-illustrated-complete-rank-11.svg)

After Black's reply, the approach square is e6. Step along the rank from d6 to e6. Black replies ...Kg8, attacking the rook.

Black replies **11... Kg8**.

### Game 1, move 12: Ra7

**Phase 2 - 2.R3: Evade rook.**

![KRK half-board, game 1, move 12; White to move](images/krk-half-board/krk-half-illustrated-complete-rank-12.svg)

Black's king g8 attacks the rook h7. Evade along the fence to a7, the edge farthest from Black. The rank cage stays at depth two.

Black replies **12... Kh8**.

### Game 1, move 13: Kf6

**Phase 2 - 2.R6: King approach.**

![KRK half-board, game 1, move 13; White to move](images/krk-half-board/krk-half-illustrated-complete-rank-13.svg)

With Black on h8, the approach square is g6. Step along the rank from e6 to f6. Black replies ...Kg8.

Black replies **13... Kg8**.

### Game 1, move 14: Rb7

**Phase 2 - 2.R7: Rook waiting move.**

![KRK half-board, game 1, move 14; White to move](images/krk-half-board/krk-half-illustrated-complete-rank-14.svg)

The new approach square is f6, where our king already stands. The rook is already on the far edge a7, so make the waiting move one square inward to b7. Black replies ...Kf8.

Black replies **14... Kf8**.

### Game 1, move 15: Rb8#

**Phase 2 - 2.R4: Check in king opposition.**

![KRK half-board, game 1, move 15; after checkmate](images/krk-half-board/krk-half-illustrated-complete-rank-15.svg)

The kings on f6 and f8 are in opposition. Move the rook from b7 to b8 to check on the edge: mate. The retreating main line needed ten more White moves after the trap check; refusing it needed only two.

**After White's move: checkmate.**

## Game 2: File play: build, shrink and mate

White king c3, rook b3; Black king e3. White to move.

[Download the complete annotated PGN](../examples/krk-half-illustrated-complete-file.pgn)

This complete game takes 15 White moves in the main line.

### Game 2, move 1: Ra3

**Phase 1 - 1.2: Reach the edge.**

![KRK half-board, game 2, move 1; White to move](images/krk-half-board/krk-half-illustrated-complete-file-01.svg)

No half cage exists. Our king c3 blocks the rook from reaching d3 to separate the kings; they share a rank, so no rank cage can be built. Ra3, Rb1 and Rb8 reach the edge. Here White plays Ra3.

Black replies **1... Kf3**.

### Game 2, move 2: Ra1

**Phase 1 - 1.3: Go to a corner.**

![KRK half-board, game 2, move 2; White to move](images/krk-half-board/krk-half-illustrated-complete-file-02.svg)

After ...Kf3, our king still blocks the rook's route along the line shared by the kings. No cage can be built yet. White chooses Ra1. Ra8 also reaches a safe corner.

Black replies **2... Ke3**.

### Game 2, move 3: Rd1

**Phase 1 - 1.1: Half cage now.**

![KRK half-board, game 2, move 3; White to move](images/krk-half-board/krk-half-illustrated-complete-file-03.svg)

From the corner, the rook can reach d1 without crossing our king. Build the first file cage on move three. After Black replies, only the file cage exists. Use file play; the cage has depth five.

Black replies **3... Kf2**.

### Game 2, move 4: Rd8

**Phase 2 - 2.F2: Tightening square attacked.**

![KRK half-board, game 2, move 4; White to move](images/krk-half-board/krk-half-illustrated-complete-file-04.svg)

The tightening square e1 is attacked by Black's king f2. Move the rook along its fence to d8, the edge farthest from Black. Black replies ...Ke2, setting up the mate trap.

Black replies **4... Ke2**.

### Game 2, move 5: Re8+

**Phase 2 - 2.F5: Check with mate trap.**

![KRK half-board, game 2, move 5; White to move](images/krk-half-board/krk-half-illustrated-complete-file-05.svg)

Check with the mate trap while the file cage still has depth five. If Black refuses to retreat with 5...Kd1, the variation ends in mate on move 7. In the main line, 5...Kf3 retreats into a depth-four cage; further shrinking and king play are needed, and mate comes on move 15.

Black replies **5... Kf3**.

### Game 2, variation after 5... Kd1: 6. Re7

**Phase 2 - 2.F5(1): Rook waiting move.**

![KRK half-board, game 2, move 6; White to move](images/krk-half-board/krk-half-illustrated-complete-file-variation-5-1-06.svg)

After 5...Kd1 there is no file cage: perform the trap mate. The rook is already on the far edge e8, so move it one square inward to e7. Black has only ...Kc1.

Black replies **6... Kc1**.

### Game 2, variation after 5... Kd1: 7. Re1#

**Phase 2 - 2.F5(2): Rank mate.**

![KRK half-board, game 2, move 7; after checkmate](images/krk-half-board/krk-half-illustrated-complete-file-variation-5-1-07.svg)

Move the rook onto Black's rank: Re1 is mate. Our king c3 covers b2, c2 and d2. Refusing the retreat ended the game on move 7. Return to 5...Kf3 for the much longer main line.

**After White's move: checkmate.**

### Game 2, move 6: Kd4

**Phase 2 - 2.F6: King approach.**

![KRK half-board, game 2, move 6; White to move](images/krk-half-board/krk-half-illustrated-complete-file-06.svg)

Return to the main line after 5...Kf3. The approach square is d4: move diagonally from c3 to d4. Black replies ...Kf4, bringing the kings into opposition.

Black replies **6... Kf4**.

### Game 2, move 7: Rf8+

**Phase 2 - 2.F4: Check in king opposition.**

![KRK half-board, game 2, move 7; White to move](images/krk-half-board/krk-half-illustrated-complete-file-07.svg)

The kings on d4 and f4 are in opposition. Check on Black's file with Rf8+. Black must retreat, shrinking the file cage from depth four to three. This opposition check comes after the earlier mate trap.

Black replies **7... Kg5**.

### Game 2, move 8: Ke4

**Phase 2 - 2.F6: King approach.**

![KRK half-board, game 2, move 8; White to move](images/krk-half-board/krk-half-illustrated-complete-file-08.svg)

The new approach square is e4. Move straight from d4 to e4 along the shared rank. The first two king approach moves have been diagonal, then straight.

Black replies **8... Kh6**.

### Game 2, move 9: Rg8

**Phase 2 - 2.F1: Tighten the file cage.**

![KRK half-board, game 2, move 9; White to move](images/krk-half-board/krk-half-illustrated-complete-file-09.svg)

Tighten from f8 to g8, the furthest safe file that still separates the kings. The file cage now has depth two. Black replies ...Kh5.

Black replies **9... Kh5**.

### Game 2, move 10: Kf4

**Phase 2 - 2.F6: King approach.**

![KRK half-board, game 2, move 10; White to move](images/krk-half-board/krk-half-illustrated-complete-file-10.svg)

The approach square is f4. Step straight from e4 to f4. Black replies ...Kh6.

Black replies **10... Kh6**.

### Game 2, move 11: Kf5

**Phase 2 - 2.F6: King approach.**

![KRK half-board, game 2, move 11; White to move](images/krk-half-board/krk-half-illustrated-complete-file-11.svg)

After Black's reply, the approach square is f5. Step along the file from f4 to f5. Black replies ...Kh7, attacking the rook.

Black replies **11... Kh7**.

### Game 2, move 12: Rg1

**Phase 2 - 2.F3: Evade rook.**

![KRK half-board, game 2, move 12; White to move](images/krk-half-board/krk-half-illustrated-complete-file-12.svg)

Black's king h7 attacks the rook g8. Evade along the fence to g1, the edge farthest from Black. The file cage stays at depth two.

Black replies **12... Kh8**.

### Game 2, move 13: Kf6

**Phase 2 - 2.F6: King approach.**

![KRK half-board, game 2, move 13; White to move](images/krk-half-board/krk-half-illustrated-complete-file-13.svg)

With Black on h8, the approach square is f7. Step along the file from f5 to f6. Black replies ...Kh7.

Black replies **13... Kh7**.

### Game 2, move 14: Rg2

**Phase 2 - 2.F7: Rook waiting move.**

![KRK half-board, game 2, move 14; White to move](images/krk-half-board/krk-half-illustrated-complete-file-14.svg)

The new approach square is f6, where our king already stands. The rook is already on the far edge g1, so make the waiting move one square inward to g2. Black replies ...Kh6.

Black replies **14... Kh6**.

### Game 2, move 15: Rh2#

**Phase 2 - 2.F4: Check in king opposition.**

![KRK half-board, game 2, move 15; after checkmate](images/krk-half-board/krk-half-illustrated-complete-file-15.svg)

The kings on f6 and h6 are in opposition. Move the rook from g2 to h2 to check on the edge: mate. The retreating main line needed ten more White moves after the trap check; refusing it needed only two.

**After White's move: checkmate.**

## Short entry cases

These cases explain entries that cannot all occur in the same ordinary game. Each diagram shows the first decision; the linked PGN contains the complete continuation to mate. A parenthesized number such as 0.1(1) denotes a numbered step of the manoeuvre in that rule. 2.R5(1) and 2.R5(2), like 2.F5(1) and 2.F5(2), denote the two moves of the trap mate that follows rule 2.R5 or 2.F5.

### 1.4: leave an occupied corner for another corner

White king e1, rook h1; Black king c1. White to move.

![1.4: leave an occupied corner for another corner; White to move](images/krk-half-board/krk-half-illustrated-corner-01.svg)

The rook is already in a corner. Move to another safe corner, then resume at 1.1.

**Complete line:** 1. Rh8 Kb1 2. Rc8 Ka1 3. Rb8 Ka2 4. Kd2 Ka1 5. Kc2 Ka2 6. Ra8# 1-0

[Annotated PGN](../examples/krk-half-illustrated-corner.pgn)

### 1.4: two safe corners, either may be played

White king c2, rook a1; Black king b4. White to move.

![1.4: two safe corners, either may be played; White to move](images/krk-half-board/krk-half-illustrated-two-corners-01.svg)

No rook move makes a half cage: a3 would make a rank cage, but Black's king attacks it and our king does not guard it. The rook is already on the edge and in a corner. It can reach two other corners, a8 and h1, and Black's king attacks neither. Either may be played. Then resume at 1.1.

**Complete line:** 1. Rh1 Ka3 2. Rb1 Ka4 3. Kc3 Ka3 4. Ra1# 1-0

[Annotated PGN](../examples/krk-half-illustrated-two-corners.pgn)

### 1.1: a tied choice, the smallest file cage

White king c4, rook d1; Black king a6. White to move.

![1.1: a tied choice, the smallest file cage; White to move](images/krk-half-board/krk-half-illustrated-tie-file-01.svg)

There is no half cage. The rook can make one in two ways: Rb1 makes the smallest file cage, of depth two, and Rd5 makes the smallest rank cage, of depth four. Either may be chosen, even though the depths differ. This game plays Rb1.

**Complete line:** 1. Rb1 Ka5 2. Rb2 Ka4 3. Ra2# 1-0

[Annotated PGN](../examples/krk-half-illustrated-tie-file.pgn)

### 1.1: the same position, the smallest rank cage

White king c4, rook d1; Black king a6. White to move.

![1.1: the same position, the smallest rank cage; White to move](images/krk-half-board/krk-half-illustrated-tie-rank-01.svg)

There is no half cage. The rook can make one in two ways: Rb1 makes the smallest file cage, of depth two, and Rd5 makes the smallest rank cage, of depth four. Either may be chosen, even though the depths differ. This game plays Rd5.

**Complete line:** 1. Rd5 Kb7 2. Rd6 Ka8 3. Rd7 Kb8 4. Kc5 Ka8 5. Kb6 Kb8 6. Rd8# 1-0

[Annotated PGN](../examples/krk-half-illustrated-tie-rank.pgn)

### 2.R1: both half cages exist, rank play chosen

White king e3, rook c5; Black king a7. White to move.

![2.R1: both half cages exist, rank play chosen; White to move](images/krk-half-board/krk-half-illustrated-both-cages-rank-01.svg)

Both half cages exist: the rook's rank separates the kings, and so does its file. Either direction may be chosen. This game chooses rank play and keeps it to the end. Tighten the rank cage from depth four to depth three. The square c6 is not attacked.

**Complete line:** 1. Rc6 Ka8 2. Rc7 Kb8 3. Rh7 Ka8 4. Kd4 Kb8 5. Kc5 Ka8 6. Kb6 Kb8 7. Rh8# 1-0

[Annotated PGN](../examples/krk-half-illustrated-both-cages-rank.pgn)

### 2.F1: the same position, file play chosen

White king e3, rook c5; Black king a7. White to move.

![2.F1: the same position, file play chosen; White to move](images/krk-half-board/krk-half-illustrated-both-cages-file-01.svg)

Both half cages exist: the rook's rank separates the kings, and so does its file. Either direction may be chosen. This game chooses file play and keeps it to the end. Tighten the file cage from depth three to depth two. The square b5 is not attacked.

**Complete line:** 1. Rb5 Ka8 2. Kd4 Ka7 3. Kc5 Ka6 4. Rb1 Ka5 5. Ra1# 1-0

[Annotated PGN](../examples/krk-half-illustrated-both-cages-file.pgn)

## Positions to compare

**Two independent choices.** With Kc4/Rd1 against Ka6, 1.1 allows Rb1 or Rd5, the smallest file and rank cages respectively. With Ke3/Rc5 against Ka7 both cages already exist. Choose rank play with Rc6 or file play with Rb5 and keep that direction. The short entry cases play each of these four moves on to mate.

**An attacked rook square.** With Kb1/Rh1 against Kd2, 1.1 permits Rc1 because our king guards c1. With Kc5/Rb6 against Ka7 in rank play, our king guards the attacked rook, yet 2.R3 still plays Rh6.

**A corner start on the last rank.** With Ka3/Rb8 against Ka1, 1.Rc8 Kb1 puts the rook on rank 8. Its waiting step goes back one square to c7. After 2...Ka1, 3.Rc1 is mate. The file-mate game starting with Kc1/Rb2 against Ka1 also shows phase zero taking priority over an existing file cage. In that position Kc2 and every rook move along rank 2 would stalemate Black, and no move mates at once.

**How far the rook moves.** With Kb2/Rc3 against Ka7 in rank play, 2.R1 tightens three ranks at once with Rc6. With Kd1/Rb2 against Ke3, 2.R7 waits by moving to the far edge with Ra2. In the game combining both checks, 5.Rd7+ Ka6 6.Rh7 takes the rook to the far edge for the trap mate.

### More annotated games

- [king approach, opposition check and mate trap in one game](../examples/krk-half-illustrated-both-checks.pgn)
- [file mate trap, refusal](../examples/krk-half-illustrated-file-refusal.pgn)
- [file mate trap, retreat](../examples/krk-half-illustrated-file-retreat.pgn)
- [the same plan in file play](../examples/krk-half-illustrated-file.pgn)
- [an interior opposition check](../examples/krk-half-illustrated-interior-check.pgn)
- [rank mate trap, refusal](../examples/krk-half-illustrated-rank-refusal.pgn)
- [rank mate trap, retreat](../examples/krk-half-illustrated-rank-retreat.pgn)
- [build the fence, then mate](../examples/krk-half-illustrated-rank.pgn)
- [0.2 comes first, although a file cage exists](../examples/krk-half-illustrated-trap-rank.pgn)

## The longest defence: 37 White moves

White king a1, rook c1; Black king b3. White to move.

![The longest defence: 37 White moves; White to move](images/krk-half-board/krk-half-illustrated-longest-01.svg)

Rc2 would separate the kings, but Black’s king on b3 attacks c2 and our king on a1 cannot guard it. The rook is already on the edge. Rh1 takes it to an unattacked corner. After 1... Kc2, Rb1 builds the file cage; only a file cage exists after Black's reply, so use file play for the rest of the game. This complete line ends on White move 37, the longest game the method permits when all permitted White choices and legal Black replies are considered.

**Copyable PGN, including the starting position:**

The rule for each White move is a comment in curly braces. Copy the complete block, including the headers, into your chess program.

```pgn
[Event "KRK half-board - longest defence"]
[Site "?"]
[Date "2026.11.18"]
[Round "?"]
[White "KRK half-board method"]
[Black "Longest defence"]
[Result "1-0"]
[FEN "8/8/8/8/8/1k6/8/K1R5 w - - 0 1"]
[SetUp "1"]

1. Rh1 { 1.3 } 1... Kc2 2. Rb1 { 1.1 } 2... Kd2 3. Rb8 { 2.F2 } 3... Kc3 4. Ka2
{ 2.F6 } 4... Kc4 5. Ka3 { 2.F6 } 5... Kc5 6. Ka4 { 2.F6 } 6... Kc6 7. Ka5 { 2.F6 }
7... Kc7 8. Rb1 { 2.F3 } 8... Kc6 9. Rb2 { 2.F7 } 9... Kc5 10. Rc2+ { 2.F4 } 10... Kd4
11. Kb5 { 2.F6 } 11... Kd3 12. Rc8 { 2.F3 } 12... Kd2 13. Kb4 { 2.F6 } 13... Kd3 14.
Rc7 { 2.F7 } 14... Kd2 15. Kb3 { 2.F6 } 15... Kd3 16. Rd7+ { 2.F4 } 16... Ke4 17. Kc4
{ 2.F6 } 17... Ke5 18. Rd1 { 2.F7 } 18... Ke6 19. Kc5 { 2.F6 } 19... Ke5 20. Re1+
{ 2.F4 } 20... Kf4 21. Kd5 { 2.F6 } 21... Kf3 22. Kd4 { 2.F6 } 22... Kf2 23. Re8
{ 2.F3 } 23... Kf3 24. Re7 { 2.F7 } 24... Kf2 25. Kd3 { 2.F6 } 25... Kf3 26. Rf7+
{ 2.F4 } 26... Kg4 27. Ke4 { 2.F6 } 27... Kg5 28. Rf1 { 2.F7 } 28... Kg6 29. Ke5
{ 2.F6 } 29... Kg5 30. Rg1+ { 2.F4 } 30... Kh4 31. Kf5 { 2.F6 } 31... Kh3 32. Kf4
{ 2.F6 } 32... Kh2 33. Rg8 { 2.F3 } 33... Kh1 34. Kf3 { 2.F6 } 34... Kh2 35. Rg7
{ 2.F7 } 35... Kh1 36. Kf2 { 2.F6 } 36... Kh2 37. Rh7# { 2.F4 } 1-0
```

[Fully annotated PGN](../examples/krk-half-illustrated-longest.pgn)


## Scope and sources

These are selected legal examples. Rule coverage is not a proof of correctness over all starts. They use White to move with a zero half-move clock. The complete PGNs are checked against the current stateful controllers and an independent chess library.

Each annotated PGN records its original source commit and runtime identity. The diagrams and captions are generated from the PGNs by [the guide builder](../../../tools/build_illustrated_guides.py). See [reproduction and artwork credits](README.md).
