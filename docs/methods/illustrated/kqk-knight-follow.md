# KQK Knight Follow: an illustrated companion

Build a cage. Follow at knight distance. Finish.

[Printable PDF](../../../output/pdf/kqk-knight-follow-illustrated.pdf) | [Exact playing instructions](../kqk-knight-follow-method.md)

Development companion. These examples explain the existing instructions and add no playing rule.

## See the plan

First the queen and two board edges confine Black to a valid quarter cage. One queen move then makes that cage as small as possible, if it can be made smaller. Phase three reaches the target cage, where Black is confined to two neighbouring edge squares: with Black in a corner, the queen moves to a queen cage lock square; with the queen on an edge and Black's king at knight distance, the queen inverts along its file or rank; otherwise the queen restores knight distance or follows to another square at knight distance. Our king makes a waiting move only when no queen rule supplies a move. Phase two comes before the target cage: a target cage that can still be shrunk is shrunk first. From the target cage, once phase two has been played or skipped, our king walks to the support mating square and the queen mates.

Phase 1 builds the quarter cage; phase 2 shrinks it once, if it can be made smaller; phase 3 follows Black's king at knight distance until the target cage; phase 4 brings king support and mates.

| Build and shrink | Follow at knight distance | Reach the target cage |
| --- | --- | --- |
| ![Build and shrink](images/kqk-knight-follow/overview-1.svg) | ![Follow at knight distance](images/kqk-knight-follow/overview-2.svg) | ![Reach the target cage](images/kqk-knight-follow/overview-3.svg) |
| Black is in the quarter cage; our king is outside it. | The queen is a knight's move away from Black's king, and the quarter cage holds. | The queen is on a queen cage lock square. King support and mate follow. |

The overview pictures are checkpoints after Black's reply (or at mate). Each walkthrough diagram is before White's decision: the orange arrow shows White's move, and the smaller blue arrow shows Black's following reply. These are successive moves. A mating diagram shows the result after White's move, with no reply arrow. A one-move entry case shows the position before the mating move. Pale shading marks the current cage. In a mating diagram the mated king's square is light orange instead. A green ring marks the support mating square during our king's phase-four approach.

These games use the adopted Knight Follow method. A quarter cage with the queen a knight's move from its corner is invalid; building, shrinking and following use valid quarter cages. The overview checkpoints come from Game 2.

Game 1 shows the finishing king route c3-b4-b5-b6: one diagonal step, then two straight steps to the fixed support mating square. The three main games together show ten of the twelve rules. The short entry cases add both edge inversions, the king step around the target cage and phase two before an existing target cage. Three more show a valid quarter cage that exists after Black's reply to 1.2, two moves that make the smallest quarter cage, and a 3.4 move after which phase three continues.

Read each move with its phase and rule label. The reason describes that move; the linked instruction document supplies the full priority order and all permitted choices. The Black replies are selected illustrations, not longest-defence claims. The longest defence is shown after the short entry cases.

## Game 1: The king approaches diagonally, then straight

White king c3, queen f3; Black king b8. White to move.

[Download the complete annotated PGN](../examples/kqk-knight-follow-illustrated-diagonal-straight.pgn)

This complete game takes 7 White moves.

### Game 1, move 1: Qe4

**Phase 1 - 1.1: Build a quarter cage.**

![KQK Knight Follow, game 1, move 1; White to move](images/kqk-knight-follow/kqk-knight-follow-illustrated-diagonal-straight-01.svg)

Our king c3 is inside the block between queen f3 and corner a8, so there is no quarter cage yet. Qe4 builds a valid quarter cage with corner a8 and leaves our king outside it. After Black's reply, proceed to phase two.

Black replies **1... Ka7**.

### Game 1, move 2: Qc6

**Phase 2 - 2.1: Shrink as much as possible.**

![KQK Knight Follow, game 1, move 2; White to move](images/kqk-knight-follow/kqk-knight-follow-illustrated-diagonal-straight-02.svg)

Shrink once to the smallest valid quarter cage available with the same corner a8. Qc6 confines Black to the nine-square block on files a-c and ranks 6-8; our king remains outside. After the reply, proceed to phase three.

