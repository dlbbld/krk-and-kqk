# KQK half-board: an illustrated companion

Separate the kings. Tighten the cage. Mate at the edge.

[Printable PDF](../../../output/pdf/kqk-half-board-illustrated.pdf) | [Exact playing instructions](../kqk-half-board-method.md)

Development companion. Practical usability has not been tested. These examples explain the existing instructions and add no playing rule.

## See the plan

The queen's rank or file separates the kings: Black's side of it is the half cage. Choose rank play or file play once and keep it. The queen tightens the cage whenever it safely can. When Black stands on the line next to the queen's line, the queen goes to knight distance from Black's king and our king walks to the king approach square behind the queen's line. A check push or a waiting move then makes Black give way. At the edge, a queen check with the kings in opposition is mate.

Phase 1 builds a valid half cage. Phase 2 selects and keeps rank or file play, shrinks the half cage and mates.

| Build the half cage | Tighten the cage | Mate at the edge |
| --- | --- | --- |
| ![Build the half cage](images/kqk-half-board/overview-1.svg) | ![Tighten the cage](images/kqk-half-board/overview-2.svg) | ![Mate at the edge](images/kqk-half-board/overview-3.svg) |
| The queen's rank separates the kings. Only a rank cage exists: rank play. | Black is confined to one rank behind the queen. | Opposition plus the queen check ends the game. |

The overview pictures are checkpoints after Black's reply (or at mate). Each walkthrough diagram is before White's decision: the orange arrow shows White's move, and the smaller blue arrow shows Black's following reply. These are successive moves. A mating diagram shows the result after White's move, with no reply arrow. Pale shading marks the current cage. A green ring marks the king approach square when the illustrated rule uses it.

These games use the KQK half-board method as written and keep the chosen direction. A half cage with Black's king in a corner and the queen at knight distance is invalid: Black would have no move.

The two main games show phase one's first three rules and six of the eight rules in each direction. The short entry cases add 1.4, 2.R2, 2.R3, 2.F3 and 2.F5.

Read each move with its phase and rule label. The reason describes that move; the linked instruction document supplies the full priority order and all permitted choices. The Black replies are selected illustrations, not longest-defence claims.

## Game 1: Rank play: push Black back rank by rank

White king b4, queen a1; Black king c6. White to move.

[Download the complete annotated PGN](../examples/kqk-half-illustrated-rank.pgn)

This complete game takes 8 White moves.

### Game 1, move 1: Qa5

**Phase 1 - 1.1: Half cage now.**

![KQK half-board, game 1, move 1; White to move](images/kqk-half-board/kqk-half-illustrated-rank-01.svg)

There is no half cage: neither the queen's rank nor its file separates the kings. Rank 5 lies between them. Qa5 and Qe5 both make a rank cage of depth 3, the smallest available, and Black's king attacks neither square. This game plays Qa5.

Black replies **1... Kd6**.

### Game 1, move 2: Qf5

**Phase 2 - 2.R6: Queen to knight distance.**

![KQK half-board, game 1, move 2; White to move](images/kqk-half-board/kqk-half-illustrated-rank-02.svg)

Only a rank cage exists, so this is rank play, and it is kept. Black's king is on the rank next to the queen's rank, so the cage cannot be tightened, and the queen is not at knight distance. Our king b4 is behind the queen's rank, two files from Black's file. The queen moves along rank 5 to the other side of Black's file, two files from it: Qf5, at knight distance.

Black replies **2... Kc6**.

### Game 1, move 3: Qe6+

**Phase 2 - 2.R5: Check push.**

![KQK half-board, game 1, move 3; White to move](images/kqk-half-board/kqk-half-illustrated-rank-03.svg)

Check push. From e6 the queen checks along rank 6, two files from Black's king. Black cannot step forward onto rank 5: our king guards b5 and c5, and the queen attacks d5. Black must go back to rank 7, and the rank cage tightens from depth 3 to depth 2.

Black replies **3... Kc7**.

### Game 1, move 4: Kc5

**Phase 2 - 2.R7: King approach.**

![KQK half-board, game 1, move 4; White to move](images/kqk-half-board/kqk-half-illustrated-rank-04.svg)

