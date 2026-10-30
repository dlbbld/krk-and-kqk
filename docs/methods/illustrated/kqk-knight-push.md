# KQK Knight Push: an illustrated companion

Build and shrink the cage. Give the queen room. Finish.

[Printable PDF](../../../output/pdf/kqk-knight-push-illustrated.pdf) | [Exact playing instructions](../kqk-knight-push-method.md)

Development companion. Practical usability has not been tested. These examples explain the existing instructions and add no playing rule.

## See the plan

First the queen and two board edges confine Black. One maximum shrink makes that cage smaller. Choose rank or file play from its dimensions and keep the choice. The queen uses the one-line and knight-distance rules; our king waits outside the cage when no earlier queen rule supplies a move. At the final cage, our king approaches the support mating square.

Phase 1 builds the cage; phase 2 shrinks once; phase 3 selects a direction and creates the final cage; phase 4 brings king support and mates.

| Build a cage | Shrink once | Reach the final cage |
| --- | --- | --- |
| ![Build a cage](images/kqk-knight-push/overview-1.svg) | ![Shrink once](images/kqk-knight-push/overview-2.svg) | ![Reach the final cage](images/kqk-knight-push/overview-3.svg) |
| Black is in the queen quarter cage; our king is outside. | 2.1 makes the smallest safe same-corner cage available on this turn. | The queen occupies a cage lock square. King support and mate follow. |

The overview pictures are checkpoints after Black's reply (or at mate). Each walkthrough diagram is before White's decision: the orange arrow shows White's move, and the smaller blue arrow shows Black's following reply. These are successive moves. A mating diagram shows the result after White's move, with no reply arrow. Pale shading marks the current cage. A green ring marks the approach or waiting target only when that rule uses it.

These games use the adopted Knight Push method. No experimental waiting-square variation is included.

Together these two ten-White-move games illustrate all four phases and all sixteen rules.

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

The a-file gives the queen a route past our king. Qa3+ builds a queen quarter cage at h1, with our king outside. After ...Kc2, phase one is complete.

Black replies **3... Kc2**.

### The resulting first cage

![After 3... Kc2: the first cage](images/kqk-knight-push/kqk-knight-push-illustrated-interior-cage.svg)

The first queen quarter cage now exists at h1. Our king d4 is outside it. The preparation has solved the obstruction; the full PGN continues through the final cage to mate.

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

**Phase 1 - 1.1: Build a queen quarter cage.**

![KQK Knight Push, game 1, move 2; White to move](images/kqk-knight-push/kqk-knight-push-illustrated-rank-02.svg)

Create a queen quarter cage on a safe or guarded square. Our king stays outside the rectangular block; then proceed to the shrinking phase.

Black replies **2... Kc6**. Resume according to the selected rule's continuation.

### Game 1, move 3: Qb5+

**Phase 2 - 2.1: Shrink as much as possible.**

![KQK Knight Push, game 1, move 3; White to move](images/kqk-knight-push/kqk-knight-push-illustrated-rank-03.svg)

Make one maximum shrink at the same corner, using a safe or guarded queen destination. Then proceed to phase three.

Black replies **3... Kd6**. Resume according to the selected rule's continuation.

### Game 1, move 4: Kb4

**Phase 3 - 3.R5: Waiting move stay.**

![KQK Knight Push, game 1, move 4; White to move](images/kqk-knight-push/kqk-knight-push-illustrated-rank-04.svg)

Our king starts on the waiting move target, a4. Move to another square outside the queen quarter cage at king distance one from the queen.

Black replies **4... Kc7**. Resume according to the selected rule's continuation.

### Game 1, move 5: Qa6

**Phase 3 - 3.R2: Reach knight distance.**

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

The earlier queen rules supply no move. Approach the current waiting move target, d5, while staying outside the queen quarter cage.

Black replies **7... Kb8**. Resume according to the selected rule's continuation.

### Game 1, move 8: Qd7

**Phase 3 - 3.R1: Make the queen one-rank quarter cage.**

![KQK Knight Push, game 1, move 8; White to move](images/kqk-knight-push/kqk-knight-push-illustrated-rank-08.svg)

One queen step makes the smallest available one-rank quarter cage. After Black replies, check whether the final cage is present.

Black replies **8... Ka8**. Resume according to the selected rule's continuation.

### Game 1, move 9: Kb6

**Phase 4 - 4.1: Reach the support mating square.**

![KQK Knight Push, game 1, move 9; White to move](images/kqk-knight-push/kqk-knight-push-illustrated-rank-09.svg)

The queen holds the final cage. Move our king outside it, choosing an available square nearest the support mating square b6.

