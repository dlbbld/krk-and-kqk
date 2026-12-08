# Sample games

Five games were played with `selector.py`. Each one ends in checkmate. They are illustrations of phase changes, corners, ties, a stalemate square sitting next to the selected move, and a long defence. They are not a claim about every legal position.

Black's replies were chosen by a recorded policy, not by the method.

- Central: if Black can take the rook, do that. Otherwise choose the legal move that maximizes, in order, the king's distance from the nearest edge, the king-move distance from the White king, and the move's UCI string.
- Corner: the same score, minimized, so Black heads for an edge.
- One reply in game 4 is scripted, and the policy used afterwards is named there.

When the method returned two moves, the game played the one named in the note and listed the other. The method allows either. Later White moves in these games had one permitted move. UCI order is not a preference.

Memory is the state before the White move. The memory after Black's reply is the state the next move reads.

## Game 1. Phase zero, file opposition

White king a3, rook b5, Black king a1. Black is in the corner, the kings are in opposition on the a-file, and the rook is on the neighbouring file.

Start: `8/8/8/1R6/8/K7/8/k7 w - - 0 1`

Black used the central policy. After each of the first two White moves Black had one legal reply, `a1b1` and then `b1a1`.

1. FEN `8/8/8/1R6/8/K7/8/k7 w - - 0 1`
   Memory: `None`
   Move: `b5c5`
   Rule: 0.1, step 1, expect reply
   Black `a1b1`. Memory becomes `('man', '0.1', 2)`.

2. FEN `8/8/8/2R5/8/K7/8/1k6 w - - 2 2`
   Memory: `('man', '0.1', 2)`
   Move: `c5c6`
   Rule: 0.1, step 2, expect reply
   Black `b1a1`. Memory becomes `('man', '0.1', 3)`.

3. FEN `8/8/2R5/8/8/K7/8/k7 w - - 4 3`
   Memory: `('man', '0.1', 3)`
   Move: `c6c1`
   Rule: 0.1, step 3, expect mate

Checkmate in three White moves. Final: `8/8/8/8/8/K7/8/k1R5 b - - 5 3`

The rank manoeuvre, 0.2, is the same pattern with the axes swapped. It is specified in `reading.md` and was not given a sixth game.

## Game 2. Corner, then a half cage, then rank play

White king d4, rook a1, Black king b2. No half cage, and phase zero's entry does not hold. The rook is already in a corner, so 1.1, 1.2, and 1.3 do not supply the first move.

Start: `8/8/8/8/3K4/8/1k6/R7 w - - 0 1`

Black used the central policy. The first White move is a tie. The game plays `a1a8`. The method also allows `a1h1`, rule 1.4.

1. FEN `8/8/8/8/3K4/8/1k6/R7 w - - 0 1`
   Memory: `None`
   Move: `a1a8`
   Rule: 1.4, expect reply
   Also permitted: `a1h1`, rule 1.4
   Black `b2c2`. Memory becomes `('p1', '1.1')`.

2. FEN `R7/8/8/8/3K4/8/2k5/8 w - - 2 2`
   Memory: `('p1', '1.1')`
   Move: `a8a3`
   Rule: 1.1, expect reply
   Black `c2d2`. Memory becomes `('p2',)`.

3. FEN `8/8/8/8/3K4/R7/3k4/8 w - - 4 3`
   Memory: `('p2',)`
   Move: `a3a2`
   Rule: 2.R4, expect reply
   A rank cage exists and a file cage does not, so the direction is rank play.
   Black `d2e1`. Memory becomes `('p2', 'rank', '2.R1')`.

4. FEN `8/8/8/8/3K4/8/R7/4k3 w - - 6 4`
   Memory: `('p2', 'rank', '2.R1')`
   Move: `d4d3`
   Rule: 2.R6, expect reply
   Black `e1f1`. Memory becomes `('p2', 'rank', '2.R1')`.