Black replies **2... Kb8**.

### Game 1, move 3: Qd7

**Phase 3 - 3.5: Follow.**

![KQK Knight Follow, game 1, move 3; White to move](images/kqk-knight-follow/kqk-knight-follow-illustrated-diagonal-straight-03.svg)

The queen c6 is at knight distance from Black's king b8. Follow to d7, keeping a valid quarter cage. d7 is the queen cage lock square, so the target cage is now present. The table gives the support mating square b6 and mating square b7.

Black replies **3... Ka8**.

### Game 1, move 4: Kb4

**Phase 4 - 4.1: Reach the support mating square.**

![KQK Knight Follow, game 1, move 4; White to move](images/kqk-knight-follow/kqk-knight-follow-illustrated-diagonal-straight-04.svg)

The queen stays on d7 and the support mating square stays b6, marked by the green ring. Our king c3 shares neither rank nor file with b6: step diagonally towards it, to b4, outside the quarter cage.

Black replies **4... Kb8**.

### Game 1, move 5: Kb5

**Phase 4 - 4.1: Reach the support mating square.**

![KQK Knight Follow, game 1, move 5; White to move](images/kqk-knight-follow/kqk-knight-follow-illustrated-diagonal-straight-05.svg)

Our king is now on the same file as b6. Follow the shared-file instruction and step straight to b5. The route has changed from diagonal to straight; the target remains b6.

Black replies **5... Ka8**.

### Game 1, move 6: Kb6

**Phase 4 - 4.1: Reach the support mating square.**

![KQK Knight Follow, game 1, move 6; White to move](images/kqk-knight-follow/kqk-knight-follow-illustrated-diagonal-straight-06.svg)

Take the second straight step along the b-file and reach the support mating square b6. The complete king route is c3-b4-b5-b6. From b6 our king guards the mating square b7.

Black replies **6... Kb8**.

### Game 1, move 7: Qb7#

**Phase 4 - 4.2: Mate.**

![KQK Knight Follow, game 1, move 7; after checkmate](images/kqk-knight-follow/kqk-knight-follow-illustrated-diagonal-straight-07.svg)

Our king has reached the support mating square. Move the queen to the table's mating square b7: checkmate.

**After White's move: checkmate.**

## Game 2: Build, shrink once and follow to the target cage

White king f2, queen g2; Black king c4. White to move.

[Download the complete annotated PGN](../examples/kqk-knight-follow-illustrated-follow.pgn)

This complete game takes 12 White moves.

### Game 2, move 1: Qh3

**Phase 1 - 1.1: Build a quarter cage.**

![KQK Knight Follow, game 2, move 1; White to move](images/kqk-knight-follow/kqk-knight-follow-illustrated-follow-01.svg)

Our king f2 stands inside the block between the queen g2 and the corner a8, so there is no quarter cage yet. Qh3 builds a valid quarter cage with corner a8: ranks 3 to 8, with Black inside and our king outside on the second rank. h3 is not attacked by Black's king. Qf3 and Qg3 are also permitted.

Black replies **1... Kd4**.

### Game 2, move 2: Qe3+

**Phase 2 - 2.1: Shrink as much as possible.**

![KQK Knight Follow, game 2, move 2; White to move](images/kqk-knight-follow/kqk-knight-follow-illustrated-follow-02.svg)

Shrink once, as far as possible: e3 gives the smallest valid quarter cage available with the same corner a8, 30 squares instead of 48. Black's king attacks e3, but our king guards it. After Black's reply, continue with phase three; there is no second shrink.

Black replies **2... Kd5**.

### Game 2, move 3: Qf4

**Phase 3 - 3.5: Follow.**

![KQK Knight Follow, game 2, move 3; White to move](images/kqk-knight-follow/kqk-knight-follow-illustrated-follow-03.svg)

The queen on e3 is at knight distance from Black's king on d5. Follow: move it to another square at knight distance, f4, keeping a valid quarter cage with corner a8. The queen's rank moves up from the third to the fourth.

Black replies **3... Ke6**.

### Game 2, move 4: Qg5

**Phase 3 - 3.5: Follow.**

