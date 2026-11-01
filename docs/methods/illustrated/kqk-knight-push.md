# KQK Knight Push: an illustrated companion

Build and shrink the cage. Give the queen room. Finish.

[Printable PDF](../../../output/pdf/kqk-knight-push-illustrated.pdf) | [Exact playing instructions](../kqk-knight-push-method.md)

Development companion. Practical usability has not been tested. These examples explain the existing instructions and add no playing rule.

## See the plan

First the queen and two board edges confine Black. One maximum shrink makes that cage smaller. Choose rank or file play from its dimensions and keep the choice. The queen reaches knight distance, or makes the one-line cage by one step; our king waits outside the cage when no earlier queen rule supplies a move. Once the cage is one-line, phase four brings the queen to the cage lock square. At the final cage, our king approaches the support mating square.

Phase 1 builds the cage; phase 2 shrinks once; phase 3 selects a direction and creates the one-line cage; phase 4 reaches the final cage; phase 5 brings king support and mates.

| Build a cage | Shrink once | Reach the final cage |
| --- | --- | --- |
| ![Build a cage](images/kqk-knight-push/overview-1.svg) | ![Shrink once](images/kqk-knight-push/overview-2.svg) | ![Reach the final cage](images/kqk-knight-push/overview-3.svg) |
| Black is in the quarter cage; our king is outside. | 2.1 makes the smallest safe same-corner cage available on this turn. | The queen occupies a cage lock square. King support and mate follow. |

The overview pictures are checkpoints after Black's reply (or at mate). Each walkthrough diagram is before White's decision: the orange arrow shows White's move, and the smaller blue arrow shows Black's following reply. These are successive moves. A mating diagram shows the result after White's move, with no reply arrow. Pale shading marks the current cage. A green ring marks the approach or waiting target only when that rule uses it.

These games use the adopted Knight Push method. No experimental waiting-square variation is included. A quarter cage with the queen a knight's move from its corner is invalid; ordinary construction uses valid quarter cages.

The four main games and the short entry case together illustrate all five phases and all twenty rules.

Read each move with its phase and rule label. The reason describes that move; the linked instruction document supplies the full priority order and all permitted choices. The Black replies are selected illustrations, not longest-defence claims.

## The opening problem: an interior queen

White starts with Kd4 and Qf6 against Ke2. No safe 1.1 construction is available: Qc3 is blocked by our king on d4, while Qf3 would allow ...Kxf3. The selected line routes the queen to an empty edge and then a corner before it can build the first cage.

The following three decisions show 1.2, 1.3 and 1.1 in order. The corner move is needed after the selected 1...Kd1 reply; other permitted choices and replies can allow earlier construction. This is not a claim that every 1.2 start must take three moves.

[Download the complete eight-White-move game](../examples/kqk-knight-push-illustrated-interior.pgn)

### Opening move 1: Qd8 (1.2)

![Opening move 1; White to move](images/kqk-knight-push/kqk-knight-push-illustrated-interior-01.svg)

No safe cage-building move exists. Our king d4 blocks Qc3; Qf3 would leave the queen capturable by Black. Qd8 reaches an empty edge line.

Black replies **1... Kd1**.

### Opening move 2: Qa8 (1.3)

![Opening move 2; White to move](images/kqk-knight-push/kqk-knight-push-illustrated-interior-02.svg)

After ...Kd1, our king still blocks the useful descent on the d-file. 1.1 remains unavailable. The queen is already on an empty edge line, so 1.3 moves it to a corner.

Black replies **2... Kc1**.

### Opening move 3: Qa3+ (1.1)

![Opening move 3; White to move](images/kqk-knight-push/kqk-knight-push-illustrated-interior-03.svg)

The a-file gives the queen a route past our king. Qa3+ builds a valid quarter cage at h1, with our king outside. After ...Kc2, phase one is complete.

Black replies **3... Kc2**.

### The resulting first cage

![After 3... Kc2: the first cage](images/kqk-knight-push/kqk-knight-push-illustrated-interior-cage.svg)

The first valid quarter cage now exists at h1. Our king d4 is outside it. The preparation has solved the obstruction; the full PGN continues through the final cage to mate.

The important distinction is between a geometric rectangle, a safe construction and a route the queen can actually take. Our own king can obstruct that route. The main games below then illustrate the full rank and file rule lists.

