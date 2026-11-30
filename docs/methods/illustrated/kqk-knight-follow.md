# KQK Knight Follow: an illustrated companion

Build a cage. Follow at knight distance. Finish.

[Printable PDF](../../../output/pdf/kqk-knight-follow-illustrated.pdf) | [Exact playing instructions](../kqk-knight-follow-method.md)

Development companion. These examples explain the existing instructions and add no playing rule.

## See the plan

First the queen and two board edges confine Black to a valid quarter cage. The queen then moves to knight distance from Black's king, if necessary by way of a rank or file next to it. In phase three, our queen follows Black's king at knight distance. If Black moves out of knight distance, the queen moves back to it; when no queen rule supplies a move, the queen stays in place and our king moves to a square outside the cage. Following, together with the edge and corner moves, reaches the target cage, where Black is confined to two neighbouring edge squares. Our king then walks towards the support mating square, and the queen mates.

Phase 0 mates at once when Black's king is in a corner and the queen can move to the square diagonally next to it, guarded by our king; phase 1 builds the quarter cage; phase 2 brings the queen to knight distance; in phase 3, our queen follows Black's king at knight distance until the target cage; in phase 4, our king walks towards the support mating square and the queen mates.

| Build, then knight distance | Keep the queen in place | Reach the target cage |
| --- | --- | --- |
| ![Build, then knight distance](images/kqk-knight-follow/overview-1.svg) | ![Keep the queen in place](images/kqk-knight-follow/overview-2.svg) | ![Reach the target cage](images/kqk-knight-follow/overview-3.svg) |
| After going to the corner h1, the queen builds the cage, then moves to knight distance. | No queen rule supplied a move, so the queen stayed on e3 and Kf2 moved outside the cage. Black has replied, and the queen can follow again. | After following, inversion from the first rank and a return to knight distance, the queen reaches its cage lock square. King support and mate follow. |

The overview pictures are checkpoints after Black's reply (or at mate). Each walkthrough diagram is before White's decision: the orange arrow shows White's move, and the smaller blue arrow shows Black's following reply. These are successive moves. A mating diagram shows the result after White's move, with no reply arrow. A one-move entry case shows the position before the mating move. Pale shading marks the current cage. In a mating diagram the mated king's square is light orange instead. Once the queen reaches its cage lock square, soft red rings mark that square and the king support mating square. The diagram of a mating move has no target rings, whether it shows the position before or after the move.

These games illustrate the version recorded in their PGN headers. A quarter cage with the queen a knight's move from its corner or diagonally next to it is invalid; building and following use valid quarter cages. The overview checkpoints come from the complete game below.

One complete game shows the corner move of 1.3, construction, the move to knight distance, following, inversion from the first rank on move 5, the king move of 3.5 on move 6 and the return to knight distance on move 8. The king then approaches the support mating square with one diagonal step followed by two straight steps. The short entry cases show the corner mate of phase zero, a building move next to both kings, mate on the edge and both continuations after a reply to 1.2, the corner move of 1.4, two examples of rule 2.2, the corner finish, an inversion from an edge file, a following move that enlarges the cage and the walk around the queen of 4.3. The longest-defence game follows.

Read each move with its phase and rule label. The reason describes that move; the linked instruction document supplies the full priority order and all permitted choices. The Black replies are selected illustrations, not longest-defence claims. The longest defence is shown last.

## Game 1: Go to a corner, build, follow, invert and mate

White king f1, queen g1; Black king d2. White to move.

[Download the complete annotated PGN](../examples/kqk-knight-follow-illustrated-complete.pgn)

This complete game takes 12 White moves in the main line.

### Game 1, move 1: Qh1

**Phase 1 - 1.3: Go to a corner.**

![KQK Knight Follow, game 1, move 1; White to move](images/kqk-knight-follow/kqk-knight-follow-illustrated-complete-01.svg)

No queen move builds a valid quarter cage. The queen g1 is on the edge, so 1.2 does not apply, and it is not in a corner: move it to a free corner not attacked by Black's king. Our king f1 blocks the way to a1, so Qh1 is the only such move. After ...Kd3 there is still no cage.

