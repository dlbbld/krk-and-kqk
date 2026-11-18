# KQK Knight Follow: an illustrated companion

Build a cage. Follow at knight distance. Finish.

[Printable PDF](../../../output/pdf/kqk-knight-follow-illustrated.pdf) | [Exact playing instructions](../kqk-knight-follow-method.md)

Development companion. These examples explain the existing instructions and add no playing rule.

## See the plan

First the queen and two board edges confine Black to a valid quarter cage. One queen move then makes that cage as small as possible, if it can be made smaller. In phase three, our queen follows Black's king at knight distance. If Black moves out of knight distance, the queen restores it; when no queen rule supplies a move, our king makes a waiting move. Following, together with the edge and corner moves, reaches the target cage, where Black is confined to two neighbouring edge squares. Our king then walks towards the support mating square, and the queen mates.

Phase 1 builds the quarter cage; phase 2 shrinks it once, if it can be made smaller; in phase 3, our queen follows Black's king at knight distance until the target cage; in phase 4, our king walks towards the support mating square and the queen mates.

| Build and shrink | Follow to the other edge | Reach the target cage |
| --- | --- | --- |
| ![Build and shrink](images/kqk-knight-follow/overview-1.svg) | ![Follow to the other edge](images/kqk-knight-follow/overview-2.svg) | ![Reach the target cage](images/kqk-knight-follow/overview-3.svg) |
| After reaching the a-file, the queen builds the cage, then shrinks it. | After the a-file inversion, the queen follows to h6. The h-file inversion comes next. | After the second inversion and another follow, the queen reaches its cage lock square. King support and mate follow. |

The overview pictures are checkpoints after Black's reply (or at mate). Each walkthrough diagram is before White's decision: the orange arrow shows White's move, and the smaller blue arrow shows Black's following reply. These are successive moves. A mating diagram shows the result after White's move, with no reply arrow. A one-move entry case shows the position before the mating move. Pale shading marks the current cage. In a mating diagram the mated king's square is light orange instead. Once the queen reaches its cage lock square, deep-red rings mark that square and the king support mating square. Mating diagrams have no target rings.

These games use the adopted Knight Follow method. A quarter cage with the queen a knight's move from its corner is invalid; building, shrinking and following use valid quarter cages. An existing target cage does not bypass phase two: shrink it first if it can be made smaller. The overview checkpoints come from the complete game below.

One complete game shows edge-file preparation, construction, shrinking, repeated following and two inversions: from the a-file on move 4 and from the h-file on move 8. The king then approaches the support mating square diagonally before taking two straight steps. No permitted game combines an edge-rank and an edge-file inversion; the short examples show the rank counterpart, restoring knight distance, king waiting and other situations.

Read each move with its phase and rule label. The reason describes that move; the linked instruction document supplies the full priority order and all permitted choices. The Black replies are selected illustrations, not longest-defence claims. The longest defence is shown last.

## Game 1: Prepare, follow, invert twice and mate

White king b1, queen d7; Black king c3. White to move.

[Download the complete annotated PGN](../examples/kqk-knight-follow-illustrated-complete.pgn)

This complete game takes 16 White moves in the main line.

### Game 1, move 1: Qa7

**Phase 1 - 1.2: Reach a king-free edge line.**

![KQK Knight Follow, game 1, move 1; White to move](images/kqk-knight-follow/kqk-knight-follow-illustrated-complete-01.svg)

No queen move builds a valid quarter cage. A fence on rank 2 would separate the kings, but Qd2 is attacked by Black's king c3 and is not guarded by ours. Go to the king-free a-file with Qa7. After ...Kb4 there is still no valid cage.

Black replies **1... Kb4**.

### Game 1, move 2: Qa2

**Phase 1 - 1.1: Build a quarter cage.**

![KQK Knight Follow, game 1, move 2; White to move](images/kqk-knight-follow/kqk-knight-follow-illustrated-complete-02.svg)

Now build with Qa2. The valid quarter cage has corner h8: files a-h and ranks 2-8, including the queen boundaries, contain 56 squares. Our king b1 stays outside below it. No corner move is needed.

Black replies **2... Kb5**.

### Game 1, move 3: Qa3

**Phase 2 - 2.1: Shrink as much as possible.**

![KQK Knight Follow, game 1, move 3; White to move](images/kqk-knight-follow/kqk-knight-follow-illustrated-complete-03.svg)

