# KQK Knight Follow: an illustrated companion

Build a cage. Follow at knight distance. Finish.

[Printable PDF](../../../output/pdf/kqk-knight-follow-illustrated.pdf) | [Exact playing instructions](../kqk-knight-follow-method.md)

The annotated games below use the earlier Knight Follow instructions. From Kf1 and Qg1 against Kd2, the current rule 1.3 gives **1.Qh1**. Follow the [current island book walkthrough and diagrams](kqk-knight-follow-method-book.html#game), or [download its complete 14-move PGN](../examples/kqk-knight-follow-island-book.pgn).

## See the plan

First the queen and two board edges confine Black to a valid quarter cage. The queen then moves to knight distance from Black's king, if necessary by way of a rank or file next to it. In phase three, our queen follows Black's king at knight distance. If Black moves out of knight distance, the queen moves back to it; when no queen rule supplies a move, our king makes a waiting move. Following, together with the edge and corner moves, reaches the target cage, where Black is confined to two neighbouring edge squares. Our king then walks towards the support mating square, and the queen mates.

Phase 0 mates at once when Black's king is in a corner and the queen can move to the square diagonally next to it, guarded by our king; phase 1 builds the quarter cage; phase 2 brings the queen to knight distance; in phase 3, our queen follows Black's king at knight distance until the target cage; in phase 4, our king walks towards the support mating square and the queen mates.

| Build, then knight distance | Wait with the king | Reach the target cage |
| --- | --- | --- |
| ![Build, then knight distance](images/kqk-knight-follow/overview-1.svg) | ![Wait with the king](images/kqk-knight-follow/overview-2.svg) | ![Reach the target cage](images/kqk-knight-follow/overview-3.svg) |
| After reaching the a-file, the queen builds the cage, then moves to knight distance. | No queen rule supplied a move, so Ke1 waited outside the cage. Black has replied, and the queen can follow again. | After following, inversion and a return to knight distance, the queen reaches its cage lock square. King support and mate follow. |

The overview pictures are checkpoints after Black's reply (or at mate). Each walkthrough diagram is before White's decision: the orange arrow shows White's move, and the smaller blue arrow shows Black's following reply. These are successive moves. A mating diagram shows the result after White's move, with no reply arrow. A one-move entry case shows the position before the mating move. Pale shading marks the current cage. In a mating diagram the mated king's square is light orange instead. Once the queen reaches its cage lock square, soft red rings mark that square and the king support mating square. The diagram of a mating move has no target rings, whether it shows the position before or after the move.

These games illustrate the version recorded in their PGN headers. A quarter cage with the queen a knight's move from its corner or diagonally next to it is invalid; building and following use valid quarter cages. The overview checkpoints come from the complete game below.

One complete game shows edge-file preparation, construction, the move to knight distance, the king waiting move on move 4, following, inversion from the a-file on move 7 and the return to knight distance on move 8. The king then approaches the support mating square with two diagonal steps followed by three straight steps. Eight short entry cases show the corner mate of phase zero, a building move next to both kings, both outcomes of a 1.2 move, two examples of rule 2.2, the corner finish and a following move that enlarges the cage. The longest-defence game follows.

Read each move with its phase and rule label. The reason describes that move; the linked instruction document supplies the full priority order and all permitted choices. The Black replies are selected illustrations, not longest-defence claims. The longest defence is shown last.

## Game 1: Prepare, wait, follow, invert and mate

White king f1, queen g1; Black king d2. White to move.

[Download the complete annotated PGN](../examples/kqk-knight-follow-illustrated-complete.pgn)

This complete game takes 15 White moves in the main line.

### Game 1, move 1: Qa7

**Phase 1 - 1.2: Reach a king-free edge line.**

![KQK Knight Follow, game 1, move 1; White to move](images/kqk-knight-follow/kqk-knight-follow-illustrated-complete-01.svg)

No queen move builds a valid quarter cage. The queen g1 is neither in a corner nor on a king-free edge line, because our king shares the first rank. Move to the king-free a-file with Qa7. Qg8, Qh1 and Qh2+ are also permitted. After ...Kc3 there is still no cage.

Black replies **1... Kc3**.

### Game 1, move 2: Qa2

**Phase 1 - 1.1: Build a valid quarter cage.**

![KQK Knight Follow, game 1, move 2; White to move](images/kqk-knight-follow/kqk-knight-follow-illustrated-complete-02.svg)

Build with Qa2. The valid quarter cage has corner h8: files a-h and ranks 2-8, including the queen boundaries, contain 56 squares. Our king f1 stays outside below it. Qd7, Qe7 and Qf2 are also permitted.

Black replies **2... Kd4**.

### Game 1, move 3: Qc2

**Phase 2 - 2.1: Move to knight distance.**

![KQK Knight Follow, game 1, move 3; White to move](images/kqk-knight-follow/kqk-knight-follow-illustrated-complete-03.svg)

The queen a2 is not at knight distance from Black's king d4. Move it to knight distance with Qc2, keeping a valid cage with the same corner h8. Qb3 is also permitted. After ...Ke3, the queen is at knight distance, but cannot make a permitted following move.

Black replies **3... Ke3**.

### Game 1, move 4: Ke1

**Phase 3 - 3.5: King waiting move.**

![KQK Knight Follow, game 1, move 4; White to move](images/kqk-knight-follow/kqk-knight-follow-illustrated-complete-04.svg)

No queen rule supplies a move: no move to knight distance keeps a valid cage with the same corner h8. Play the king waiting move Ke1, outside the cage. Kg1 is also permitted. The queen stays on c2. After ...Kd4 it can follow again.

Black replies **4... Kd4**.

### Game 1, move 5: Qb3

**Phase 3 - 3.4: Follow.**

![KQK Knight Follow, game 1, move 5; White to move](images/kqk-knight-follow/kqk-knight-follow-illustrated-complete-05.svg)

Our queen c2 is at knight distance from Black's king d4. Follow with Qb3, keeping knight distance and a valid cage with corner h8. Black replies ...Kc5.

Black replies **5... Kc5**.

### Game 1, move 6: Qa4

**Phase 3 - 3.4: Follow.**

![KQK Knight Follow, game 1, move 6; White to move](images/kqk-knight-follow/kqk-knight-follow-illustrated-complete-06.svg)

Our queen b3 is at knight distance from Black's king c5. Follow with Qa4, keeping knight distance and a valid cage with corner h8. Black replies ...Kb6, leaving the queen at knight distance on the a-file.

Black replies **6... Kb6**.

### Game 1, move 7: Qc4

**Phase 3 - 3.3: Invert from edge file.**

![KQK Knight Follow, game 1, move 7; White to move](images/kqk-knight-follow/kqk-knight-follow-illustrated-complete-07.svg)

Invert from the edge file. Move the queen from a4 along its rank to c4, again at knight distance from Black's king b6. The valid cage changes corner from h8 to a8. An inversion may change the corner; a following move of 3.4 keeps it. Black replies ...Ka7.

Black replies **7... Ka7**.

### Game 1, move 8: Qc6

**Phase 3 - 3.4: Follow.**

![KQK Knight Follow, game 1, move 8; White to move](images/kqk-knight-follow/kqk-knight-follow-illustrated-complete-08.svg)

Black has moved out of knight distance. Follow with Qc6, back to knight distance, keeping a valid cage with corner a8. This does not yet make the target cage; Qb5 is also permitted and would make it at once. Black replies ...Kb8.

Black replies **8... Kb8**.

### Game 1, move 9: Qd7

**Phase 3 - 3.4: Follow.**

![KQK Knight Follow, game 1, move 9; White to move](images/kqk-knight-follow/kqk-knight-follow-illustrated-complete-09.svg)

Follow from c6 to d7 at knight distance from Black's king b8. The queen reaches its cage lock square d7, creating the target cage. Black is confined to a8 and b8. The support mating square is c6 and the mating square is b7.

Black replies **9... Ka8**.

### Game 1, move 10: Kd2

**Phase 4 - 4.1: Reach the support mating square.**

![KQK Knight Follow, game 1, move 10; White to move](images/kqk-knight-follow/kqk-knight-follow-illustrated-complete-10.svg)

Keep the queen on d7. Our king e1 shares neither rank nor file with the support mating square c6. Step diagonally towards it to d2, outside the cage. The red circles mark d7 and c6.

Black replies **10... Kb8**.

### Game 1, move 11: Kc3

**Phase 4 - 4.1: Reach the support mating square.**

![KQK Knight Follow, game 1, move 11; White to move](images/kqk-knight-follow/kqk-knight-follow-illustrated-complete-11.svg)

Still neither rank nor file is shared with c6. Step diagonally again, to c3.

Black replies **11... Ka8**.

### Game 1, move 12: Kc4

**Phase 4 - 4.1: Reach the support mating square.**

![KQK Knight Follow, game 1, move 12; White to move](images/kqk-knight-follow/kqk-knight-follow-illustrated-complete-12.svg)

Our king now shares the c-file with the support mating square c6, so the remaining approach is straight. Step along the file to c4.

Black replies **12... Kb8**.

### Game 1, move 13: Kc5

**Phase 4 - 4.1: Reach the support mating square.**

![KQK Knight Follow, game 1, move 13; White to move](images/kqk-knight-follow/kqk-knight-follow-illustrated-complete-13.svg)

Step straight along the shared c-file to c5, towards the fixed support mating square c6. The queen keeps Black confined to a8 and b8.

Black replies **13... Ka8**.

### Game 1, move 14: Kc6

**Phase 4 - 4.1: Reach the support mating square.**

![KQK Knight Follow, game 1, move 14; White to move](images/kqk-knight-follow/kqk-knight-follow-illustrated-complete-14.svg)

Take the third straight step to c6. Our king has reached the support mating square and guards b7. The complete approach was e1-d2-c3-c4-c5-c6: two diagonal steps, then three straight steps.

Black replies **14... Kb8**.

### Game 1, move 15: Qb7#

**Phase 4 - 4.2: Mate.**

![KQK Knight Follow, game 1, move 15; after checkmate](images/kqk-knight-follow/kqk-knight-follow-illustrated-complete-15.svg)

Move the queen from d7 to the mating square b7: Qb7 is checkmate under phase four's Mate rule. The final diagram omits both red circles so the mate is the focus.

**After White's move: checkmate.**

## Short entry cases

These cases explain entries that cannot all occur in the same ordinary game. Each diagram shows the first decision, or a later one where the case says so; the linked PGN contains the complete continuation to mate.

### 0.1: the corner mate comes first

White king c6, queen d7; Black king a8. White to move.

![0.1: the corner mate comes first; White to move](images/kqk-knight-follow/kqk-knight-follow-illustrated-corner-mate-01.svg)

The target cage is already on the board: the queen stands on d7, a queen cage lock square of a8. Phase zero is still checked first, and its entry condition holds: Black's king is in a corner, our king guards b7, the square diagonally next to that corner, and the queen can move there. 0.1 plays Qb7: checkmate. Phase zero is checked at the start only; when the same position arises later in a game, phase four's 4.2 plays the same move.

**Complete line:** 1. Qb7# 1-0

[Annotated PGN](../examples/kqk-knight-follow-illustrated-corner-mate.pgn)

### 1.1: a building square next to both kings

White king c6, queen d2; Black king c8. White to move.

![1.1: a building square next to both kings; White to move](images/kqk-knight-follow/kqk-knight-follow-illustrated-guarded-build-01.svg)

There is no quarter cage: our king c6 stands inside the block between the queen d2 and the corner a8. Build one with Qd7+. Black's king c8 attacks d7, but our king c6 guards it, so 1.1 permits the move; it is the only move 1.1 permits here. Qd7+ makes a valid quarter cage with corner a8: files a to d and ranks 7 and 8, with our king outside on the sixth rank. Black's only reply is Kb8. d7 is a queen cage lock square of a8, so the target cage is then present: phases two and three are skipped and phase four follows.

**Complete line:** 1. Qd7+ Kb8 2. Qb7# 1-0

[Annotated PGN](../examples/kqk-knight-follow-illustrated-guarded-build.pgn)

### 1.2: Black's reply completes the cage

White king b1, queen d7; Black king c3. White to move.

![1.2: Black's reply completes the cage; White to move](images/kqk-knight-follow/kqk-knight-follow-illustrated-edge-line-cage-01.svg)

There is no quarter cage: our king b1 is inside the block between the queen and the corner a1. No queen move builds a valid one. The queen is on no edge line, so it moves to a king-free one: Qh3+; Qa4, Qa7, Qc8+, Qd8, Qe8 and Qh7 are also permitted. After 1... Kb4 there is a valid quarter cage with corner a8: proceed to phase two. After 1... Kd2 there would be none, and 1.1 would follow.

**Complete line:** 1. Qh3+ Kb4 2. Qd3 Ka5 3. Qb3 Ka6 4. Qb4 Ka7 5. Qb5 Ka8 6. Kc2 Ka7 7. Kc3 Ka8 8. Kc4 Ka7 9. Kc5 Ka8 10. Kc6 Ka7 11. Qb7# 1-0

[Annotated PGN](../examples/kqk-knight-follow-illustrated-edge-line-cage.pgn)

### 1.2: Black's reply leaves no cage

White king b1, queen d7; Black king c3. White to move. The diagram shows the position after 1. Qh3+ Kd2.

![1.2: Black's reply leaves no cage; White to move](images/kqk-knight-follow/kqk-knight-follow-illustrated-edge-line-no-cage-02.svg)

Black's reply left no valid quarter cage: our king b1 still stands inside the block between the queen h3 and the corner a1. So 1.2 continues with 1.1. Qc8 builds a valid quarter cage with corner h1: files c to h and all eight ranks, with Black's king inside and our king outside on the b-file. c8 is not attacked by Black's king. It is the only move 1.1 permits here. After Black's reply, proceed to phase two.

**Complete line:** 1. Qh3+ Kd2 2. Qc8 Ke1 3. Qc2 Kf1 4. Qd2 Kg1 5. Qe2 Kh1 6. Kc2 Kg1 7. Kd3 Kh1 8. Ke3 Kg1 9. Kf3 Kh1 10. Qg2# 1-0

[Annotated PGN](../examples/kqk-knight-follow-illustrated-edge-line-no-cage.pgn)

### 2.2: a rank or file next to Black's king

White king a1, queen d1; Black king g7. White to move.

![2.2: a rank or file next to Black's king; White to move](images/kqk-knight-follow/kqk-knight-follow-illustrated-adjacent-line-01.svg)

There is a valid quarter cage with corner h8: phase one is skipped. The queen d1 is not at knight distance from Black's king g7 and cannot move to it, so 2.1 supplies no move. 2.2: move the queen to a rank or file next to that of Black's king. Qf3 reaches the f-file, next to Black's g-file, and keeps a valid quarter cage with corner h8. Qf1, also on the f-file, and Qd6, on the rank next to Black's seventh, are permitted too. f3 is not attacked by Black's king.

**Complete line:** 1. Qf3 Kh8 2. Qg4 Kh7 3. Qg5 Kh8 4. Kb2 Kh7 5. Kc3 Kh8 6. Kd4 Kh7 7. Ke5 Kh8 8. Kf6 Kh7 9. Qg7# 1-0

[Annotated PGN](../examples/kqk-knight-follow-illustrated-adjacent-line.pgn)

### 2.2: along the neighbouring file

White king a1, queen g1; Black king h8. White to move.

![2.2: along the neighbouring file; White to move](images/kqk-knight-follow/kqk-knight-follow-illustrated-along-neighbouring-file-01.svg)

Rule 2.1 supplies no move. Rule 2.2 can use an eligible square anywhere on the neighbouring rank or file. From g1, Qg5 and Qg2 both stay on the g-file next to Black's h-file. Qa7 uses the neighbouring seventh rank. All three keep a valid quarter cage with corner h8 and land outside the black king's attack.

**Complete line:** 1. Qg5 Kh7 2. Kb2 Kh8 3. Kc3 Kh7 4. Kd4 Kh8 5. Ke5 Kh7 6. Kf6 Kh8 7. Qg7# 1-0

[Annotated PGN](../examples/kqk-knight-follow-illustrated-along-neighbouring-file.pgn)

### 3.1: the corner finish where knight distance would stalemate

White king e4, queen e3; Black king g2. White to move. The diagram shows the position after 1. Qf4 Kh1.

![3.1: the corner finish where knight distance would stalemate; White to move](images/kqk-knight-follow/kqk-knight-follow-illustrated-corner-finish-02.svg)

Black's king is in the corner h1. The two squares at knight distance from it, f2 and g3, are a knight's move from the corner. A queen there would leave Black without a legal move: stalemate. Such a block is not a valid quarter cage, so no following move goes there. 3.1 is checked first and gives the move: the queen goes to a queen cage lock square of h1. From f4 it can reach g4. This creates the target cage; Black's only reply is Kh2. After it, continue with 4.1.

**Complete line:** 1. Qf4 Kh1 2. Qg4 Kh2 3. Kf3 Kh1 4. Qg2# 1-0

[Annotated PGN](../examples/kqk-knight-follow-illustrated-corner-finish.pgn)

### 3.4: a following move can enlarge the cage

White king e8, queen c4; Black king b6. White to move.

![3.4: a following move can enlarge the cage; White to move](images/kqk-knight-follow/kqk-knight-follow-illustrated-follow-enlarges-01.svg)

There is a valid quarter cage with corner a8, and the queen c4 is at knight distance from Black's king b6: phases one and two are skipped. 3.4 still supplies a move: d5 is another square at knight distance, and Qd5 keeps a valid quarter cage with corner a8. The cage grows from 15 squares (files a to c, ranks 4 to 8) to 16 (files a to d, ranks 5 to 8). The rule does not compare cage sizes. Black replies ...Ka7; Ka6 and Kc7 are also legal.

**Complete line:** 1. Qd5 Ka7 2. Qb5 Ka8 3. Kd7 Ka7 4. Kc6 Ka8 5. Qb7# 1-0

[Annotated PGN](../examples/kqk-knight-follow-illustrated-follow-enlarges.pgn)

## The longest defence: 31 White moves

White king a1, queen h3; Black king c2. White to move.

![The longest defence: 31 White moves; White to move](images/kqk-knight-follow/kqk-knight-follow-illustrated-longest-01.svg)

Our king a1 stands inside the block between the queen h3 and the corner a1, so there is no quarter cage, and no queen move builds a valid one. The queen already stands on a king-free edge line, the h-file, so it moves to a free corner not attacked by Black's king: Qh1; Qh8 is also permitted. From here on, this game takes at every turn the permitted White move and the Black reply that make the game longest. Where two choices both keep this length, the game plays one of them. It ends on move 31, the longest game the method permits.

**Copyable PGN, including the starting position:**

The rule for each White move is a comment in curly braces. Copy the complete block, including the headers, into your chess program.

```pgn
[Event "KQK Knight Follow - longest defence"]
[Site "?"]
[Date "2026.11.23"]
[Round "?"]
[White "KQK Knight Follow method"]
[Black "Longest defence"]
[Result "1-0"]
[FEN "8/8/8/8/8/7Q/2k5/K7 w - - 0 1"]
[SetUp "1"]

1. Qh1 { 1.3 } 1... Kd3 2. Qg2 { 1.1 } 2... Ke3 3. Kb1 { 3.5 } 3... Kf4 4. Qh3 { 3.4 }
4... Ke5 5. Qf3 { 3.4 } 5... Kd4 6. Qe2 { 3.4 } 6... Kc3 7. Ka1 { 3.5 } 7... Kd4 8. Qf3
{ 3.4 } 8... Ke5 9. Qg4 { 3.4 } 9... Kf6 10. Qh5 { 3.4 } 10... Ke7 11. Qf5 { 3.4 }
11... Kd6 12. Qe4 { 3.4 } 12... Kc5 13. Qd3 { 3.4 } 13... Kb4 14. Qc2 { 3.4 } 14... Ka3
15. Kb1 { 3.5 } 15... Kb4 16. Qd3 { 3.4 } 16... Kc5 17. Qe4 { 3.4 } 17... Kd6 18. Qf5
{ 3.4 } 18... Ke7 19. Qg6 { 3.4 } 19... Kd8 20. Qe6 { 3.4 } 20... Kc7 21. Qd5 { 3.4 }
21... Kb6 22. Qc4 { 3.4 } 22... Ka5 23. Qb3 { 3.4 } 23... Ka6 24. Qb4 { 3.4 } 24... Ka7
25. Qb5 { 3.4 } 25... Ka8 26. Kc2 { 4.1 } 26... Ka7 27. Kc3 { 4.1 } 27... Ka8 28. Kc4
{ 4.1 } 28... Ka7 29. Kc5 { 4.1 } 29... Ka8 30. Kc6 { 4.1 } 30... Ka7 31. Qb7# { 4.2 }
1-0
```

[Fully annotated PGN](../examples/kqk-knight-follow-illustrated-longest.pgn)


## Scope and sources

These are selected legal examples. Rule coverage is not a proof of correctness over all starts. They use White to move with a zero half-move clock. The complete PGNs are checked against the current stateful controllers and an independent chess library.

Each annotated PGN records its original source commit and runtime identity. The diagrams and captions are generated from the PGNs by [the guide builder](../../../tools/build_illustrated_guides.py). See [reproduction and artwork credits](README.md).