Black replies **1... Kd3**.

### Game 1, move 2: Qh2

**Phase 1 - 1.1: Build a valid quarter cage.**

![KQK Knight Follow, game 1, move 2; White to move](images/kqk-knight-follow/kqk-knight-follow-illustrated-complete-02.svg)

Build with Qh2. The valid quarter cage has corner a8: files a-h and ranks 2-8, including the queen boundaries, contain 56 squares. Our king f1 stays outside below it. Qg2 is also permitted.

Black replies **2... Ke4**.

### Game 1, move 3: Qf2

**Phase 2 - 2.1: Move to knight distance.**

![KQK Knight Follow, game 1, move 3; White to move](images/kqk-knight-follow/kqk-knight-follow-illustrated-complete-03.svg)

The queen h2 is not at knight distance from Black's king e4. Move it to knight distance with Qf2, keeping a valid cage with the same corner a8. Qg3 is also permitted. After ...Kd3 the queen is still at knight distance.

Black replies **3... Kd3**.

### Game 1, move 4: Qe1

**Phase 3 - 3.4: Follow.**

![KQK Knight Follow, game 1, move 4; White to move](images/kqk-knight-follow/kqk-knight-follow-illustrated-complete-04.svg)

Our queen f2 is at knight distance from Black's king d3. Follow with Qe1, keeping knight distance and a valid cage with corner a8. Black replies ...Kc2, leaving the queen at knight distance on the first rank.

Black replies **4... Kc2**.

### Game 1, move 5: Qe3

**Phase 3 - 3.2: Invert from edge rank.**

![KQK Knight Follow, game 1, move 5; White to move](images/kqk-knight-follow/kqk-knight-follow-illustrated-complete-05.svg)

Invert from the edge rank. Move the queen from e1 along its file to e3, again at knight distance from Black's king c2. The valid cage changes corner from a8 to a1. An inversion crosses Black’s line and changes the cage corner. A Follow move under 3.4 keeps the corner. Black replies ...Kd1.

Black replies **5... Kd1**.

### Game 1, move 6: Kf2

**Phase 3 - 3.5: Keep the queen in place.**

![KQK Knight Follow, game 1, move 6; White to move](images/kqk-knight-follow/kqk-knight-follow-illustrated-complete-06.svg)

No queen rule supplies a move: no move to knight distance keeps a valid cage with the same corner a1. Keep the queen in place and move our king to a square outside the cage: Kf2. Kg1 and Kg2 are also permitted. The queen stays on e3. After ...Kc2 it can follow again.

Black replies **6... Kc2**.

### Game 1, move 7: Qd4

**Phase 3 - 3.4: Follow.**

![KQK Knight Follow, game 1, move 7; White to move](images/kqk-knight-follow/kqk-knight-follow-illustrated-complete-07.svg)

Our queen e3 is at knight distance from Black's king c2. Follow with Qd4, keeping knight distance and a valid cage with corner a1. Black replies ...Kb1, out of knight distance.

Black replies **7... Kb1**.

### Game 1, move 8: Qd2

**Phase 3 - 3.4: Follow.**

![KQK Knight Follow, game 1, move 8; White to move](images/kqk-knight-follow/kqk-knight-follow-illustrated-complete-08.svg)

Black has moved out of knight distance. Follow with Qd2, back to knight distance, keeping a valid cage with corner a1. The queen reaches its cage lock square d2, creating the target cage. Black is confined to a1 and b1. The support mating square is c3 and the mating square is b2. Qc3 is also permitted and would not make the target cage.

Black replies **8... Ka1**.

### Game 1, move 9: Ke3

**Phase 4 - 4.4: Approach diagonally.**

![KQK Knight Follow, game 1, move 9; White to move](images/kqk-knight-follow/kqk-knight-follow-illustrated-complete-09.svg)