Shrink once as far as possible with Qa3. The valid cage keeps corner h8 and shrinks from 56 to 48 squares. Black replies ...Kc4, putting the queen at knight distance on the a-file.

Black replies **3... Kc4**.

### Game 1, move 4: Qe3

**Phase 3 - 3.3: Invert from edge file.**

![KQK Knight Follow, game 1, move 4; White to move](images/kqk-knight-follow/kqk-knight-follow-illustrated-complete-04.svg)

First edge-file inversion. Our queen a3 is at knight distance from Black's king c4. Move along the rank to e3, again at knight distance but on the other side of Black. The valid cage changes corner from h8 to a8.

Black replies **4... Kd5**.

### Game 1, move 5: Qf4

**Phase 3 - 3.5: Follow.**

![KQK Knight Follow, game 1, move 5; White to move](images/kqk-knight-follow/kqk-knight-follow-illustrated-complete-05.svg)

Our queen e3 is at knight distance from Black's king d5. Follow with Qf4, keeping knight distance and a valid cage with corner a8. Black then moves to e6.

Black replies **5... Ke6**.

### Game 1, move 6: Qg5

**Phase 3 - 3.5: Follow.**

![KQK Knight Follow, game 1, move 6; White to move](images/kqk-knight-follow/kqk-knight-follow-illustrated-complete-06.svg)

Follow again: from f4, move to g5 at knight distance from Black's king e6. The valid cage keeps corner a8. Black then moves to f7.

Black replies **6... Kf7**.

### Game 1, move 7: Qh6

**Phase 3 - 3.5: Follow.**

![KQK Knight Follow, game 1, move 7; White to move](images/kqk-knight-follow/kqk-knight-follow-illustrated-complete-07.svg)

Follow to h6, at knight distance from Black's king f7. The queen has reached the opposite edge file. Black replies ...Kg8, leaving the queen at knight distance and setting up another inversion.

Black replies **7... Kg8**.

### Game 1, move 8: Qf6

**Phase 3 - 3.3: Invert from edge file.**

![KQK Knight Follow, game 1, move 8; White to move](images/kqk-knight-follow/kqk-knight-follow-illustrated-complete-08.svg)

Second edge-file inversion. From h6, move along the rank to f6, on the other side of Black's king g8 and still at knight distance. The valid cage changes corner from a8 to h8. Black replies ...Kh7.

Black replies **8... Kh7**.

### Game 1, move 9: Qg5

**Phase 3 - 3.5: Follow.**

![KQK Knight Follow, game 1, move 9; White to move](images/kqk-knight-follow/kqk-knight-follow-illustrated-complete-09.svg)

Follow from f6 to g5 at knight distance from Black's king h7. The queen reaches the cage lock square g5, creating the target cage. Black is confined to h7 and h8. The support mating square is f7 and the mating square is g7.

Black replies **9... Kh8**.

### Game 1, move 10: Kc2

**Phase 4 - 4.1: Reach the support mating square.**

![KQK Knight Follow, game 1, move 10; White to move](images/kqk-knight-follow/kqk-knight-follow-illustrated-complete-10.svg)

The queen stays on g5. Our king b1 shares neither rank nor file with the support mating square f7. Step diagonally towards it to c2, outside the cage. The red circles mark g5 and f7.

Black replies **10... Kh7**.

### Game 1, move 11: Kd3

**Phase 4 - 4.1: Reach the support mating square.**

![KQK Knight Follow, game 1, move 11; White to move](images/kqk-knight-follow/kqk-knight-follow-illustrated-complete-11.svg)

Continue diagonally towards the fixed support mating square f7: Kd3. Our king stays outside the target cage.

Black replies **11... Kh8**.

### Game 1, move 12: Ke4

**Phase 4 - 4.1: Reach the support mating square.**

![KQK Knight Follow, game 1, move 12; White to move](images/kqk-knight-follow/kqk-knight-follow-illustrated-complete-12.svg)

Continue diagonally to e4. The queen holds the target cage and the support mating square stays f7.

Black replies **12... Kh7**.

### Game 1, move 13: Kf5

**Phase 4 - 4.1: Reach the support mating square.**

![KQK Knight Follow, game 1, move 13; White to move](images/kqk-knight-follow/kqk-knight-follow-illustrated-complete-13.svg)

Take the last diagonal step to f5. Our king now shares the f-file with the support mating square f7, so the remaining approach is straight.

