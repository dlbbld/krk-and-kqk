# KQK Knight Follow: an illustrated companion

Build a cage. Follow at knight distance. Finish.

[Printable PDF](../../../output/pdf/kqk-knight-follow-illustrated.pdf) | [Exact playing instructions](../kqk-knight-follow-method.md)

Development companion. These examples explain the existing instructions and add no playing rule.

## See the plan

First the queen and two board edges confine Black to a valid quarter cage. One queen move then makes that cage as small as possible, if it can be made smaller. In phase three, our queen follows Black's king at knight distance. If Black moves out of knight distance, the queen restores it; when no queen rule supplies a move, our king makes a waiting move. Following, together with the edge and corner moves, reaches the target cage, where Black is confined to two neighbouring edge squares. Our king then walks towards the support mating square, and the queen mates.

Phase 1 builds the quarter cage; phase 2 shrinks it once, if it can be made smaller; in phase 3, our queen follows Black's king at knight distance until the target cage; in phase 4, our king walks towards the support mating square and the queen mates.

| Build and shrink | Wait with the king | Reach the target cage |
| --- | --- | --- |
| ![Build and shrink](images/kqk-knight-follow/overview-1.svg) | ![Wait with the king](images/kqk-knight-follow/overview-2.svg) | ![Reach the target cage](images/kqk-knight-follow/overview-3.svg) |
| After reaching the a-file, the queen builds the cage, then shrinks it. | No queen rule supplies a move. Kd2 waits outside the cage; after Black replies, the queen can follow again. | After following, inversion and restoring knight distance, the queen reaches its cage lock square. King support and mate follow. |

The overview pictures are checkpoints after Black's reply (or at mate). Each walkthrough diagram is before White's decision: the orange arrow shows White's move, and the smaller blue arrow shows Black's following reply. These are successive moves. A mating diagram shows the result after White's move, with no reply arrow. Pale shading marks the current cage. In a mating diagram the mated king's square is light orange instead. Once the queen reaches its cage lock square, soft red rings mark that square and the king support mating square. Mating diagrams have no target rings.

These games use the adopted Knight Follow method. A quarter cage with the queen a knight's move from its corner is invalid; building, shrinking and following use valid quarter cages. The overview checkpoints come from the complete game below.

One complete game shows edge-file preparation, construction, shrinking, the king waiting move on move 4, following, inversion from the a-file on move 6 and restoring knight distance on move 7. The king then approaches the support mating square with two diagonal steps followed by two straight steps. The longest-defence game follows the walkthrough.

Read each move with its phase and rule label. The reason describes that move; the linked instruction document supplies the full priority order and all permitted choices. The Black replies are selected illustrations, not longest-defence claims. The longest defence is shown last.

## Game 1: Prepare, wait, follow, invert and mate

White king c2, queen b2; Black king e3. White to move.

[Download the complete annotated PGN](../examples/kqk-knight-follow-illustrated-complete.pgn)

This complete game takes 13 White moves in the main line.

### Game 1, move 1: Qa2

**Phase 1 - 1.2: Reach a king-free edge line.**

![KQK Knight Follow, game 1, move 1; White to move](images/kqk-knight-follow/kqk-knight-follow-illustrated-complete-01.svg)

No queen move builds a valid quarter cage. Our king c2 blocks Qe2, and Black's king e3 attacks Qd4. Move to the king-free a-file with Qa2. After ...Kd4 there is still no cage.

Black replies **1... Kd4**.

### Game 1, move 2: Qa3

**Phase 1 - 1.1: Build a quarter cage.**

![KQK Knight Follow, game 1, move 2; White to move](images/kqk-knight-follow/kqk-knight-follow-illustrated-complete-02.svg)

Build with Qa3. The valid quarter cage has corner h8: files a-h and ranks 3-8, including the queen boundaries, contain 48 squares. Our king c2 stays outside below it.

Black replies **2... Kc4**.

### Game 1, move 3: Qb3+

**Phase 2 - 2.1: Shrink as much as possible.**