Keep the queen on d2. Our king f2 is not on the support mating square c3 and shares neither rank nor file with it. It is not on the edge of the board, so 4.3 does not apply. Step diagonally towards c3, to e3. The red circles mark d2 and c3.

Black replies **9... Kb1**.

### Game 1, move 10: Kd3

**Phase 4 - 4.2: Approach along a rank or file.**

![KQK Knight Follow, game 1, move 10; White to move](images/kqk-knight-follow/kqk-knight-follow-illustrated-complete-10.svg)

Our king now shares the third rank with the support mating square c3. Step along that rank to d3. The queen keeps Black confined to a1 and b1.

Black replies **10... Ka1**.

### Game 1, move 11: Kc3

**Phase 4 - 4.2: Approach along a rank or file.**

![KQK Knight Follow, game 1, move 11; White to move](images/kqk-knight-follow/kqk-knight-follow-illustrated-complete-11.svg)

Take the second straight step to c3. Our king has reached the support mating square and guards b2. The complete approach was f2-e3-d3-c3: one diagonal step, then two straight steps.

Black replies **11... Kb1**.

### Game 1, move 12: Qb2#

**Phase 4 - 4.1: Mate.**

![KQK Knight Follow, game 1, move 12; after checkmate](images/kqk-knight-follow/kqk-knight-follow-illustrated-complete-12.svg)

Our king is on the support mating square. Move the queen from d2 to the mating square b2: Qb2 is checkmate. The final diagram omits both red circles so the mate is the focus.

**After White's move: checkmate.**

## Short entry cases

These cases explain entries that cannot all occur in the same ordinary game. Each diagram shows the first decision, or a later one where the case says so; the linked PGN contains the complete continuation to mate.

### 0.1: the corner mate comes first

White king c6, queen d7; Black king a8. White to move.

![0.1: the corner mate comes first; White to move](images/kqk-knight-follow/kqk-knight-follow-illustrated-corner-mate-01.svg)

The target cage is already on the board: the queen stands on d7, a queen cage lock square of a8. Phase zero is still checked first, and its entry condition holds: Black's king is in a corner, our king guards b7, the square diagonally next to that corner, and the queen can move there. 0.1 plays Qb7: checkmate. On this particular board our king already occupies c6, the support mating square. Reaching this board in phase four gives Qb7# under 4.1.

**Complete line:** 1. Qb7# 1-0

[Annotated PGN](../examples/kqk-knight-follow-illustrated-corner-mate.pgn)

### 1.2: the edge move gives mate

White king c2, queen d2; Black king a3. White to move.

![1.2: the edge move gives mate; White to move](images/kqk-knight-follow/kqk-knight-follow-illustrated-edge-mate-01.svg)

The queen reaches the a-file and gives check. Our king covers b2 and b3, and the queen covers b4. Black has no escape.

**Complete line:** 1. Qa5# 1-0

[Annotated PGN](../examples/kqk-knight-follow-illustrated-edge-mate.pgn)

### 1.1: a building square next to both kings

White king c6, queen d2; Black king c8. White to move.

![1.1: a building square next to both kings; White to move](images/kqk-knight-follow/kqk-knight-follow-illustrated-guarded-build-01.svg)

There is no quarter cage: our king c6 stands inside the block between the queen d2 and the corner a8. Build one with Qd7+. Black's king c8 attacks d7, but our king c6 guards it, so 1.1 permits the move; it is the only move 1.1 permits here. Qd7+ makes a valid quarter cage with corner a8: files a to d and ranks 7 and 8, with our king outside on the sixth rank. Black's only reply is Kb8. d7 is a queen cage lock square of a8, so the target cage is then present: phases two and three are skipped and phase four follows.

**Complete line:** 1. Qd7+ Kb8 2. Qb7# 1-0

[Annotated PGN](../examples/kqk-knight-follow-illustrated-guarded-build.pgn)

### 1.2: Black's reply completes the cage

White king b1, queen d7; Black king c3. White to move.