![KQK Knight Follow, game 2, move 4; White to move](images/kqk-knight-follow/kqk-knight-follow-illustrated-follow-04.svg)

Knight distance again: f4 and e6. Follow to g5, the one other knight-distance square the queen can reach that keeps a valid quarter cage with corner a8. Black's king is now held to ranks 6 to 8.

Black replies **4... Kd7**.

### Game 2, move 5: Qf6

**Phase 3 - 3.4: Restore knight distance.**

![KQK Knight Follow, game 2, move 5; White to move](images/kqk-knight-follow/kqk-knight-follow-illustrated-follow-05.svg)

Black has stepped out of knight distance: g5 and d7 are three files apart. Restore it with Qf6, keeping a valid quarter cage with corner a8. Qe5 is also permitted. After 4... Kf7 instead, the queen would still be at knight distance, and 3.5 would follow with Qh6; the complete game in the instruction document shows that line.

Black replies **5... Kc7**.

### Game 2, move 6: Qe6

**Phase 3 - 3.4: Restore knight distance.**

![KQK Knight Follow, game 2, move 6; White to move](images/kqk-knight-follow/kqk-knight-follow-illustrated-follow-06.svg)

Black steps away along the seventh rank. Restore knight distance: Qe6. After this move the valid quarter cage has 15 squares instead of 18.

Black replies **6... Kb8**.

### Game 2, move 7: Qd7

**Phase 3 - 3.4: Restore knight distance.**

![KQK Knight Follow, game 2, move 7; White to move](images/kqk-knight-follow/kqk-knight-follow-illustrated-follow-07.svg)

Restore knight distance once more. d7 is a queen cage lock square of a8, so this move also creates the target cage: Black's king has only a8 and b8. Qc6 is also permitted and would continue phase three. After Black's reply, continue with 4.1.

Black replies **7... Ka8**.

### Game 2, move 8: Ke3

**Phase 4 - 4.1: Reach the support mating square.**

![KQK Knight Follow, game 2, move 8; White to move](images/kqk-knight-follow/kqk-knight-follow-illustrated-follow-08.svg)

The target cage is ready and the queen stays on d7. The table row of d7 gives the support mating square b6 and the mating square b7. Our king shares neither rank nor file with b6, so it steps diagonally towards it, outside the quarter cage.

Black replies **8... Kb8**.

### Game 2, move 9: Kd4

**Phase 4 - 4.1: Reach the support mating square.**

![KQK Knight Follow, game 2, move 9; White to move](images/kqk-knight-follow/kqk-knight-follow-illustrated-follow-09.svg)

Another diagonal step towards b6. Black's king can only move between a8 and b8.

Black replies **9... Ka8**.

### Game 2, move 10: Kc5

**Phase 4 - 4.1: Reach the support mating square.**

![KQK Knight Follow, game 2, move 10; White to move](images/kqk-knight-follow/kqk-knight-follow-illustrated-follow-10.svg)

Diagonally again; b6 is one step away.

Black replies **10... Kb8**.

### Game 2, move 11: Kb6

**Phase 4 - 4.1: Reach the support mating square.**

![KQK Knight Follow, game 2, move 11; White to move](images/kqk-knight-follow/kqk-knight-follow-illustrated-follow-11.svg)

Our king reaches the support mating square b6. From there it guards the mating square b7.

Black replies **11... Ka8**.

### Game 2, move 12: Qb7#

**Phase 4 - 4.2: Mate.**

![KQK Knight Follow, game 2, move 12; after checkmate](images/kqk-knight-follow/kqk-knight-follow-illustrated-follow-12.svg)

Our king is on the support mating square. Move the queen to the mating square b7, diagonally next to the corner: checkmate.

**After White's move: checkmate.**

## Game 3: An interior queen, a waiting move and the corner finish

White king d4, queen b6; Black king c2. White to move.

[Download the complete annotated PGN](../examples/kqk-knight-follow-illustrated-interior.pgn)

This complete game takes 11 White moves.

### Game 3, move 1: Qd8

**Phase 1 - 1.2: Reach a king-free edge line.**

![KQK Knight Follow, game 3, move 1; White to move](images/kqk-knight-follow/kqk-knight-follow-illustrated-interior-01.svg)