Black replies **9... Kb8**. Resume according to the selected rule's continuation.

### Game 1, move 10: Qb7#

**Phase 4 - 4.2: Mate.**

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

**Phase 1 - 1.1: Build a queen quarter cage.**

![KQK Knight Push, game 2, move 2; White to move](images/kqk-knight-push/kqk-knight-push-illustrated-file-02.svg)

Create a queen quarter cage on a safe or guarded square. Our king stays outside the rectangular block; then proceed to the shrinking phase.

Black replies **2... Kf3**. Resume according to the selected rule's continuation.

### Game 2, move 3: Qe2+

**Phase 2 - 2.1: Shrink as much as possible.**

![KQK Knight Push, game 2, move 3; White to move](images/kqk-knight-push/kqk-knight-push-illustrated-file-03.svg)

Make one maximum shrink at the same corner, using a safe or guarded queen destination. Then proceed to phase three.

Black replies **3... Kf4**. Resume according to the selected rule's continuation.

### Game 2, move 4: Ke1

**Phase 3 - 3.F5: Waiting move stay.**

![KQK Knight Push, game 2, move 4; White to move](images/kqk-knight-push/kqk-knight-push-illustrated-file-04.svg)

Our king starts on the waiting move target, d1. Move to another square outside the queen quarter cage at king distance one from the queen.

Black replies **4... Kg3**. Resume according to the selected rule's continuation.

### Game 2, move 5: Qf1

**Phase 3 - 3.F2: Reach knight distance.**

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

The earlier queen rules supply no move. Approach the current waiting move target, e4, while staying outside the queen quarter cage.

Black replies **7... Kh2**. Resume according to the selected rule's continuation.

### Game 2, move 8: Qg4

**Phase 3 - 3.F1: Make the queen one-file quarter cage.**

![KQK Knight Push, game 2, move 8; White to move](images/kqk-knight-push/kqk-knight-push-illustrated-file-08.svg)

One queen step makes the smallest available one-file quarter cage. After Black replies, check whether the final cage is present.

Black replies **8... Kh1**. Resume according to the selected rule's continuation.

### Game 2, move 9: Kf2

**Phase 4 - 4.1: Reach the support mating square.**

![KQK Knight Push, game 2, move 9; White to move](images/kqk-knight-push/kqk-knight-push-illustrated-file-09.svg)

The queen holds the final cage. Move our king outside it, choosing an available square nearest the support mating square f2.

Black replies **9... Kh2**. Resume according to the selected rule's continuation.

### Game 2, move 10: Qg2#

**Phase 4 - 4.2: Mate.**

![KQK Knight Push, game 2, move 10; after checkmate](images/kqk-knight-push/kqk-knight-push-illustrated-file-10.svg)

Our king is on the support mating square. Move the queen diagonally next to the corner: checkmate.

**After White's move: checkmate.**

## Rule map

Every core rule has an illustrated occurrence below. 3.2(2) identifies step 2 inside quarter-board rule 3.2. The optional half-board switching extension is not included.

| Rule | First illustrated occurrence |
| --- | --- |
| 1.1 - Build a queen quarter cage | Opening problem, move 3 |
| 1.2 - Reach an empty edge line | Opening problem, move 1 |
| 1.3 - Reach a corner | Opening problem, move 2 |
| 2.1 - Shrink as much as possible | Game 1, move 3 |
| 3.R1 - Make the queen one-rank quarter cage | Game 1, move 8 |
| 3.R2 - Reach knight distance | Game 1, move 5 |
| 3.R3 - Invert from an edge file | Game 1, move 6 |
| 3.R4 - Waiting move approach | Game 1, move 7 |
| 3.R5 - Waiting move stay | Game 1, move 4 |
| 3.F1 - Make the queen one-file quarter cage | Game 2, move 8 |
| 3.F2 - Reach knight distance | Game 2, move 5 |
| 3.F3 - Invert from an edge rank | Game 2, move 6 |
| 3.F4 - Waiting move approach | Game 2, move 7 |
| 3.F5 - Waiting move stay | Game 2, move 4 |
| 4.1 - Reach the support mating square | Game 1, move 9 |
| 4.2 - Mate | Game 1, move 10 |

## Scope and sources

These are selected legal examples. Rule coverage is not a proof of correctness over all starts and is not a human usability trial. They use White to move with a zero half-move clock. The complete PGNs are checked against the current stateful controllers and an independent chess library.

Production source commit: `c97619c33acdf39d0e474543db8fa062bee50ed3`. Runtime source identity: `019db31c7673860c`. The diagrams and captions are generated from the PGNs by [the guide builder](../../../tools/build_illustrated_guides.py). See [reproduction and artwork credits](README.md).