Black replies **13... Kh8**.

### Game 1, move 14: Kf6

**Phase 4 - 4.1: Reach the support mating square.**

![KQK Knight Follow, game 1, move 14; White to move](images/kqk-knight-follow/kqk-knight-follow-illustrated-complete-14.svg)

Step straight along the shared f-file to f6, towards the support mating square f7.

Black replies **14... Kh7**.

### Game 1, move 15: Kf7

**Phase 4 - 4.1: Reach the support mating square.**

![KQK Knight Follow, game 1, move 15; White to move](images/kqk-knight-follow/kqk-knight-follow-illustrated-complete-15.svg)

Take the second straight step to f7. Our king has reached the support mating square and guards g7. The complete approach was b1-c2-d3-e4-f5-f6-f7: diagonal first, then straight.

Black replies **15... Kh8**.

### Game 1, move 16: Qg7#

**Phase 4 - 4.2: Mate.**

![KQK Knight Follow, game 1, move 16; after checkmate](images/kqk-knight-follow/kqk-knight-follow-illustrated-complete-16.svg)

Move the queen from g5 to the mating square g7: Qg7 is checkmate. The final diagram omits both red circles so the mate is the focus.

**After White's move: checkmate.**

## Short entry cases

These cases explain entries that cannot all occur in the same ordinary game. Each diagram shows the first decision, or a later one where the case says so; the linked PGN contains the complete continuation to mate.

### 3.2: invert from an edge rank

White king c4, queen d1; Black king f2. White to move.

![3.2: invert from an edge rank; White to move](images/kqk-knight-follow/kqk-knight-follow-illustrated-edge-rank-01.svg)

Phase two is skipped because no permitted move shrinks the cage with the same corner, h8. The queen stands on an edge rank with Black's king at knight distance: invert. Qd3 moves along the queen's file to knight distance and shrinks the cage by changing its corner to h1.

**Complete line:** 1. Qd3 Kg1 2. Qe2 Kh1 3. Kd3 Kg1 4. Ke3 Kh1 5. Kf3 Kg1 6. Kg3 Kh1 7. Qg2# 1-0

[Annotated PGN](../examples/kqk-knight-follow-illustrated-edge-rank.pgn)

### 3.3: invert from an edge file

White king d3, queen a4; Black king b6. White to move.

![3.3: invert from an edge file; White to move](images/kqk-knight-follow/kqk-knight-follow-illustrated-edge-file-01.svg)

Phase two is skipped because no permitted move shrinks the cage with the same corner, h8. The queen stands on an edge file with Black's king at knight distance: invert. Qc4 moves along the queen's rank to knight distance and shrinks the cage by changing its corner to a8.

**Complete line:** 1. Qc4 Ka7 2. Qb5 Ka8 3. Kc4 Ka7 4. Kc5 Ka8 5. Kc6 Ka7 6. Kc7 Ka8 7. Qb7# 1-0

[Annotated PGN](../examples/kqk-knight-follow-illustrated-edge-file.pgn)

### 4.1: go around the target cage

White king e8, queen d7; Black king a8. White to move.

![4.1: go around the target cage; White to move](images/kqk-knight-follow/kqk-knight-follow-illustrated-king-detour-01.svg)

The target cage is ready and the support mating square is b6. The diagonal step to d7 enters the cage. Of the two straight steps towards b6, d8 also enters the cage. Play Ke7, which stays outside it.

**Complete line:** 1. Ke7 Kb8 2. Kd6 Ka8 3. Kc6 Kb8 4. Kb6 Ka8 5. Qb7# 1-0

[Annotated PGN](../examples/kqk-knight-follow-illustrated-king-detour.pgn)

### 2.1: shrink first, although the target cage is on the board

White king b6, queen d7; Black king a8. White to move.

![2.1: shrink first, although the target cage is on the board; White to move](images/kqk-knight-follow/kqk-knight-follow-illustrated-shrink-first-01.svg)

The target cage is already on the board: the queen stands on d7, a queen cage lock square of a8. Phase two is still checked first, and its entry condition holds: Qb7, guarded by our king, makes a smaller valid quarter cage with the same corner. 2.1 plays it: checkmate. The target cage skips phase three only after phase two has been played or skipped.

**Complete line:** 1. Qb7# 1-0

[Annotated PGN](../examples/kqk-knight-follow-illustrated-shrink-first.pgn)

