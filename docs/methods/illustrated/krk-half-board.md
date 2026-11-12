# KRK half-board: an illustrated companion

Build a fence. Keep it. Drive Black to the edge.

[Printable PDF](../../../output/pdf/krk-half-board-illustrated.pdf) | [Exact playing instructions](../krk-half-board-method.md)

Development companion. Practical usability has not been tested. These examples explain the existing instructions and add no playing rule.

## See the plan

A rook fence (the rook's rank or file, which bounds the half cage) separates the kings. Our king approaches behind it; opposition lets the rook check and make Black retreat. The first game begins with our king blocking the direct fence-building move. Edge and corner moves route the rook around that obstruction. Once the fence exists, tightening, evading and waiting prepare the next check; the final edge check mates.

Phase 0 mates from the corner stalemate trap with three rook moves. Phase 1 builds the half cage. Phase 2 selects and keeps rank or file play, shrinks the cage and mates.

| Build the fence | Tighten the fence | Check at the edge |
| --- | --- | --- |
| ![Build the fence](images/krk-half-board/overview-1.svg) | ![Tighten the fence](images/krk-half-board/overview-2.svg) | ![Check at the edge](images/krk-half-board/overview-3.svg) |
| The rook separates the kings. Black has replied; choose rank play now. | Black is down to one rank behind the rook. | Opposition plus the rook check ends the game. |

The overview pictures are checkpoints after Black's reply (or at mate). Each walkthrough diagram is before White's decision: the orange arrow shows White's move, and the smaller blue arrow shows Black's following reply. These are successive moves. A mating diagram shows the result after White's move, with no reply arrow. Pale shading marks the current cage. A green ring marks the approach or waiting target only when that rule uses it.

The core method is illustrated. Optional switching rules 2.R0 and 2.F0 are outside this guide.

The two main games show all six rank rules and all six file rules. The short entry cases add 0.1 and 1.4.

Read each move with its phase and rule label. The reason describes that move; the linked instruction document supplies the full priority order and all permitted choices. The Black replies are selected illustrations, not longest-defence claims.

## Game 1: Rank play: the horizontal fence

White king c4, rook c5; Black king b2. White to move.

[Download the complete annotated PGN](../examples/krk-half-illustrated-rank.pgn)

This complete game takes 12 White moves.

### Game 1, move 1: Rc8

**Phase 1 - 1.2: Enter an empty edge line.**

![KRK half-board, game 1, move 1; White to move](images/krk-half-board/krk-half-illustrated-rank-01.svg)

Our king c4 blocks Rc3, the only rank fence between the kings. Their adjacent files leave no file fence. Rc8 begins the edge preparation.

Black replies **1... Kc1**. Resume according to the selected rule's continuation.

### Game 1, move 2: Rh8

**Phase 1 - 1.3: Go to a corner.**

![KRK half-board, game 1, move 2; White to move](images/krk-half-board/krk-half-illustrated-rank-02.svg)

After ...Kc1, our king c4 still blocks the rook's descent. Rh8 changes to an unobstructed file; after the reply the rook can descend to h3.

Black replies **2... Kd2**. Resume according to the selected rule's continuation.

### Game 1, move 3: Rh3

**Phase 1 - 1.1: Half cage now.**

![KRK half-board, game 1, move 3; White to move](images/krk-half-board/krk-half-illustrated-rank-03.svg)

From h8 the rook can descend past our king. Rh3 separates our king c4 from Black's king d2. After ...Ke2, choose rank play.

Black replies **3... Ke2**. Resume according to the selected rule's continuation.

### Game 1, move 4: Kd4

**Phase 2 - 2.R6: King approach.**

![KRK half-board, game 1, move 4; White to move](images/krk-half-board/krk-half-illustrated-rank-04.svg)

Recompute the king approach square from the current position: d4. Step towards it while the rook holds its fence.

Black replies **4... Kf2**. Resume according to the selected rule's continuation.

### Game 1, move 5: Ke4

**Phase 2 - 2.R6: King approach.**

![KRK half-board, game 1, move 5; White to move](images/krk-half-board/krk-half-illustrated-rank-05.svg)

Recompute the king approach square from the current position: e4. Step towards it while the rook holds its fence.

Black replies **5... Kg1**. Resume according to the selected rule's continuation.

### Game 1, move 6: Ra3

**Phase 2 - 2.R2: Tightening square attacked.**

![KRK half-board, game 1, move 6; White to move](images/krk-half-board/krk-half-illustrated-rank-06.svg)

The one-square tightening destination is attacked. Move along the fence to the edge farthest from Black; do not tighten yet.

Black replies **6... Kf2**. Resume according to the selected rule's continuation.

### Game 1, move 7: Rb3

**Phase 2 - 2.R7: Wait.**

![KRK half-board, game 1, move 7; White to move](images/krk-half-board/krk-half-illustrated-rank-07.svg)

Our king is already on its approach square. The rook is at the far end, so move it one square inward along the fence.

Black replies **7... Ke1**. Resume according to the selected rule's continuation.

### Game 1, move 8: Rb2

**Phase 2 - 2.R1: Tighten the half cage.**

![KRK half-board, game 1, move 8; White to move](images/krk-half-board/krk-half-illustrated-rank-08.svg)

Move the fence towards Black as far as the safe tightening permits. The held playing direction stays the same.

Black replies **8... Kd1**. Resume according to the selected rule's continuation.

### Game 1, move 9: Ke3

**Phase 2 - 2.R6: King approach.**

![KRK half-board, game 1, move 9; White to move](images/krk-half-board/krk-half-illustrated-rank-09.svg)

Recompute the king approach square from the current position: e3. Step towards it while the rook holds its fence.

Black replies **9... Kc1**. Resume according to the selected rule's continuation.

### Game 1, move 10: Rh2

**Phase 2 - 2.R3: Evade rook.**

![KRK half-board, game 1, move 10; White to move](images/krk-half-board/krk-half-illustrated-rank-10.svg)

Black attacks the rook. Evade along the fence to the specified far edge before considering a check or king approach.

Black replies **10... Kd1**. Resume according to the selected rule's continuation.

### Game 1, move 11: Rg2

**Phase 2 - 2.R7: Wait.**

![KRK half-board, game 1, move 11; White to move](images/krk-half-board/krk-half-illustrated-rank-11.svg)

Our king is already on its approach square. The rook is at the far end, so move it one square inward along the fence.

Black replies **11... Ke1**. Resume according to the selected rule's continuation.

### Game 1, move 12: Rg1#

**Phase 2 - 2.R4: Check in king opposition.**

![KRK half-board, game 1, move 12; after checkmate](images/krk-half-board/krk-half-illustrated-rank-12.svg)

The kings are in opposition. Check along the line through Black; at the board edge this is checkmate.

**After White's move: checkmate.**

## Game 2: File play: the same plan turned sideways

White king d3, rook e3; Black king b2. White to move.

[Download the complete annotated PGN](../examples/krk-half-illustrated-file.pgn)

This complete game takes 12 White moves.

### Game 2, move 1: Rh3

**Phase 1 - 1.2: Enter an empty edge line.**

![KRK half-board, game 2, move 1; White to move](images/krk-half-board/krk-half-illustrated-file-01.svg)

Our king d3 blocks Rc3, the only file fence between the kings. Their adjacent ranks leave no rank fence. Rh3 begins the edge preparation.

Black replies **1... Ka3**. Resume according to the selected rule's continuation.

### Game 2, move 2: Rh8

**Phase 1 - 1.3: Go to a corner.**

![KRK half-board, game 2, move 2; White to move](images/krk-half-board/krk-half-illustrated-file-02.svg)

After ...Ka3, our king d3 still blocks the rook's route left. Rh8 changes to an unobstructed rank; after the reply the rook can reach c8.

Black replies **2... Kb4**. Resume according to the selected rule's continuation.

### Game 2, move 3: Rc8

**Phase 1 - 1.1: Half cage now.**

![KRK half-board, game 2, move 3; White to move](images/krk-half-board/krk-half-illustrated-file-03.svg)

From h8 the rook can cross past our king. Rc8 separates our king d3 from Black's king b4. After ...Kb5, choose file play.

Black replies **3... Kb5**. Resume according to the selected rule's continuation.

### Game 2, move 4: Kd4

**Phase 2 - 2.F6: King approach.**

![KRK half-board, game 2, move 4; White to move](images/krk-half-board/krk-half-illustrated-file-04.svg)

Recompute the king approach square from the current position: d4. Step towards it while the rook holds its fence.

Black replies **4... Kb6**. Resume according to the selected rule's continuation.

### Game 2, move 5: Kd5

**Phase 2 - 2.F6: King approach.**

![KRK half-board, game 2, move 5; White to move](images/krk-half-board/krk-half-illustrated-file-05.svg)

Recompute the king approach square from the current position: d5. Step towards it while the rook holds its fence.

Black replies **5... Ka7**. Resume according to the selected rule's continuation.

### Game 2, move 6: Rc1

**Phase 2 - 2.F2: Tightening square attacked.**

![KRK half-board, game 2, move 6; White to move](images/krk-half-board/krk-half-illustrated-file-06.svg)

The one-square tightening destination is attacked. Move along the fence to the edge farthest from Black; do not tighten yet.

Black replies **6... Kb6**. Resume according to the selected rule's continuation.

### Game 2, move 7: Rc2

**Phase 2 - 2.F7: Wait.**

![KRK half-board, game 2, move 7; White to move](images/krk-half-board/krk-half-illustrated-file-07.svg)

Our king is already on its approach square. The rook is at the far end, so move it one square inward along the fence.

Black replies **7... Ka5**. Resume according to the selected rule's continuation.

### Game 2, move 8: Rb2

**Phase 2 - 2.F1: Tighten the half cage.**

![KRK half-board, game 2, move 8; White to move](images/krk-half-board/krk-half-illustrated-file-08.svg)

Move the fence towards Black as far as the safe tightening permits. The held playing direction stays the same.

Black replies **8... Ka4**. Resume according to the selected rule's continuation.

### Game 2, move 9: Kc5

**Phase 2 - 2.F6: King approach.**

![KRK half-board, game 2, move 9; White to move](images/krk-half-board/krk-half-illustrated-file-09.svg)

Recompute the king approach square from the current position: c5. Step towards it while the rook holds its fence.

Black replies **9... Ka3**. Resume according to the selected rule's continuation.

### Game 2, move 10: Rb8

**Phase 2 - 2.F3: Evade rook.**

![KRK half-board, game 2, move 10; White to move](images/krk-half-board/krk-half-illustrated-file-10.svg)

Black attacks the rook. Evade along the fence to the specified far edge before considering a check or king approach.

Black replies **10... Ka4**. Resume according to the selected rule's continuation.

### Game 2, move 11: Rb7

**Phase 2 - 2.F7: Wait.**

![KRK half-board, game 2, move 11; White to move](images/krk-half-board/krk-half-illustrated-file-11.svg)

Our king is already on its approach square. The rook is at the far end, so move it one square inward along the fence.

Black replies **11... Ka5**. Resume according to the selected rule's continuation.

### Game 2, move 12: Ra7#

**Phase 2 - 2.F4: Check in king opposition.**

![KRK half-board, game 2, move 12; after checkmate](images/krk-half-board/krk-half-illustrated-file-12.svg)

The kings are in opposition. Check along the line through Black; at the board edge this is checkmate.

**After White's move: checkmate.**

## Short entry cases

These cases explain entries that cannot all occur in the same ordinary game. Each diagram shows the first decision; the linked PGN contains the complete continuation to mate.

### 0.1: mate from the corner stalemate trap

White king a3, rook b6; Black king a1. White to move.

![0.1: mate from the corner stalemate trap; White to move](images/krk-half-board/krk-half-illustrated-trap-01.svg)

Rb2 would be stalemate. Step 1 moves the rook one square further from the kings' file. Black has one reply.

**Complete line:** 1. Rc6 Kb1 2. Rc3 Ka1 3. Rc1# 1-0

[Annotated PGN](../examples/krk-half-illustrated-trap.pgn)

### 1.4: the rook already occupies a corner

White king e1, rook h1; Black king c1. White to move.

![1.4: the rook already occupies a corner; White to move](images/krk-half-board/krk-half-illustrated-corner-01.svg)

The rook is already in a corner. Move to another safe corner, then resume at 1.1.

**Complete line:** 1. Rh8 Kb1 2. Rc8 Ka1 3. Rb8 Ka2 4. Kd2 Ka1 5. Kc2 Ka2 6. Ra8# 1-0

[Annotated PGN](../examples/krk-half-illustrated-corner.pgn)

## Rule map

Every core rule has an illustrated occurrence below. 3.2(2) identifies step 2 inside quarter-board rule 3.2. The optional half-board switching extension is not included.

| Rule | First illustrated occurrence |
| --- | --- |
| 0.1(1) - Stalemate trap | 0.1: mate from the corner stalemate trap |
| 1.1 - Half cage now | Game 1, move 3 |
| 1.2 - Enter an empty edge line | Game 1, move 1 |
| 1.3 - Go to a corner | Game 1, move 2 |
| 1.4 - Go to another corner | 1.4: the rook already occupies a corner |
| 2.R1 - Tighten the half cage | Game 1, move 8 |
| 2.R2 - Tightening square attacked | Game 1, move 6 |
| 2.R3 - Evade rook | Game 1, move 10 |
| 2.R4 - Check in king opposition | Game 1, move 12 |
| 2.R6 - King approach | Game 1, move 4 |
| 2.R7 - Wait | Game 1, move 7 |
| 2.F1 - Tighten the half cage | Game 2, move 8 |
| 2.F2 - Tightening square attacked | Game 2, move 6 |
| 2.F3 - Evade rook | Game 2, move 10 |
| 2.F4 - Check in king opposition | Game 2, move 12 |
| 2.F6 - King approach | Game 2, move 4 |
| 2.F7 - Wait | Game 2, move 7 |

## Scope and sources

These are selected legal examples. Rule coverage is not a proof of correctness over all starts and is not a human usability trial. They use White to move with a zero half-move clock. The complete PGNs are checked against the current stateful controllers and an independent chess library.

Production source commit: `e06a5f0e0ab1aa8d5d3b4019ee27a0a0d48d8605`. Runtime source identity: `5fbec7df062d2463`. The diagrams and captions are generated from the PGNs by [the guide builder](../../../tools/build_illustrated_guides.py). See [reproduction and artwork credits](README.md).