## Game 1: Rank play: build the final cage

White king a4, queen h6; Black king c5. White to move.

[Download the complete annotated PGN](../examples/kqk-knight-push-illustrated-rank.pgn)

This complete game takes 10 White moves.

### Game 1, move 1: Qh1

**Phase 1 - 1.3: Reach a corner.**

![KQK Knight Push, game 1, move 1; White to move](images/kqk-knight-push/kqk-knight-push-illustrated-rank-01.svg)

Move the queen to a free corner not attacked by Black. After the reply, continue directly with 1.1.

Black replies **1... Kd6**. Resume according to the selected rule's continuation.

### Game 1, move 2: Qb1

**Phase 1 - 1.1: Build a quarter cage.**

![KQK Knight Push, game 1, move 2; White to move](images/kqk-knight-push/kqk-knight-push-illustrated-rank-02.svg)

Create a valid quarter cage on a safe or guarded square. Our king stays outside the rectangular block; then proceed to the shrinking phase.

Black replies **2... Kc6**. Resume according to the selected rule's continuation.

### Game 1, move 3: Qb5+

**Phase 2 - 2.1: Shrink as much as possible.**

![KQK Knight Push, game 1, move 3; White to move](images/kqk-knight-push/kqk-knight-push-illustrated-rank-03.svg)

Make one maximum shrink at the same corner, using a safe or guarded queen destination. Then proceed to phase three.

Black replies **3... Kd6**. Resume according to the selected rule's continuation.

### Game 1, move 4: Kb4

**Phase 3 - 3.R5: Waiting move stay.**

![KQK Knight Push, game 1, move 4; White to move](images/kqk-knight-push/kqk-knight-push-illustrated-rank-04.svg)

Our king starts on the waiting move target, a4. Move to another square outside the valid quarter cage at king distance one from the queen.

Black replies **4... Kc7**. Resume according to the selected rule's continuation.

### Game 1, move 5: Qa6

**Phase 3 - 3.R1: Reach knight distance.**

![KQK Knight Push, game 1, move 5; White to move](images/kqk-knight-push/kqk-knight-push-illustrated-rank-05.svg)

Reach knight distance from Black, keeping the same cage corner and not increasing its rank span. Test for the final cage after White's move.

Black replies **5... Kb8**. Resume according to the selected rule's continuation.

### Game 1, move 6: Qc6

**Phase 3 - 3.R3: Invert from an edge file.**

![KQK Knight Push, game 1, move 6; White to move](images/kqk-knight-push/kqk-knight-push-illustrated-rank-06.svg)

From the edge, move the queen along its rank to the other knight-distance square. The cage corner changes horizontally.

Black replies **6... Ka7**. Resume according to the selected rule's continuation.

### Game 1, move 7: Kc5

**Phase 3 - 3.R4: Waiting move approach.**

![KQK Knight Push, game 1, move 7; White to move](images/kqk-knight-push/kqk-knight-push-illustrated-rank-07.svg)

The earlier queen rules supply no move. Approach the current waiting move target, d5, while staying outside the valid quarter cage.

Black replies **7... Kb8**. Resume according to the selected rule's continuation.

### Game 1, move 8: Qd7

**Phase 3 - 3.R1: Reach knight distance.**

![KQK Knight Push, game 1, move 8; White to move](images/kqk-knight-push/kqk-knight-push-illustrated-rank-08.svg)

Reach knight distance again. Qd7 keeps the a8 corner and makes the cage one-rank; it is the a8 cage lock square, so White's move makes the final cage. After Black replies, continue with 5.1.

Black replies **8... Ka8**. Resume according to the selected rule's continuation.

### Game 1, move 9: Kb6

**Phase 5 - 5.1: Reach the support mating square.**

![KQK Knight Push, game 1, move 9; White to move](images/kqk-knight-push/kqk-knight-push-illustrated-rank-09.svg)

The queen holds the final cage. Move our king outside it, choosing an available square nearest the support mating square b6.

Black replies **9... Kb8**. Resume according to the selected rule's continuation.

### Game 1, move 10: Qb7#

**Phase 5 - 5.2: Mate.**

![KQK Knight Push, game 1, move 10; after checkmate](images/kqk-knight-push/kqk-knight-push-illustrated-rank-10.svg)