5. FEN `8/8/8/8/8/3K4/R7/5k2 w - - 8 5`
   Memory: `('p2', 'rank', '2.R1')`
   Move: `d3e3`
   Rule: 2.R6, expect reply
   Black `f1g1`. Memory becomes `('p2', 'rank', '2.R1')`.

6. FEN `8/8/8/8/8/4K3/R7/6k1 w - - 10 6`
   Memory: `('p2', 'rank', '2.R1')`
   Move: `e3f3`
   Rule: 2.R6, expect reply
   Black `g1h1`. Memory becomes `('p2', 'rank', '2.R1')`.

7. FEN `8/8/8/8/8/5K2/R7/7k w - - 12 7`
   Memory: `('p2', 'rank', '2.R1')`
   Move: `f3g3`
   Rule: 2.R6, expect reply
   Black `h1g1`. Memory becomes `('p2', 'rank', '2.R1')`.

8. FEN `8/8/8/8/8/6K1/R7/6k1 w - - 14 8`
   Memory: `('p2', 'rank', '2.R1')`
   Move: `a2a1`
   Rule: 2.R4, expect mate

Checkmate in eight White moves. Final: `8/8/8/8/8/6K1/8/R5k1 b - - 15 8`

The direction chosen at move 3 stays in memory through the king march and the edge mate.

## Game 3. Both cages, a tie, and a stalemate square beside the selected move

White king a2, rook d4, Black king g6. Both a rank cage and a file cage exist, so phase two offers either direction.

Start: `8/8/6k1/8/3R4/8/K7/8 w - - 0 1`

Black used the corner policy and ran to the edge. The first White move is a tie. The game plays the rank side, `d4d5`, rule 2.R1. The method also allows `d4f4`, rule 2.F1.

1. FEN `8/8/6k1/8/3R4/8/K7/8 w - - 0 1`
   Memory: `None`
   Move: `d4d5`
   Rule: 2.R1, expect reply
   Also permitted: `d4f4`, rule 2.F1
   Black `g6h6`. Memory becomes `('p2', 'rank', '2.R1')`.

2. FEN `8/8/7k/3R4/8/8/K7/8 w - - 2 2`
   Memory: `('p2', 'rank', '2.R1')`
   Move: `a2b3`
   Rule: 2.R6, expect reply
   Black `h6h7`. Memory becomes `('p2', 'rank', '2.R1')`.

3. FEN `8/7k/8/3R4/8/1K6/8/8 w - - 4 3`
   Memory: `('p2', 'rank', '2.R1')`
   Move: `d5d6`
   Rule: 2.R1, expect reply
   Black `h7g8`. Memory becomes `('p2', 'rank', '2.R1')`.

4. FEN `6k1/8/3R4/8/8/1K6/8/8 w - - 6 4`
   Memory: `('p2', 'rank', '2.R1')`
   Move: `d6d7`
   Rule: 2.R1, expect reply
   Black `g8f8`. Memory becomes `('p2', 'rank', '2.R1')`.

5. FEN `5k2/3R4/8/8/8/1K6/8/8 w - - 8 5`
   Memory: `('p2', 'rank', '2.R1')`
   Move: `b3c4`
   Rule: 2.R6, expect reply
   Black `f8e8`. Memory becomes `('p2', 'rank', '2.R1')`.

6. FEN `4k3/3R4/8/8/2K5/8/8/8 w - - 10 6`
   Memory: `('p2', 'rank', '2.R1')`
   Move: `d7a7`
   Rule: 2.R3, expect reply
   Black attacks the rook, so the rook goes to the a-file, the far edge from Black's file.
   Black `e8d8`. Memory becomes `('p2', 'rank', '2.R1')`.

7. FEN `3k4/R7/8/8/2K5/8/8/8 w - - 12 7`
   Memory: `('p2', 'rank', '2.R1')`
   Move: `c4d5`
   Rule: 2.R6, expect reply
   Black `d8c8`. Memory becomes `('p2', 'rank', '2.R1')`.

8. FEN `2k5/R7/8/3K4/8/8/8/8 w - - 14 8`
   Memory: `('p2', 'rank', '2.R1')`
   Move: `d5d6`
   Rule: 2.R6, expect reply
   Black `c8b8`. Memory becomes `('p2', 'rank', '2.R1')`.