A wall that keeps our king outside must run along the third rank. Qb3+ would be captured: b3 is attacked by Black's king and not guarded by ours. Qe3 is blocked by our own king on d4. No move builds a valid quarter cage, so the queen goes to a king-free edge line; this game chooses rank 8.

Black replies **1... Kc1**.

### Game 3, move 2: Qa8

**Phase 1 - 1.3: Reach a corner.**

![KQK Knight Follow, game 3, move 2; White to move](images/kqk-knight-follow/kqk-knight-follow-illustrated-interior-02.svg)

Still no building move: the queen would need the second or third rank, and our king blocks the d-file. The queen already stands on a king-free edge line, so it moves to a free corner not attacked by Black's king, a8. Qh8 is also permitted.

Black replies **2... Kc2**.

### Game 3, move 3: Qa3

**Phase 1 - 1.1: Build a quarter cage.**

![KQK Knight Follow, game 3, move 3; White to move](images/kqk-knight-follow/kqk-knight-follow-illustrated-interior-03.svg)

From the corner the a-file is open. Qa3 puts the queen's rank between the kings and builds a valid quarter cage with corner h1: ranks 1 to 3, with our king outside on the fourth rank. a3 is not attacked by Black's king. Qf3 is also permitted.

Black replies **3... Kd2**.

### Game 3, move 4: Qc3+

**Phase 2 - 2.1: Shrink as much as possible.**

![KQK Knight Follow, game 3, move 4; White to move](images/kqk-knight-follow/kqk-knight-follow-illustrated-interior-04.svg)

Shrink once, as far as possible: c3 gives the smallest valid quarter cage available with the same corner h1, 18 squares instead of 24. Black's king attacks c3, but our king guards it.

Black replies **4... Ke2**.

### Game 3, move 5: Ke4

**Phase 3 - 3.6: King waiting move.**

![KQK Knight Follow, game 3, move 5; White to move](images/kqk-knight-follow/kqk-knight-follow-illustrated-interior-05.svg)

The queen is at knight distance, but no other knight-distance square it can reach keeps a valid quarter cage with corner h1. No queen rule supplies a move. Waiting move: our king steps to a square outside the quarter cage. Kc4, Kc5, Kd5, Ke4 and Ke5 are permitted; this game chooses Ke4.

Black replies **5... Kf1**.

### Game 3, move 6: Qe3

**Phase 3 - 3.4: Restore knight distance.**

![KQK Knight Follow, game 3, move 6; White to move](images/kqk-knight-follow/kqk-knight-follow-illustrated-interior-06.svg)

Black's reply left knight distance. Restore it with Qe3, keeping a valid quarter cage with corner h1. Qd2 is also permitted. Black's only reply is Kg2.

Black replies **6... Kg2**.

### Game 3, move 7: Qf4

**Phase 3 - 3.5: Follow.**

![KQK Knight Follow, game 3, move 7; White to move](images/kqk-knight-follow/kqk-knight-follow-illustrated-interior-07.svg)

Knight distance again: e3 and g2. Follow to f4. After this move the valid quarter cage keeps its corner h1 and its 12 squares: three files and four ranks instead of four files and three ranks.

Black replies **7... Kh1**.

### Game 3, move 8: Qg4

**Phase 3 - 3.1: Corner finish.**

![KQK Knight Follow, game 3, move 8; White to move](images/kqk-knight-follow/kqk-knight-follow-illustrated-interior-08.svg)

Black's king is in the corner. The knight-distance squares f2 and g3 would leave it without a legal move: stalemate. Corner finish instead: move the queen to a queen cage lock square of h1, g4. This is the target cage; Black's king has only h1 and h2. After Black's reply, continue with 4.1.

Black replies **8... Kh2**.

### Game 3, move 9: Kf3

**Phase 4 - 4.1: Reach the support mating square.**

![KQK Knight Follow, game 3, move 9; White to move](images/kqk-knight-follow/kqk-knight-follow-illustrated-interior-09.svg)

The table row of g4 gives the support mating square f2 and the mating square g2. Our king shares neither rank nor file with f2, so it steps diagonally towards it: Kf3, outside the quarter cage.