Our king is on the support mating square. Move the queen diagonally next to the corner: checkmate.

**After White's move: checkmate.**

## Game 2: File play: the reflected construction

White king d1, queen c1; Black king f2. White to move.

[Download the complete annotated PGN](../examples/kqk-knight-push-illustrated-file.pgn)

This complete game takes 10 White moves.

### Game 2, move 1: Qa1

**Phase 1 - 1.2: Reach an empty edge line.**

![KQK Knight Push, game 2, move 1; White to move](images/kqk-knight-push/kqk-knight-push-illustrated-file-01.svg)

A cage-building move is unavailable. Reach an empty edge line safely. After Black replies, follow the cage-dependent continuation.

Black replies **1... Ke3**. Resume according to the selected rule's continuation.

### Game 2, move 2: Qa2

**Phase 1 - 1.1: Build a quarter cage.**

![KQK Knight Push, game 2, move 2; White to move](images/kqk-knight-push/kqk-knight-push-illustrated-file-02.svg)

Create a valid quarter cage on a safe or guarded square. Our king stays outside the rectangular block; then proceed to the shrinking phase.

Black replies **2... Kf3**. Resume according to the selected rule's continuation.

### Game 2, move 3: Qe2+

**Phase 2 - 2.1: Shrink as much as possible.**

![KQK Knight Push, game 2, move 3; White to move](images/kqk-knight-push/kqk-knight-push-illustrated-file-03.svg)

Make one maximum shrink at the same corner, using a safe or guarded queen destination. Then proceed to phase three.

Black replies **3... Kf4**. Resume according to the selected rule's continuation.

### Game 2, move 4: Ke1

**Phase 3 - 3.F5: Waiting move stay.**

![KQK Knight Push, game 2, move 4; White to move](images/kqk-knight-push/kqk-knight-push-illustrated-file-04.svg)

Our king starts on the waiting move target, d1. Move to another square outside the valid quarter cage at king distance one from the queen.

Black replies **4... Kg3**. Resume according to the selected rule's continuation.

### Game 2, move 5: Qf1

**Phase 3 - 3.F1: Reach knight distance.**

![KQK Knight Push, game 2, move 5; White to move](images/kqk-knight-push/kqk-knight-push-illustrated-file-05.svg)

Reach knight distance from Black, keeping the same cage corner and not increasing its file span. Test for the final cage after White's move.

Black replies **5... Kh2**. Resume according to the selected rule's continuation.

### Game 2, move 6: Qf3

**Phase 3 - 3.F3: Invert from an edge rank.**

![KQK Knight Push, game 2, move 6; White to move](images/kqk-knight-push/kqk-knight-push-illustrated-file-06.svg)

From the edge, move the queen along its file to the other knight-distance square. The cage corner changes vertically.

Black replies **6... Kg1**. Resume according to the selected rule's continuation.

### Game 2, move 7: Ke2

**Phase 3 - 3.F4: Waiting move approach.**

![KQK Knight Push, game 2, move 7; White to move](images/kqk-knight-push/kqk-knight-push-illustrated-file-07.svg)

The earlier queen rules supply no move. Approach the current waiting move target, e4, while staying outside the valid quarter cage.

Black replies **7... Kh2**. Resume according to the selected rule's continuation.

### Game 2, move 8: Qg4

**Phase 3 - 3.F1: Reach knight distance.**

![KQK Knight Push, game 2, move 8; White to move](images/kqk-knight-push/kqk-knight-push-illustrated-file-08.svg)

Reach knight distance again. Qg4 keeps the h1 corner and makes the cage one-file; it is the h1 cage lock square, so White's move makes the final cage. After Black replies, continue with 5.1.

Black replies **8... Kh1**. Resume according to the selected rule's continuation.

### Game 2, move 9: Kf2

**Phase 5 - 5.1: Reach the support mating square.**

![KQK Knight Push, game 2, move 9; White to move](images/kqk-knight-push/kqk-knight-push-illustrated-file-09.svg)

The queen holds the final cage. Move our king outside it, choosing an available square nearest the support mating square f2.

Black replies **9... Kh2**. Resume according to the selected rule's continuation.

### Game 2, move 10: Qg2#

**Phase 5 - 5.2: Mate.**