### 1.2: a valid quarter cage after Black's reply

White king b1, queen d7; Black king c3. White to move.

![1.2: a valid quarter cage after Black's reply; White to move](images/kqk-knight-follow/kqk-knight-follow-illustrated-edge-line-cage-01.svg)

There is no quarter cage: our king b1 is inside the block between the queen and the corner a1. No queen move builds a valid one. The queen is on no edge line, so it moves to a king-free one: Qh3+; Qa4, Qa7, Qc8+, Qd8, Qe8 and Qh7 are also permitted. After 1... Kb4 there is a valid quarter cage with corner a8: proceed to phase two. After 1... Kd2 there would be none, and 1.1 would follow.

**Complete line:** 1. Qh3+ Kb4 2. Qd3 Ka5 3. Qb3 Ka6 4. Qb4 Ka7 5. Qb5 Ka8 6. Kc2 Ka7 7. Kc3 Ka8 8. Kc4 Ka7 9. Kc5 Ka8 10. Kc6 Ka7 11. Kc7 Ka8 12. Qb7# 1-0

[Annotated PGN](../examples/kqk-knight-follow-illustrated-edge-line-cage.pgn)

### 2.1: two moves make the smallest quarter cage

White king a1, queen b1; Black king d4. White to move.

![2.1: two moves make the smallest quarter cage; White to move](images/kqk-knight-follow/kqk-knight-follow-illustrated-tied-shrink-01.svg)

There is a valid quarter cage with corner h8, 56 squares: phase one is skipped. Shrink once, as far as possible. Two moves make the smallest valid quarter cage available with the same corner, 42 squares each: Qb3 leaves ranks 3 to 8, and Qc2 leaves files c to h and ranks 2 to 8. Either may be played; this game chooses Qb3. Black's king attacks neither square.

**Complete line:** 1. Qb3 Ke5 2. Qc4 Kf6 3. Qd5 Kg7 4. Qe6 Kh8 5. Qe7 Kg8 6. Kb2 Kh8 7. Kc3 Kg8 8. Kd4 Kh8 9. Ke5 Kg8 10. Kf6 Kh8 11. Kg6 Kg8 12. Qg7# 1-0

[Annotated PGN](../examples/kqk-knight-follow-illustrated-tied-shrink.pgn)

### 3.4: restore knight distance and continue phase three

White king d3, queen a4; Black king b6. White to move. The diagram shows the position after 1. Qc4 Ka7.

![3.4: restore knight distance and continue phase three; White to move](images/kqk-knight-follow/kqk-knight-follow-illustrated-edge-file-follow-02.svg)

The queen c4 is not at knight distance from Black's king a7. Two moves restore it and keep a valid quarter cage with corner a8. Qb5 goes to a queen cage lock square and creates the target cage at once. This game chooses Qc6: c6 is not a queen cage lock square, so there is no target cage yet and phase three continues with 3.1. Black's only reply is Kb8.

**Complete line:** 1. Qc4 Ka7 2. Qc6 Kb8 3. Qd7 Ka8 4. Kc4 Kb8 5. Kb5 Ka8 6. Kb6 Kb8 7. Qb7# 1-0

[Annotated PGN](../examples/kqk-knight-follow-illustrated-edge-file-follow.pgn)

### 3.6: wait when no queen rule supplies a move

White king d4, queen b6; Black king c2. White to move. The diagram shows the position after 1. Qd8 Kc1 2. Qa8 Kc2 3. Qa3 Kd2 4. Qc3+ Ke2.

![3.6: wait when no queen rule supplies a move; White to move](images/kqk-knight-follow/kqk-knight-follow-illustrated-interior-05.svg)

The queen is at knight distance, but no other knight-distance square it can reach keeps a valid quarter cage with corner h1. No queen rule supplies a move. Waiting move: our king steps to a square outside the quarter cage. Kc4, Kc5, Kd5, Ke4 and Ke5 are permitted; this game chooses Ke4.

**Complete line:** 1. Qd8 Kc1 2. Qa8 Kc2 3. Qa3 Kd2 4. Qc3+ Ke2 5. Ke4 Kf1 6. Qe3 Kg2 7. Qf4 Kh1 8. Qg4 Kh2 9. Kf3 Kh1 10. Kf2 Kh2 11. Qg2# 1-0

[Annotated PGN](../examples/kqk-knight-follow-illustrated-interior.pgn)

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