9. FEN `1k6/R7/3K4/8/8/8/8/8 w - - 16 9`
   Memory: `('p2', 'rank', '2.R1')`
   Move: `a7h7`
   Rule: 2.R3, expect reply
   Black `b8c8`. Memory becomes `('p2', 'rank', '2.R1')`.

10. FEN `2k5/7R/3K4/8/8/8/8/8 w - - 18 10`
    Memory: `('p2', 'rank', '2.R1')`
    Move: `h7g7`
    Rule: 2.R7, expect reply
    The rook is already on the h-file, so the rule takes one square inward.
    Black `c8b8`. Memory becomes `('p2', 'rank', '2.R1')`.

11. FEN `1k6/6R1/3K4/8/8/8/8/8 w - - 20 11`
    Memory: `('p2', 'rank', '2.R1')`
    Move: `d6c6`
    Rule: 2.R6, expect reply
    Black `b8a8`. Memory becomes `('p2', 'rank', '2.R1')`.

12. FEN `k7/6R1/2K5/8/8/8/8/8 w - - 22 12`
    Memory: `('p2', 'rank', '2.R1')`
    Move: `c6b6`
    Rule: 2.R6, expect reply
    On this position `g7b7` is legal and is stalemate. Rule 2.R6 does not play it. The king steps toward the approach square instead.
    Black `a8b8`. Memory becomes `('p2', 'rank', '2.R1')`.

13. FEN `1k6/6R1/1K6/8/8/8/8/8 w - - 24 13`
    Memory: `('p2', 'rank', '2.R1')`
    Move: `g7g8`
    Rule: 2.R4, expect mate

Checkmate in thirteen White moves. Final: `1k4R1/8/1K6/8/8/8/8/8 b - - 25 13`

## Game 4. The rank-play trap

White king c4, rook e5, Black king b6. The three pieces stand on consecutive ranks with the rook in the middle. The White king is on the c-file and Black is on the b-file, and Black is not on rank 1 or rank 8. Rule 2.R5 applies. A rank cage exists.

Start: `8/8/1k6/4R3/2K5/8/8/8 w - - 0 1`

The first Black reply is scripted: `b6a5`. That steps onto the rook's rank and removes the rank cage, which is the branch that starts the trap. The second reply uses the central policy, which played `a5a4`.

1. FEN `8/8/1k6/4R3/2K5/8/8/8 w - - 0 1`
   Memory: `None`
   Move: `e5e6`
   Rule: 2.R5, step none, expect reply
   Black `b6a5`. The rank cage is gone. Memory becomes `('man', '2.R5', 1)`.

2. FEN `8/8/4R3/k7/2K5/8/8/8 w - - 2 2`
   Memory: `('man', '2.R5', 1)`
   Move: `e6h6`
   Rule: 2.R5, step 1, expect reply
   The waiting move goes to the h-file, the far edge from the a-file.
   Black `a5a4`. Memory becomes `('man', '2.R5', 2)`.

3. FEN `8/8/7R/8/k1K5/8/8/8 w - - 4 3`
   Memory: `('man', '2.R5', 2)`
   Move: `h6a6`
   Rule: 2.R5, step 2, expect mate

Checkmate in three White moves. Final: `8/8/R7/8/k1K5/8/8/8 b - - 5 3`

The check, the waiting move, and the mate share the rule number 2.R5. The step field separates them.

## Game 5. Long central defence, from no cage

White king e1, rook a1, Black king e5. No half cage. The rook can build one immediately.

Start: `8/8/8/4k3/8/8/8/R3K3 w - - 0 1`

Black used the central policy and stayed off the edge until the last moves. White had one permitted move at each turn.

1. FEN `8/8/8/4k3/8/8/8/R3K3 w - - 0 1`
   Memory: `None`
   Move: `a1a4`
   Rule: 1.1, expect reply
   Black `e5d5`. Memory becomes `('p2',)`.