![1.2: Black's reply completes the cage; White to move](images/kqk-knight-follow/kqk-knight-follow-illustrated-edge-line-cage-01.svg)

No quarter cage: our king b1 is in the block between the queen and corner a1. No queen move builds one. The queen is off the edge: move it to an edge square Black's king does not attack. Qh3+; Qa4, Qa7, Qc8+, Qd1, Qd8, Qe8 and Qh7 are also permitted. After 1... Kb4 there is a valid quarter cage with corner a8: proceed to phase two. After 1... Kd2 there would be none, and 1.1 would follow.

**Complete line:** 1. Qh3+ Kb4 2. Qd3 Ka5 3. Qb3 Ka6 4. Qb4 Ka7 5. Qb5 Ka8 6. Kc2 Ka7 7. Kc3 Ka8 8. Kc4 Ka7 9. Kc5 Ka8 10. Kc6 Ka7 11. Qb7# 1-0

[Annotated PGN](../examples/kqk-knight-follow-illustrated-edge-line-cage.pgn)

### 1.2: Black's reply leaves no cage

White king b1, queen d7; Black king c3. White to move. The diagram shows the position after 1. Qh3+ Kd2.

![1.2: Black's reply leaves no cage; White to move](images/kqk-knight-follow/kqk-knight-follow-illustrated-edge-line-no-cage-02.svg)

Black's reply left no valid quarter cage: our king b1 still stands inside the block between the queen h3 and the corner a1. So 1.2 continues with 1.1. Qc8 builds a valid quarter cage with corner h1: files c to h and all eight ranks, with Black's king inside and our king outside on the b-file. c8 is not attacked by Black's king. It is the only move 1.1 permits here. After Black's reply, proceed to phase two.

**Complete line:** 1. Qh3+ Kd2 2. Qc8 Ke1 3. Qc2 Kf1 4. Qd2 Kg1 5. Qe2 Kh1 6. Kc2 Kg1 7. Kd3 Kh1 8. Ke3 Kg1 9. Kf3 Kh1 10. Qg2# 1-0

[Annotated PGN](../examples/kqk-knight-follow-illustrated-edge-line-no-cage.pgn)

### 1.4: the queen already stands in a corner

White king c3, queen a1; Black king e2. White to move.

![1.4: the queen already stands in a corner; White to move](images/kqk-knight-follow/kqk-knight-follow-illustrated-another-corner-01.svg)

There is no quarter cage: with the queen in the corner a1, the only block that contains Black's king is the whole board, and our king c3 is inside it too. No queen move builds a valid one. The queen is on the edge and already in a corner, so it moves to another free corner not attacked by Black's king: Qa8. Qh1 is also permitted. Continue with 1.1 after Black's reply.

**Complete line:** 1. Qa8 Kd1 2. Qa2 Kc1 3. Qe2 Kb1 4. Qd2 Ka1 5. Qb2# 1-0

[Annotated PGN](../examples/kqk-knight-follow-illustrated-another-corner.pgn)

### 2.2: a rank or file next to Black's king

White king a1, queen d1; Black king g7. White to move.

![2.2: a rank or file next to Black's king; White to move](images/kqk-knight-follow/kqk-knight-follow-illustrated-adjacent-line-01.svg)

There is a valid quarter cage with corner h8: phase one is skipped. The queen d1 is not at knight distance from Black's king g7 and cannot move to it, so 2.1 supplies no move. 2.2: move the queen to a rank or file next to that of Black's king. Qf3 reaches the f-file, next to Black's g-file, and keeps a valid quarter cage with corner h8. Qf1, also on the f-file, and Qd6, on the rank next to Black's seventh, are permitted too. f3 is not attacked by Black's king.

**Complete line:** 1. Qf3 Kh8 2. Qg4 Kh7 3. Qg5 Kh8 4. Kb2 Kh7 5. Kc3 Kh8 6. Kd4 Kh7 7. Ke5 Kh8 8. Kf6 Kh7 9. Qg7# 1-0

[Annotated PGN](../examples/kqk-knight-follow-illustrated-adjacent-line.pgn)

### 2.2: along the neighbouring file

White king a1, queen g1; Black king h8. White to move.

![2.2: along the neighbouring file; White to move](images/kqk-knight-follow/kqk-knight-follow-illustrated-along-neighbouring-file-01.svg)

Rule 2.1 supplies no move. Rule 2.2 can use an eligible square anywhere on the neighbouring rank or file. Qg2, Qg3, Qg4 and Qg5 stay on the g-file. Qa7 uses the seventh rank. All five preserve a valid cage at h8. Qg5 builds the target cage.

**Complete line:** 1. Qg5 Kh7 2. Kb2 Kh8 3. Kc3 Kh7 4. Kd4 Kh8 5. Ke5 Kh7 6. Kf6 Kh8 7. Qg7# 1-0

[Annotated PGN](../examples/kqk-knight-follow-illustrated-along-neighbouring-file.pgn)

### 3.1: the corner finish where knight distance would stalemate

White king e4, queen e3; Black king g2. White to move. The diagram shows the position after 1. Qf4 Kh1.

![3.1: the corner finish where knight distance would stalemate; White to move](images/kqk-knight-follow/kqk-knight-follow-illustrated-corner-finish-02.svg)

Black's king is in the corner h1. The two squares at knight distance from it, f2 and g3, are a knight's move from the corner. A queen there would leave Black without a legal move: stalemate. Neither square gives the valid cage required by 3.4. Rule 3.1 takes the queen to a lock square of h1. From f4 it can reach g4. This creates the target cage; Black's only reply is Kh2. After it, continue with 4.1.

**Complete line:** 1. Qf4 Kh1 2. Qg4 Kh2 3. Kf3 Kh1 4. Qg2# 1-0

[Annotated PGN](../examples/kqk-knight-follow-illustrated-corner-finish.pgn)

### 3.3: invert from an edge file

White king d3, queen a4; Black king b6. White to move.

![3.3: invert from an edge file; White to move](images/kqk-knight-follow/kqk-knight-follow-illustrated-edge-file-01.svg)

Phases one and two are skipped: there is a valid quarter cage with corner h8, and the queen is already at knight distance. The queen stands on an edge file with Black's king at knight distance: invert. Qc4 moves along the queen's rank to knight distance and shrinks the cage by changing its corner to a8.

**Complete line:** 1. Qc4 Ka7 2. Qb5 Ka8 3. Kc4 Ka7 4. Kc5 Ka8 5. Kc6 Ka7 6. Qb7# 1-0

[Annotated PGN](../examples/kqk-knight-follow-illustrated-edge-file.pgn)

### 3.4: a following move can enlarge the cage

White king e8, queen c4; Black king b6. White to move.

![3.4: a following move can enlarge the cage; White to move](images/kqk-knight-follow/kqk-knight-follow-illustrated-follow-enlarges-01.svg)

There is a valid quarter cage with corner a8, and the queen c4 is at knight distance from Black's king b6: phases one and two are skipped. 3.4 still supplies a move: d5 is another square at knight distance, and Qd5 keeps a valid quarter cage with corner a8. The cage grows from 15 squares (files a to c, ranks 4 to 8) to 16 (files a to d, ranks 5 to 8). The rule does not compare cage sizes. Black replies ...Ka7; Ka6 and Kc7 are also legal.

**Complete line:** 1. Qd5 Ka7 2. Qb5 Ka8 3. Kd7 Ka7 4. Kc6 Ka8 5. Qb7# 1-0

[Annotated PGN](../examples/kqk-knight-follow-illustrated-follow-enlarges.pgn)

### 4.3: walk around the queen

White king e8, queen d7; Black king a8. White to move.

![4.3: walk around the queen; White to move](images/kqk-knight-follow/kqk-knight-follow-illustrated-king-detour-01.svg)

The target cage is ready and the support mating square is c6. Our king e8 shares neither rank nor file with c6. It is on the edge of the board and diagonally next to our queen d7, so it walks around the queen: one square straight off the edge, to e7.

**Complete line:** 1. Ke7 Kb8 2. Kd6 Ka8 3. Kc6 Kb8 4. Qb7# 1-0

[Annotated PGN](../examples/kqk-knight-follow-illustrated-king-detour.pgn)

## Positions to compare

**An edge move can mate.** With Kc2/Qd2 against Ka3, 1.Qa5# is one of the edge moves allowed by 1.2.

**Black’s reply establishes knight distance.** With Ka1/Qb1 against Kg4, 1.Qd3 under 2.2 puts the queen on the rank next to Black. After 1...Kf4 the queen is at knight distance. Phase three begins with 2.Qe2 under 3.4.

**Two Follow moves, two continuations.** With Kd3/Qa4 against Kb6, play 1.Qc4 Ka7. Under 3.4, 2.Qb5 builds the target cage and play continues at 4.1 after Black replies. Choosing 2.Qc6 keeps play in phase three. After 2...Kb8 play 3.Qd7.

**Same pieces, different phase.** With Kc3/Qg3 against Ka2, 1.Qb8 Ka1 leads to 2.2. Its five moves are Qb4, Qb5, Qb6, Qb7 and Qh2. Set up Kc3/Qb8 against Ka1 as a fresh start and 0.1 instead plays Qb2#. Compare Kc6/Qc1 against Ka8: our king guards b7 but the queen cannot reach it, so phase zero is skipped.

**Preparing a cage in three moves.** In the interior-queen game, with Kd4/Qb6 against Kc2, 1.Qd8 Kc1 2.Qa8 Kc2 3.Qa3 uses 1.2, 1.3 and 1.1 in succession.

### More annotated games

- [diagonal approach, then two straight king steps](../examples/kqk-knight-follow-illustrated-diagonal-straight.pgn)
- [3.4 restore knight distance and continue phase three](../examples/kqk-knight-follow-illustrated-edge-file-follow.pgn)
- [3.2 invert from an edge rank](../examples/kqk-knight-follow-illustrated-edge-rank.pgn)
- [build, move to knight distance and follow to the target cage](../examples/kqk-knight-follow-illustrated-follow.pgn)
- [an interior queen, a waiting move and the corner finish](../examples/kqk-knight-follow-illustrated-interior.pgn)
- [Black’s reply establishes knight distance](../examples/kqk-knight-follow-illustrated-reply-knight-distance.pgn)
- [2.1 two moves reach knight distance](../examples/kqk-knight-follow-illustrated-two-squares.pgn)

## The longest defence: 31 White moves

White king a1, queen h3; Black king c2. White to move.

![The longest defence: 31 White moves; White to move](images/kqk-knight-follow/kqk-knight-follow-illustrated-longest-01.svg)

Our king a1 stands inside the block between the queen h3 and the corner a1, so there is no quarter cage, and no queen move builds a valid one. The queen is on the edge, on the h-file, but not in a corner, so it moves to a free corner not attacked by Black's king: Qh1; Qh8 is also permitted. From here on, this game takes at every turn the permitted White move and the Black reply that make the game longest. Where two choices both keep this length, the game plays one of them. It ends on move 31, the longest game the method permits.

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
25. Qb5 { 3.4 } 25... Ka8 26. Kc2 { 4.4 } 26... Ka7 27. Kc3 { 4.2 } 27... Ka8 28. Kc4
{ 4.2 } 28... Ka7 29. Kc5 { 4.2 } 29... Ka8 30. Kc6 { 4.2 } 30... Ka7 31. Qb7# { 4.1 }
1-0
```

[Fully annotated PGN](../examples/kqk-knight-follow-illustrated-longest.pgn)


## Scope and sources

These are selected legal examples. Rule coverage is not a proof of correctness over all starts. They use White to move with a zero half-move clock. The complete PGNs are checked against the current stateful controllers and an independent chess library.

Each annotated PGN records its original source commit and runtime identity. The diagrams and captions are generated from the PGNs by [the guide builder](../../../tools/build_illustrated_guides.py). See [reproduction and artwork credits](README.md).