The queen is at knight distance from Black's king, and no queen rule supplies a move. The king approach square is d5 (green ring): on rank 5, behind the queen's rank, a knight's move from Black's king. Our king steps diagonally towards it.

Black replies **4... Kb7**.

### Game 1, move 5: Qc6+

**Phase 2 - 2.R8: Wait.**

![KQK half-board, game 1, move 5; White to move](images/kqk-half-board/kqk-half-illustrated-rank-05.svg)

Black's king has moved, and the king approach square is now c5, where our king stands. No earlier rule supplies a move, so the queen waits on its rank. Our king's file lies between the queen's file and Black's file, so the queen moves to c6, the file next to Black's file on our king's side. Our king guards it, and it gives check.

Black replies **5... Kb8**.

### Game 1, move 6: Qd7

**Phase 2 - 2.R1: Tighten the half cage.**

![KQK half-board, game 1, move 6; White to move](images/kqk-half-board/kqk-half-illustrated-rank-06.svg)

Black's king has left the rank next to the queen's rank, so the cage can be tightened. b7 and c7 are attacked by Black's king. Qd7 is safe and confines Black to rank 8.

Black replies **6... Ka8**.

### Game 1, move 7: Kb6

**Phase 2 - 2.R7: King approach.**

![KQK half-board, game 1, move 7; White to move](images/kqk-half-board/kqk-half-illustrated-rank-07.svg)

The king approach square is b6 (green ring). Our king steps onto it.

Black replies **7... Kb8**.

### Game 1, move 8: Qd8#

**Phase 2 - 2.R4: Straight check.**

![KQK half-board, game 1, move 8; after checkmate](images/kqk-half-board/kqk-half-illustrated-rank-08.svg)

The kings stand in opposition. The queen moves one square along its file onto Black's rank. A check on rank 8 is mate.

**After White's move: checkmate.**

## Game 2: File play: edge and corner preparation first

White king d4, queen f2; Black king b3. White to move.

[Download the complete annotated PGN](../examples/kqk-half-illustrated-file.pgn)

This complete game takes 10 White moves.

### Game 2, move 1: Qh4

**Phase 1 - 1.2: Enter an empty edge line.**

![KQK half-board, game 2, move 1; White to move](images/kqk-half-board/kqk-half-illustrated-file-01.svg)

Only the c-file lies between the kings, and the one c-file square the queen can reach, c2, is attacked by Black's king. No safe queen move builds a half cage. The queen goes to an empty edge line. All four edge lines are empty, and any safe square on them is permitted. This game plays Qh4.

Black replies **1... Ka4**.

### Game 2, move 2: Qh1

**Phase 1 - 1.3: Go to a corner.**

![KQK half-board, game 2, move 2; White to move](images/kqk-half-board/kqk-half-illustrated-file-02.svg)

The kings now share rank 4, with the b-file and the c-file between them. The queen cannot reach either file: our own king blocks rank 4. The queen is on an edge line but not in a corner, so it goes to a corner. Qh1 and Qh8 are both permitted.

Black replies **2... Kb5**.

### Game 2, move 3: Qc1

**Phase 1 - 1.1: Half cage now.**

![KQK half-board, game 2, move 3; White to move](images/kqk-half-board/kqk-half-illustrated-file-03.svg)

The c-file lies between the kings again. From the corner the queen reaches it on c1 and on c6, and Black's king attacks c6. Qc1 makes a file cage of depth 2.

Black replies **3... Kb6**.

### Game 2, move 4: Qc8

**Phase 2 - 2.F6: Queen to knight distance.**

![KQK half-board, game 2, move 4; White to move](images/kqk-half-board/kqk-half-illustrated-file-04.svg)

Only a file cage exists, so this is file play, and it is kept. Black's king is on the file next to the queen's file, so the cage cannot be tightened, and the queen is not at knight distance. Our king d4 is behind the queen's file, two ranks from Black's rank. The queen moves along the c-file to the other side of Black's rank, two ranks from it: Qc8, at knight distance.

Black replies **4... Ka7**.

### Game 2, move 5: Qc6