2. FEN `8/8/8/3k4/R7/8/8/4K3 w - - 2 2`
   Memory: `('p2',)`
   Move: `e1e2`
   Rule: 2.R6, expect reply
   Only a rank cage exists, so the direction is rank play.
   Black `d5e5`. Memory becomes `('p2', 'rank', '2.R1')`.

3. FEN `8/8/8/4k3/R7/8/4K3/8 w - - 4 3`
   Memory: `('p2', 'rank', '2.R1')`
   Move: `e2d3`
   Rule: 2.R6, expect reply
   Black `e5d5`. Memory becomes `('p2', 'rank', '2.R1')`.

4. FEN `8/8/8/3k4/R7/3K4/8/8 w - - 6 4`
   Memory: `('p2', 'rank', '2.R1')`
   Move: `a4a5`
   Rule: 2.R4, expect reply
   The check is not on rank 1 or rank 8, so the rule expects a reply and returns to 2.R1.
   Black `d5e6`. Memory becomes `('p2', 'rank', '2.R1')`.

5. FEN `8/8/4k3/R7/8/3K4/8/8 w - - 8 5`
   Memory: `('p2', 'rank', '2.R1')`
   Move: `d3d4`
   Rule: 2.R6, expect reply
   Black `e6f6`. Memory becomes `('p2', 'rank', '2.R1')`.

6. FEN `8/8/5k2/R7/3K4/8/8/8 w - - 10 6`
   Memory: `('p2', 'rank', '2.R1')`
   Move: `d4e4`
   Rule: 2.R6, expect reply
   Black `f6e6`. Memory becomes `('p2', 'rank', '2.R1')`.

7. FEN `8/8/4k3/R7/4K3/8/8/8 w - - 12 7`
   Memory: `('p2', 'rank', '2.R1')`
   Move: `a5a6`
   Rule: 2.R4, expect reply
   Black `e6f7`. Memory becomes `('p2', 'rank', '2.R1')`.

8. FEN `8/5k2/R7/8/4K3/8/8/8 w - - 14 8`
   Memory: `('p2', 'rank', '2.R1')`
   Move: `e4e5`
   Rule: 2.R6, expect reply
   Black `f7g7`. Memory becomes `('p2', 'rank', '2.R1')`.

9. FEN `8/6k1/R7/4K3/8/8/8/8 w - - 16 9`
   Memory: `('p2', 'rank', '2.R1')`
   Move: `e5f5`
   Rule: 2.R6, expect reply
   Black `g7f7`. Memory becomes `('p2', 'rank', '2.R1')`.

10. FEN `8/5k2/R7/5K2/8/8/8/8 w - - 18 10`
    Memory: `('p2', 'rank', '2.R1')`
    Move: `a6a7`
    Rule: 2.R4, expect reply
    Black `f7g8`. Memory becomes `('p2', 'rank', '2.R1')`.

11. FEN `6k1/R7/8/5K2/8/8/8/8 w - - 20 11`
    Memory: `('p2', 'rank', '2.R1')`
    Move: `f5f6`
    Rule: 2.R6, expect reply
    Black `g8h8`. Memory becomes `('p2', 'rank', '2.R1')`.

12. FEN `7k/R7/5K2/8/8/8/8/8 w - - 22 12`
    Memory: `('p2', 'rank', '2.R1')`
    Move: `f6g6`
    Rule: 2.R6, expect reply
    Black `h8g8`. Memory becomes `('p2', 'rank', '2.R1')`.

13. FEN `6k1/R7/6K1/8/8/8/8/8 w - - 24 13`
    Memory: `('p2', 'rank', '2.R1')`
    Move: `a7a8`
    Rule: 2.R4, expect mate

Checkmate in thirteen White moves. Final: `R5k1/8/6K1/8/8/8/8/8 b - - 25 13`

Black's central replies kept the king in the open until the rook checks on the a-file pushed it to the h-file. The direction selected after move 1 never changed. Rules used on this line are 1.1, 2.R6, and 2.R4.