![KQK Knight Push, game 2, move 10; after checkmate](images/kqk-knight-push/kqk-knight-push-illustrated-file-10.svg)

Our king is on the support mating square. Move the queen diagonally next to the corner: checkmate.

**After White's move: checkmate.**

## Game 3: Rank play: a one-rank cage, then phase four

White king g8, queen f6; Black king d7. White to move.

[Download the complete annotated PGN](../examples/kqk-knight-push-illustrated-rank-phase-four.pgn)

This complete game takes 10 White moves.

### Game 3, move 1: Kg7

**Phase 3 - 3.R4: Waiting move approach.**

![KQK Knight Push, game 3, move 1; White to move](images/kqk-knight-push/kqk-knight-push-illustrated-rank-phase-four-01.svg)

Phase two is skipped: no safe queen move makes a smaller cage at a8. The cage spans three ranks and six files, so choose rank play. No queen rule supplies a move: knight distance would change the corner or add a rank, and Qf7 would put the queen on Black's rank. Approach the waiting move target g5 from outside the cage.

Black replies **1... Ke8**. Resume according to the selected rule's continuation.

### Game 3, move 2: Qf7+

**Phase 3 - 3.R2: Make the one-rank quarter cage.**

![KQK Knight Push, game 3, move 2; White to move](images/kqk-knight-push/kqk-knight-push-illustrated-rank-phase-four-02.svg)

Knight distance is still not available at the a8 corner without adding a rank. One queen step to f7, guarded by our king, makes the smallest one-rank quarter cage. It is not the final cage, so after Black replies continue with 4.1.

Black replies **2... Kd8**. Resume according to the selected rule's continuation.

### Game 3, move 3: Kf6

**Phase 4 - 4.3: Approach the support mating square.**

![KQK Knight Push, game 3, move 3; White to move](images/kqk-knight-push/kqk-knight-push-illustrated-rank-phase-four-03.svg)

Phase four: the cage lock square is d7 and the support mating square b6. Black's king on d8 attacks d7 and e7, which our king does not guard, so the queen can neither reach d7 nor follow along its rank. Move our king outside the cage towards b6.

Black replies **3... Kc8**. Resume according to the selected rule's continuation.

### Game 3, move 4: Qe7

**Phase 4 - 4.2: Follow along the line.**

![KQK Knight Push, game 3, move 4; White to move](images/kqk-knight-push/kqk-knight-push-illustrated-rank-phase-four-04.svg)

Black's king on c8 still attacks d7. Follow along the rank: Qe7 is one square closer to the cage lock square and keeps the one-rank cage with the same corner.

Black replies **4... Kb8**. Resume according to the selected rule's continuation.

### Game 3, move 5: Qd7

**Phase 4 - 4.1: Reach the cage lock square.**

![KQK Knight Push, game 3, move 5; White to move](images/kqk-knight-push/kqk-knight-push-illustrated-rank-phase-four-05.svg)

Black's king on b8 no longer attacks d7. The queen reaches the cage lock square: the final cage. After Black replies, continue with 5.1.

Black replies **5... Ka8**. Resume according to the selected rule's continuation.

### Game 3, move 6: Ke5

**Phase 5 - 5.1: Reach the support mating square.**

![KQK Knight Push, game 3, move 6; White to move](images/kqk-knight-push/kqk-knight-push-illustrated-rank-phase-four-06.svg)

The queen holds the final cage. Move our king outside it to an available square with the smallest king distance to the support mating square b6. Ke5 is one of the permitted squares.

Black replies **6... Kb8**. Resume according to the selected rule's continuation.

### Game 3, move 7: Kd4

**Phase 5 - 5.1: Reach the support mating square.**

![KQK Knight Push, game 3, move 7; White to move](images/kqk-knight-push/kqk-knight-push-illustrated-rank-phase-four-07.svg)

Continue towards b6 by the closest available outside squares.

Black replies **7... Ka8**. Resume according to the selected rule's continuation.

### Game 3, move 8: Kc5

**Phase 5 - 5.1: Reach the support mating square.**

![KQK Knight Push, game 3, move 8; White to move](images/kqk-knight-push/kqk-knight-push-illustrated-rank-phase-four-08.svg)

Continue towards b6 by the closest available outside squares.