![KQK Knight Follow, game 1, move 3; White to move](images/kqk-knight-follow/kqk-knight-follow-illustrated-complete-03.svg)

Shrink once as far as possible with Qb3. The cage keeps corner h8 and shrinks from 48 to 42 squares. After ...Kd4, the queen is at knight distance, but cannot make a permitted following move.

Black replies **3... Kd4**.

### Game 1, move 4: Kd2

**Phase 3 - 3.6: King waiting move.**

![KQK Knight Follow, game 1, move 4; White to move](images/kqk-knight-follow/kqk-knight-follow-illustrated-complete-04.svg)

No queen rule supplies a move: no move to knight distance keeps a valid cage with the same corner h8. Play the king waiting move Kd2, outside the cage. The queen stays on b3. After ...Kc5 it can follow again.

Black replies **4... Kc5**.

### Game 1, move 5: Qa4

**Phase 3 - 3.5: Follow.**

![KQK Knight Follow, game 1, move 5; White to move](images/kqk-knight-follow/kqk-knight-follow-illustrated-complete-05.svg)

Our queen b3 is at knight distance from Black's king c5. Follow with Qa4, keeping knight distance and a valid cage with corner h8. Black replies ...Kb6, leaving the queen at knight distance on the a-file.

Black replies **5... Kb6**.

### Game 1, move 6: Qc4

**Phase 3 - 3.3: Invert from edge file.**

![KQK Knight Follow, game 1, move 6; White to move](images/kqk-knight-follow/kqk-knight-follow-illustrated-complete-06.svg)

Invert from the edge file. Move the queen from a4 along its rank to c4, again at knight distance from Black's king b6. The valid cage changes corner from h8 to a8. Black replies ...Ka7.

Black replies **6... Ka7**.

### Game 1, move 7: Qc6

**Phase 3 - 3.4: Restore knight distance.**

![KQK Knight Follow, game 1, move 7; White to move](images/kqk-knight-follow/kqk-knight-follow-illustrated-complete-07.svg)

Black has moved out of knight distance. Restore it with Qc6, keeping a valid cage with corner a8. This does not yet make the target cage. Black replies ...Kb8.

Black replies **7... Kb8**.

### Game 1, move 8: Qd7

**Phase 3 - 3.5: Follow.**

![KQK Knight Follow, game 1, move 8; White to move](images/kqk-knight-follow/kqk-knight-follow-illustrated-complete-08.svg)

Follow from c6 to d7 at knight distance from Black's king b8. The queen reaches its cage lock square d7, creating the target cage. Black is confined to a8 and b8. The support mating square is b6 and the mating square is b7.

Black replies **8... Ka8**.

### Game 1, move 9: Kc3

**Phase 4 - 4.1: Reach the support mating square.**

![KQK Knight Follow, game 1, move 9; White to move](images/kqk-knight-follow/kqk-knight-follow-illustrated-complete-09.svg)

Keep the queen on d7. Our king d2 shares neither rank nor file with the support mating square b6. Step diagonally towards it to c3, outside the cage. The red circles mark d7 and b6.

Black replies **9... Kb8**.

### Game 1, move 10: Kb4

**Phase 4 - 4.1: Reach the support mating square.**

![KQK Knight Follow, game 1, move 10; White to move](images/kqk-knight-follow/kqk-knight-follow-illustrated-complete-10.svg)

Take the second diagonal step, to b4. Our king now shares the b-file with the support mating square b6, so the remaining approach is straight.

Black replies **10... Ka8**.

### Game 1, move 11: Kb5

**Phase 4 - 4.1: Reach the support mating square.**

![KQK Knight Follow, game 1, move 11; White to move](images/kqk-knight-follow/kqk-knight-follow-illustrated-complete-11.svg)

Step straight along the shared b-file to b5, towards the fixed support mating square b6. The queen keeps Black confined to a8 and b8.

Black replies **11... Kb8**.

### Game 1, move 12: Kb6

**Phase 4 - 4.1: Reach the support mating square.**

![KQK Knight Follow, game 1, move 12; White to move](images/kqk-knight-follow/kqk-knight-follow-illustrated-complete-12.svg)