Black replies **9... Kh1**.

### Game 3, move 10: Kf2

**Phase 4 - 4.1: Reach the support mating square.**

![KQK Knight Follow, game 3, move 10; White to move](images/kqk-knight-follow/kqk-knight-follow-illustrated-interior-10.svg)

Our king now shares the f-file with the support mating square: step along that file to f2.

Black replies **10... Kh2**.

### Game 3, move 11: Qg2#

**Phase 4 - 4.2: Mate.**

![KQK Knight Follow, game 3, move 11; after checkmate](images/kqk-knight-follow/kqk-knight-follow-illustrated-interior-11.svg)

Our king is on the support mating square f2. Move the queen to the mating square g2: checkmate.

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

## The longest defence: 32 White moves

White king a1, queen h3; Black king c2. White to move.

![The longest defence: 32 White moves; White to move](images/kqk-knight-follow/kqk-knight-follow-illustrated-longest-01.svg)

Our king a1 stands inside the block between the queen h3 and the corner a1, so there is no quarter cage, and no queen move builds a valid one. The queen already stands on a king-free edge line, the h-file, so it moves to a free corner not attacked by Black's king: Qh1; Qh8 is also permitted. From here on, this game takes at every turn the permitted White move and the Black reply that make the game longest. It ends on move 32, the longest game the method permits.

**Complete line, with the rule of each White move:** 1. Qh1 (1.3) Kd3 2. Qg2 (1.1) Ke3 3. Kb1 (3.6) Kf4 4. Qh3 (3.5) Ke5 5. Qf3 (3.4) Kd4 6. Qe2 (3.5) Kc3 7. Ka1 (3.6) Kd4 8. Qf3 (3.5) Ke5 9. Qg4 (3.5) Kf6 10. Qh5 (3.5) Ke7 11. Qf5 (3.4) Kd6 12. Qe4 (3.5) Kc5 13. Qd3 (3.5) Kb4 14. Qc2 (3.5) Ka3 15. Kb1 (3.6) Kb4 16. Qd3 (3.5) Kc5 17. Qe4 (3.5) Kd6 18. Qf5 (3.5) Ke7 19. Qg6 (3.5) Kd8 20. Qe6 (3.4) Kc7 21. Qd5 (3.5) Kb6 22. Qc4 (3.5) Ka5 23. Qb3 (3.5) Ka6 24. Qb4 (3.4) Ka7 25. Qb5 (3.4) Ka8 26. Kc2 (4.1) Ka7 27. Kc3 (4.1) Ka8 28. Kc4 (4.1) Ka7 29. Kc5 (4.1) Ka8 30. Kc6 (4.1) Ka7 31. Kc7 (4.1) Ka8 32. Qb7# (4.2)

[Annotated PGN](../examples/kqk-knight-follow-illustrated-longest.pgn)

## Rule map

Every rule has an illustrated occurrence below.

| Rule | First illustrated occurrence |
| --- | --- |
| 1.1 - Build a quarter cage | Game 1, move 1 |
| 1.2 - Reach a king-free edge line | Game 3, move 1 |
| 1.3 - Reach a corner | Game 3, move 2 |
| 2.1 - Shrink as much as possible | Game 1, move 2 |
| 3.1 - Corner finish | Game 3, move 8 |
| 3.2 - Invert from edge rank | 3.2: invert from an edge rank |
| 3.3 - Invert from edge file | 3.3: invert from an edge file |
| 3.4 - Restore knight distance | Game 2, move 5 |
| 3.5 - Follow | Game 1, move 3 |
| 3.6 - King waiting move | Game 3, move 5 |
| 4.1 - Reach the support mating square | Game 1, move 4 |
| 4.2 - Mate | Game 1, move 7 |

## Scope and sources

These are selected legal examples. Rule coverage is not a proof of correctness over all starts and is not a human usability trial. They use White to move with a zero half-move clock. The complete PGNs are checked against the current stateful controllers and an independent chess library.

Each annotated PGN records its original source commit and runtime identity. The diagrams and captions are generated from the PGNs by [the guide builder](../../../tools/build_illustrated_guides.py). See [reproduction and artwork credits](README.md).