Black replies **8... Kb8**. Resume according to the selected rule's continuation.

### Game 3, move 9: Kb6

**Phase 5 - 5.1: Reach the support mating square.**

![KQK Knight Push, game 3, move 9; White to move](images/kqk-knight-push/kqk-knight-push-illustrated-rank-phase-four-09.svg)

Our king reaches the support mating square b6.

Black replies **9... Ka8**. Resume according to the selected rule's continuation.

### Game 3, move 10: Qb7#

**Phase 5 - 5.2: Mate.**

![KQK Knight Push, game 3, move 10; after checkmate](images/kqk-knight-push/kqk-knight-push-illustrated-rank-phase-four-10.svg)

Our king is on the support mating square. Move the queen diagonally next to the corner: checkmate.

**After White's move: checkmate.**

## Game 4: File play: a one-file cage, then phase four

White king h7, queen f6; Black king g4. White to move.

[Download the complete annotated PGN](../examples/kqk-knight-push-illustrated-file-phase-four.pgn)

This complete game takes 10 White moves.

### Game 4, move 1: Kg7

**Phase 3 - 3.F4: Waiting move approach.**

![KQK Knight Push, game 4, move 1; White to move](images/kqk-knight-push/kqk-knight-push-illustrated-file-phase-four-01.svg)

Phase two is skipped: no safe queen move makes a smaller cage at h1. The cage spans three files and six ranks, so choose file play. No queen rule supplies a move: knight distance would change the corner or add a file, and Qg6 would put the queen on Black's file. Approach the waiting move target e7 from outside the cage.

Black replies **1... Kh5**. Resume according to the selected rule's continuation.

### Game 4, move 2: Qg6+

**Phase 3 - 3.F2: Make the one-file quarter cage.**

![KQK Knight Push, game 4, move 2; White to move](images/kqk-knight-push/kqk-knight-push-illustrated-file-phase-four-02.svg)

Knight distance is still not available at the h1 corner without adding a file. One queen step to g6, guarded by our king, makes the smallest one-file quarter cage. It is not the final cage, so after Black replies continue with 4.1.

Black replies **2... Kh4**. Resume according to the selected rule's continuation.

### Game 4, move 3: Kf6

**Phase 4 - 4.3: Approach the support mating square.**

![KQK Knight Push, game 4, move 3; White to move](images/kqk-knight-push/kqk-knight-push-illustrated-file-phase-four-03.svg)

Phase four: the cage lock square is g4 and the support mating square f2. Black's king on h4 attacks g4 and g5, which our king does not guard, so the queen can neither reach g4 nor follow along its file. Move our king outside the cage towards f2.

Black replies **3... Kh3**. Resume according to the selected rule's continuation.

### Game 4, move 4: Qg5

**Phase 4 - 4.2: Follow along the line.**

![KQK Knight Push, game 4, move 4; White to move](images/kqk-knight-push/kqk-knight-push-illustrated-file-phase-four-04.svg)

Black's king on h3 still attacks g4. Follow along the file: Qg5 is one square closer to the cage lock square and keeps the one-file cage with the same corner.

Black replies **4... Kh2**. Resume according to the selected rule's continuation.

### Game 4, move 5: Qg4

**Phase 4 - 4.1: Reach the cage lock square.**

![KQK Knight Push, game 4, move 5; White to move](images/kqk-knight-push/kqk-knight-push-illustrated-file-phase-four-05.svg)

Black's king on h2 no longer attacks g4. The queen reaches the cage lock square: the final cage. After Black replies, continue with 5.1.

Black replies **5... Kh1**. Resume according to the selected rule's continuation.

### Game 4, move 6: Ke5

**Phase 5 - 5.1: Reach the support mating square.**

![KQK Knight Push, game 4, move 6; White to move](images/kqk-knight-push/kqk-knight-push-illustrated-file-phase-four-06.svg)

The queen holds the final cage. Move our king outside it to an available square with the smallest king distance to the support mating square f2. Ke5 is one of the permitted squares.

Black replies **6... Kh2**. Resume according to the selected rule's continuation.

### Game 4, move 7: Kd4

**Phase 5 - 5.1: Reach the support mating square.**

![KQK Knight Push, game 4, move 7; White to move](images/kqk-knight-push/kqk-knight-push-illustrated-file-phase-four-07.svg)