**Phase 2 - 2.F2: Tightening square attacked.**

![KQK half-board, game 2, move 5; White to move](images/kqk-half-board/kqk-half-illustrated-file-05.svg)

Qb8+ would tighten the file cage, but Black's king attacks b8. The queen instead moves along its file across Black's rank to c6, the square at knight distance from Black's king.

Black replies **5... Kb8**.

### Game 2, move 6: Kd5

**Phase 2 - 2.F7: King approach.**

![KQK half-board, game 2, move 6; White to move](images/kqk-half-board/kqk-half-illustrated-file-06.svg)

The queen is at knight distance from Black's king, and no queen rule supplies a move. The king approach square is d7 (green ring): on the d-file, behind the queen's file, a knight's move from Black's king. Our king steps along the d-file towards it.

Black replies **6... Ka7**.

### Game 2, move 7: Qb5

**Phase 2 - 2.F1: Tighten the half cage.**

![KQK half-board, game 2, move 7; White to move](images/kqk-half-board/kqk-half-illustrated-file-07.svg)

Black's king is on the a-file, so the cage can be tightened. b6 and b7 are attacked by Black's king. Qb5 is safe, stands at knight distance, and confines Black to the a-file.

Black replies **7... Ka8**.

### Game 2, move 8: Kc6

**Phase 2 - 2.F7: King approach.**

![KQK half-board, game 2, move 8; White to move](images/kqk-half-board/kqk-half-illustrated-file-08.svg)

The king approach square is c7 (green ring). Our king steps diagonally towards it.

Black replies **8... Ka7**.

### Game 2, move 9: Qb1

**Phase 2 - 2.F8: Wait.**

![KQK half-board, game 2, move 9; White to move](images/kqk-half-board/kqk-half-illustrated-file-09.svg)

The king approach square is now c6, where our king stands, and no earlier rule supplies a move, so the queen waits on its file. The near waiting square b6 is a knight's move from the corner a8, with Black's king next to that corner: after Qb6+ Ka8 Black would have no move. The next square beyond it, b5, is where the queen already stands. So the queen goes to the far edge rank: Qb1.

Black replies **9... Ka6**.

### Game 2, move 10: Qa1#

**Phase 2 - 2.F4: Straight check.**

![KQK half-board, game 2, move 10; after checkmate](images/kqk-half-board/kqk-half-illustrated-file-10.svg)

The kings stand in opposition. The queen moves one square along its rank onto Black's file. A check on the a-file is mate.

**After White's move: checkmate.**

## Short entry cases

These cases explain entries that cannot all occur in the same ordinary game. Each diagram shows the first decision; the linked PGN contains the complete continuation to mate.

### 1.4: the queen already stands in a corner

White king c3, queen a1; Black king e2. White to move.

![1.4: the queen already stands in a corner; White to move](images/kqk-half-board/kqk-half-illustrated-another-corner-01.svg)

Only the d-file lies between the kings. The queen cannot use it safely: Black's king attacks d1, and our own king blocks the diagonal to d4. The queen stands in a corner, on empty edge lines, so 1.2 and 1.3 supply no move. It goes to another corner: Qa8 or Qh1.

**Complete line:** 1. Qa8 Kd1 2. Qa2 Kc1 3. Qa1# 1-0

[Annotated PGN](../examples/kqk-half-illustrated-another-corner.pgn)

### 2.R2: the tightening square is attacked

White king b3, queen a4; Black king b6. White to move.

![2.R2: the tightening square is attacked; White to move](images/kqk-half-board/kqk-half-illustrated-crossing-01.svg)

Rank play. Qa5+ would tighten the rank cage, but Black's king attacks a5. The queen instead moves along its rank across Black's file to c4, the square at knight distance from Black's king.

**Complete line:** 1. Qc4 Ka7 2. Qc6 Kb8 3. Qd7 Ka8 4. Kb4 Kb8 5. Kc5 Ka8 6. Kb6 Kb8 7. Qd8# 1-0

[Annotated PGN](../examples/kqk-half-illustrated-crossing.pgn)

### 2.R3: diagonal check next to a corner

White king a5, queen c6; Black king a7. White to move.