Take the second straight step to b6. Our king has reached the support mating square and guards b7. The complete approach was d2-c3-b4-b5-b6: two diagonal steps, then two straight steps.

Black replies **12... Ka8**.

### Game 1, move 13: Qb7#

**Phase 4 - 4.2: Mate.**

![KQK Knight Follow, game 1, move 13; after checkmate](images/kqk-knight-follow/kqk-knight-follow-illustrated-complete-13.svg)

Move the queen from d7 to the mating square b7: Qb7 is checkmate under phase four's Mate rule. The final diagram omits both red circles so the mate is the focus.

**After White's move: checkmate.**

## The longest defence: 32 White moves

White king a1, queen h3; Black king c2. White to move.

![The longest defence: 32 White moves; White to move](images/kqk-knight-follow/kqk-knight-follow-illustrated-longest-01.svg)

Our king a1 stands inside the block between the queen h3 and the corner a1, so there is no quarter cage, and no queen move builds a valid one. The queen already stands on a king-free edge line, the h-file, so it moves to a free corner not attacked by Black's king: Qh1; Qh8 is also permitted. From here on, this game takes at every turn the permitted White move and the Black reply that make the game longest. It ends on move 32, the longest game the method permits.

**Copyable PGN, including the starting position:**

The rule for each White move is a comment in curly braces. Copy the complete block, including the headers, into your chess program.

```pgn
[Event "KQK Knight Follow - longest defence"]
[Site "?"]
[Date "2026.11.17"]
[Round "?"]
[White "KQK Knight Follow method"]
[Black "Longest defence"]
[Result "1-0"]
[FEN "8/8/8/8/8/7Q/2k5/K7 w - - 0 1"]
[SetUp "1"]

1. Qh1 { 1.3 } 1... Kd3 2. Qg2 { 1.1 } 2... Ke3 3. Kb1 { 3.6 } 3... Kf4 4. Qh3 { 3.5 }
4... Ke5 5. Qf3 { 3.4 } 5... Kd4 6. Qe2 { 3.5 } 6... Kc3 7. Ka1 { 3.6 } 7... Kd4 8. Qf3
{ 3.5 } 8... Ke5 9. Qg4 { 3.5 } 9... Kf6 10. Qh5 { 3.5 } 10... Ke7 11. Qf5 { 3.4 }
11... Kd6 12. Qe4 { 3.5 } 12... Kc5 13. Qd3 { 3.5 } 13... Kb4 14. Qc2 { 3.5 } 14... Ka3
15. Kb1 { 3.6 } 15... Kb4 16. Qd3 { 3.5 } 16... Kc5 17. Qe4 { 3.5 } 17... Kd6 18. Qf5
{ 3.5 } 18... Ke7 19. Qg6 { 3.5 } 19... Kd8 20. Qe6 { 3.4 } 20... Kc7 21. Qd5 { 3.5 }
21... Kb6 22. Qc4 { 3.5 } 22... Ka5 23. Qb3 { 3.5 } 23... Ka6 24. Qb4 { 3.4 } 24... Ka7
25. Qb5 { 3.4 } 25... Ka8 26. Kc2 { 4.1 } 26... Ka7 27. Kc3 { 4.1 } 27... Ka8 28. Kc4
{ 4.1 } 28... Ka7 29. Kc5 { 4.1 } 29... Ka8 30. Kc6 { 4.1 } 30... Ka7 31. Kc7 { 4.1 }
31... Ka8 32. Qb7# { 4.2 } 1-0
```

[Fully annotated PGN](../examples/kqk-knight-follow-illustrated-longest.pgn)


## Scope and sources

These are selected legal examples. Rule coverage is not a proof of correctness over all starts. They use White to move with a zero half-move clock. The complete PGNs are checked against the current stateful controllers and an independent chess library.

Each annotated PGN records its original source commit and runtime identity. The diagrams and captions are generated from the PGNs by [the guide builder](../../../tools/build_illustrated_guides.py). See [reproduction and artwork credits](README.md).