Continue towards f2 by the closest available outside squares.

Black replies **7... Kh1**. Resume according to the selected rule's continuation.

### Game 4, move 8: Ke3

**Phase 5 - 5.1: Reach the support mating square.**

![KQK Knight Push, game 4, move 8; White to move](images/kqk-knight-push/kqk-knight-push-illustrated-file-phase-four-08.svg)

Continue towards f2 by the closest available outside squares.

Black replies **8... Kh2**. Resume according to the selected rule's continuation.

### Game 4, move 9: Kf2

**Phase 5 - 5.1: Reach the support mating square.**

![KQK Knight Push, game 4, move 9; White to move](images/kqk-knight-push/kqk-knight-push-illustrated-file-phase-four-09.svg)

Our king reaches the support mating square f2.

Black replies **9... Kh1**. Resume according to the selected rule's continuation.

### Game 4, move 10: Qg2#

**Phase 5 - 5.2: Mate.**

![KQK Knight Push, game 4, move 10; after checkmate](images/kqk-knight-push/kqk-knight-push-illustrated-file-phase-four-10.svg)

Our king is on the support mating square. Move the queen diagonally next to the corner: checkmate.

**After White's move: checkmate.**

## Short entry cases

These cases explain entries that cannot all occur in the same ordinary game. Each diagram shows the first decision; the linked PGN contains the complete continuation to mate.

### 4.4: temporarily leave the support mating square

White king f7, queen g2; Black king h4. White to move.

![4.4: temporarily leave the support mating square; White to move](images/kqk-knight-push/kqk-knight-push-illustrated-leave-support-01.svg)

A one-file cage at h8, not yet final: play starts in phase four. Black's king attacks g3, g4 and g5, so 4.1 and 4.2 give no move, and our king is already on the support mating square f7. Step off f7 to a square next to it.

**Complete line:** 1. Kf6 Kh5 2. Qg3 Kh6 3. Qg5+ Kh7 4. Kf7 Kh8 5. Qg7# 1-0

[Annotated PGN](../examples/kqk-knight-push-illustrated-leave-support.pgn)

## Rule map

Every core rule has an illustrated occurrence below. 3.2(2) identifies step 2 inside quarter-board rule 3.2. The optional half-board switching extension is not included.

| Rule | First illustrated occurrence |
| --- | --- |
| 1.1 - Build a quarter cage | Opening problem, move 3 |
| 1.2 - Reach an empty edge line | Opening problem, move 1 |
| 1.3 - Reach a corner | Opening problem, move 2 |
| 2.1 - Shrink as much as possible | Game 1, move 3 |
| 3.R1 - Reach knight distance | Game 1, move 5 |
| 3.R2 - Make the one-rank quarter cage | Game 3, move 2 |
| 3.R3 - Invert from an edge file | Game 1, move 6 |
| 3.R4 - Waiting move approach | Game 1, move 7 |
| 3.R5 - Waiting move stay | Game 1, move 4 |
| 3.F1 - Reach knight distance | Game 2, move 5 |
| 3.F2 - Make the one-file quarter cage | Game 4, move 2 |
| 3.F3 - Invert from an edge rank | Game 2, move 6 |
| 3.F4 - Waiting move approach | Game 2, move 7 |
| 3.F5 - Waiting move stay | Game 2, move 4 |
| 4.1 - Reach the cage lock square | Game 3, move 5 |
| 4.2 - Follow along the line | Game 3, move 4 |
| 4.3 - Approach the support mating square | Game 3, move 3 |
| 4.4 - Temporarily leave the support mating square | 4.4: temporarily leave the support mating square |
| 5.1 - Reach the support mating square | Game 1, move 9 |
| 5.2 - Mate | Game 1, move 10 |

## Scope and sources

These are selected legal examples. Rule coverage is not a proof of correctness over all starts and is not a human usability trial. They use White to move with a zero half-move clock. The complete PGNs are checked against the current stateful controllers and an independent chess library.

Production source commit: `e06a5f0e0ab1aa8d5d3b4019ee27a0a0d48d8605`. Runtime source identity: `5fbec7df062d2463`. The diagrams and captions are generated from the PGNs by [the guide builder](../../../tools/build_illustrated_guides.py). See [reproduction and artwork credits](README.md).