![2.R3: diagonal check next to a corner; White to move](images/kqk-half-board/kqk-half-illustrated-diagonal-rank-01.svg)

Rank play. The kings stand in opposition on the a-file, Black's king is one square from the corner a8, and the queen is two squares diagonally inward from that corner. The straight check Qc7+ would leave Black without a move after Ka8. The queen checks diagonally instead: one square onto Black's rank, away from Black's file.

**Complete line:** 1. Qd7+ Ka8 2. Kb6 Kb8 3. Qd8# 1-0

[Annotated PGN](../examples/kqk-half-illustrated-diagonal-rank.pgn)

### 2.F3: the same diagonal check in file play

White king d8, queen c6; Black king b8. White to move.

![2.F3: the same diagonal check in file play; White to move](images/kqk-half-board/kqk-half-illustrated-diagonal-file-01.svg)

File play. The kings stand in opposition on rank 8, Black's king is one square from the corner a8, and the queen is two squares diagonally inward from that corner. The straight check Qb6+ would leave Black without a move after Ka8. The queen checks diagonally instead: one square onto Black's file, away from Black's rank.

**Complete line:** 1. Qb5+ Ka7 2. Kc7 Ka8 3. Qa6# 1-0

[Annotated PGN](../examples/kqk-half-illustrated-diagonal-file.pgn)

### 2.F5: check push in file play

White king c3, queen d6; Black king e4. White to move.

![2.F5: check push in file play; White to move](images/kqk-half-board/kqk-half-illustrated-check-push-file-01.svg)

File play. Black's king is on the file next to the queen's file. From e6 the queen checks along the e-file, two ranks from Black's king. Black cannot step onto the d-file: our king guards d3 and d4, and the queen attacks d5. Black must step away to the f-file, and the file cage tightens from depth 4 to depth 3.

**Complete line:** 1. Qe6+ Kf3 2. Kd4 Kg2 3. Qf6 Kh1 4. Qg6 Kh2 5. Ke3 Kh1 6. Kf2 Kh2 7. Qh6# 1-0

[Annotated PGN](../examples/kqk-half-illustrated-check-push-file.pgn)

## Rule map

Every rule has an illustrated occurrence below.

| Rule | First illustrated occurrence |
| --- | --- |
| 1.1 - Half cage now | Game 1, move 1 |
| 1.2 - Enter an empty edge line | Game 2, move 1 |
| 1.3 - Go to a corner | Game 2, move 2 |
| 1.4 - Go to another corner | 1.4: the queen already stands in a corner |
| 2.R1 - Tighten the half cage | Game 1, move 6 |
| 2.R2 - Tightening square attacked | 2.R2: the tightening square is attacked |
| 2.R3 - Diagonal check | 2.R3: diagonal check next to a corner |
| 2.R4 - Straight check | Game 1, move 8 |
| 2.R5 - Check push | Game 1, move 3 |
| 2.R6 - Queen to knight distance | Game 1, move 2 |
| 2.R7 - King approach | Game 1, move 4 |
| 2.R8 - Wait | Game 1, move 5 |
| 2.F1 - Tighten the half cage | Game 2, move 7 |
| 2.F2 - Tightening square attacked | Game 2, move 5 |
| 2.F3 - Diagonal check | 2.F3: the same diagonal check in file play |
| 2.F4 - Straight check | Game 2, move 10 |
| 2.F5 - Check push | 2.F5: check push in file play |
| 2.F6 - Queen to knight distance | Game 2, move 4 |
| 2.F7 - King approach | Game 2, move 6 |
| 2.F8 - Wait | Game 2, move 9 |

## Scope and sources

These are selected legal examples. Rule coverage is not a proof of correctness over all starts and is not a human usability trial. They use White to move with a zero half-move clock. The complete PGNs are checked against the current stateful controllers and an independent chess library.

Production source commit: `dac56a25171ad71dfec54f7a67fcf5f4934c3788`. Runtime source identity: `ec2f249b4d53e004`. The diagrams and captions are generated from the PGNs by [the guide builder](../../../tools/build_illustrated_guides.py). See [reproduction and artwork credits](README.md).
