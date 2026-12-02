# Sample games

Five games. White's moves are exactly the moves `selector.py` returned. When it returned several, I played the lexicographically least UCI. That is a choice among permitted moves for these games. It is not a rule in the selector.

Black, except in game 4:

- If Black can capture the rook, Black captures it. Ties take the least UCI.
- Otherwise Black plays the legal move that maximizes Chebyshev distance from White's king, then maximizes the minimum distance to a board edge (a central square beats a rim square), then maximizes the UCI string.

Game 4 uses an edge policy, so the black king stays on the first rank: capture the rook if possible; otherwise minimize distance to the rim, then maximize distance from White's king, then take the least UCI.

Memory is the 6-tuple from `reading.md`. `step` is `None` when the instruction is a single move.

These lines all ended in checkmate. They are not a survey of every defence.

## Game 1 — rare corner, file opposition

White king a3, rook a5, Black king a1. The kings are in opposition on the a-file, the rook shares that file, and the king does not guard the rook, so phase one starts at 1.1 and takes the three-move manoeuvre. Black has one legal move after each of the first two White moves, so the policy does not choose.

Start `8/8/8/R7/8/K7/8/k7 w - - 0 1`.

- White 1. FEN `8/8/8/R7/8/K7/8/k7 w - - 0 1`. Memory `('enter', 1, None, None, None, None)`. Move `a5c5`, rule 1.1, step 1.
  Black `a1b1` (1 legal).
- White 2. FEN `8/8/8/2R5/8/K7/8/1k6 w - - 2 2`. Memory `('man', 1, '1.1', 2, 'rareA', None)`. Move `c5c6`, rule 1.1, step 2.
  Black `b1a1` (1 legal).
- White 3. FEN `8/8/2R5/8/8/K7/8/k7 w - - 4 3`. Memory `('man', 1, '1.1', 3, 'rareA', None)`. Move `c6c1`, rule 1.1, step 3.
  Checkmate. Final FEN `8/8/8/8/8/K7/8/k1R5 b - - 5 3`.

The rook goes to the c-file, steps farther from Black's rank, then mates on the first rank. Each of those steps was the only permitted move.

## Game 2 — prepare the connection, then a full climb

White king e4, rook a8, Black king d6. The rook cannot reach a square next to the king in one move, so 1.4 is the first rule that applies. Black then runs toward the h-file under the distance policy. The line passes phases one, two, three, and five. Phase four's entry is tested and fails because the target cage is already there.

Start `R7/8/3k4/8/4K3/8/8/8 w - - 0 1`.

- White 1. FEN `R7/8/3k4/8/4K3/8/8/8 w - - 0 1`. Memory `('enter', 1, None, None, None, None)`. Move `a8a3`, rule 1.4. Permitted: `a8a3`, `a8a4`, `a8a5`, `a8d8`, `a8e8`, `a8f8`.
  Black `d6e7` (6 legal).
- White 2. FEN `8/4k3/8/8/4K3/R7/8/8 w - - 2 2`. Memory `('rules', 1, '1.1', None, None, None)`. Move `a3d3`, rule 1.3. Permitted: `a3d3`, `a3e3`, `a3f3`.
  Black `e7f8` (5 legal).
- White 3. FEN `5k2/8/8/8/4K3/3R4/8/8 w - - 4 3`. Memory `('enter', 2, None, None, None, None)`. Move `d3d5`, rule 2.2. Only permitted move.
  Black `f8g8` (5 legal).
- White 4. FEN `6k1/8/8/3R4/4K3/8/8/8 w - - 6 4`. Memory `('enter', 3, None, None, None, None)`. Move `d5f5`, rule 3.1. Only permitted move. The rook travels two squares.
  Black `g8h8` (3 legal).
- White 5. FEN `7k/8/8/5R2/4K3/8/8/8 w - - 8 5`. Memory `('rules', 3, '3.1', None, None, None)`. Move `e4e5`, rule 3.3. Permitted: `e4e5`, `e4f4`.
  Black `h8h7` (3 legal).
- White 6. FEN `8/7k/8/4KR2/8/8/8/8 w - - 10 6`. Memory `('rules', 3, '3.1', None, None, None)`. Move `f5f6`, rule 3.1. Only permitted move.
  Black `h7h8` (3 legal).
- White 7. FEN `7k/8/5R2/4K3/8/8/8/8 w - - 12 7`. Memory `('rules', 3, '3.1', None, None, None)`. Move `e5e6`, rule 3.3. Permitted: `e5e6`, `e5f5`.
  Black `h8h7` (3 legal).
- White 8. FEN `8/7k/4KR2/8/8/8/8/8 w - - 14 8`. Memory `('rules', 3, '3.1', None, None, None)`. Move `e6f7`, rule 3.2, step 1. Only permitted move.
  Black `h7h8` (1 legal).
- White 9. FEN `7k/5K2/5R2/8/8/8/8/8 w - - 16 9`. Memory `('man', 3, '3.2', 2, '3.2', None)`. Move `f6g6`, rule 3.2, step 2. Only permitted move.
  Black `h8h7` (1 legal).
- White 10. FEN `8/5K1k/6R1/8/8/8/8/8 w - - 18 10`. Memory `('enter', 4, None, None, None, None)`. Move `g6f6`, rule 5.F2, step 1. Only permitted move.
  Black `h7h8` (1 legal).
- White 11. FEN `7k/5K2/5R2/8/8/8/8/8 w - - 20 11`. Memory `('man', 5, '5.F2', 2, '5.F2', ('g6', 'f7', 'F'))`. Move `f6h6`, rule 5.F2, step 2.
  Checkmate. Final FEN `7k/5K2/7R/8/8/8/8/8 b - - 21 11`.

After `f6g6` the position is already the target cage for corner h8 (rook g6, king f7). Black's reply leaves that cage in place, with the king on h7. Phase four's entry fails, and phase five plays the file waiting move and mates. The 3.3 ties are the explicit "either move may be chosen." Least UCI took the move along the file.

## Game 3 — long central defence

White king e1, rook a1, Black king d5. The rook can connect at once, so this is 1.3 rather than 1.4, and Black is met in the centre. The same resisting policy produces a longer climb, with the 3.3 choice repeated as the kings walk up the board. Seventeen White moves.

Start `8/8/8/3k4/8/8/8/R3K3 w - - 0 1`.

- White 1. FEN `8/8/8/3k4/8/8/8/R3K3 w - - 0 1`. Memory `('enter', 1, None, None, None, None)`. Move `a1d1`, rule 1.3. Only permitted move.
  Black `d5e6` (6 legal).
- White 2. FEN `8/8/4k3/8/8/8/8/3RK3 w - - 2 2`. Memory `('enter', 2, None, None, None, None)`. Move `d1d2`, rule 2.2. Only permitted move.
  Black `e6f7` (5 legal).
- White 3. FEN `8/5k2/8/8/8/8/3R4/4K3 w - - 4 3`. Memory `('enter', 3, None, None, None, None)`. Move `d2e2`, rule 3.1. Only permitted move.
  Black `f7g8` (5 legal).
- White 4. FEN `6k1/8/8/8/8/8/4R3/4K3 w - - 6 4`. Memory `('rules', 3, '3.1', None, None, None)`. Move `e2f2`, rule 3.1. Only permitted move.
  Black `g8h8` (3 legal).
- White 5. FEN `7k/8/8/8/8/8/5R2/4K3 w - - 8 5`. Memory `('rules', 3, '3.1', None, None, None)`. Move `e1e2`, rule 3.3. Permitted: `e1e2`, `e1f1`.
  Black `h8g8` (3 legal).
- White 6. FEN `6k1/8/8/8/8/8/4KR2/8 w - - 10 6`. Memory `('rules', 3, '3.1', None, None, None)`. Move `f2f3`, rule 3.1. Only permitted move.
  Black `g8h8` (3 legal).
- White 7. FEN `7k/8/8/8/8/5R2/4K3/8 w - - 12 7`. Memory `('rules', 3, '3.1', None, None, None)`. Move `e2e3`, rule 3.3. Permitted: `e2e3`, `e2f2`.
  Black `h8g8` (3 legal).
- White 8. FEN `6k1/8/8/8/8/4KR2/8/8 w - - 14 8`. Memory `('rules', 3, '3.1', None, None, None)`. Move `f3f4`, rule 3.1. Only permitted move.
  Black `g8h8` (3 legal).
- White 9. FEN `7k/8/8/8/5R2/4K3/8/8 w - - 16 9`. Memory `('rules', 3, '3.1', None, None, None)`. Move `e3e4`, rule 3.3. Permitted: `e3e4`, `e3f3`.
  Black `h8g8` (3 legal).
- White 10. FEN `6k1/8/8/8/4KR2/8/8/8 w - - 18 10`. Memory `('rules', 3, '3.1', None, None, None)`. Move `f4f5`, rule 3.1. Only permitted move.
  Black `g8h8` (3 legal).
- White 11. FEN `7k/8/8/5R2/4K3/8/8/8 w - - 20 11`. Memory `('rules', 3, '3.1', None, None, None)`. Move `e4e5`, rule 3.3. Permitted: `e4e5`, `e4f4`.
  Black `h8h7` (3 legal).
- White 12. FEN `8/7k/8/4KR2/8/8/8/8 w - - 22 12`. Memory `('rules', 3, '3.1', None, None, None)`. Move `f5f6`, rule 3.1. Only permitted move.
  Black `h7h8` (3 legal).
- White 13. FEN `7k/8/5R2/4K3/8/8/8/8 w - - 24 13`. Memory `('rules', 3, '3.1', None, None, None)`. Move `e5e6`, rule 3.3. Permitted: `e5e6`, `e5f5`.
  Black `h8h7` (3 legal).
- White 14. FEN `8/7k/4KR2/8/8/8/8/8 w - - 26 14`. Memory `('rules', 3, '3.1', None, None, None)`. Move `e6f7`, rule 3.2, step 1. Only permitted move.
  Black `h7h8` (1 legal).
- White 15. FEN `7k/5K2/5R2/8/8/8/8/8 w - - 28 15`. Memory `('man', 3, '3.2', 2, '3.2', None)`. Move `f6g6`, rule 3.2, step 2. Only permitted move.
  Black `h8h7` (1 legal).
- White 16. FEN `8/5K1k/6R1/8/8/8/8/8 w - - 30 16`. Memory `('enter', 4, None, None, None, None)`. Move `g6f6`, rule 5.F2, step 1. Only permitted move.
  Black `h7h8` (1 legal).
- White 17. FEN `7k/5K2/5R2/8/8/8/8/8 w - - 32 17`. Memory `('man', 5, '5.F2', 2, '5.F2', ('g6', 'f7', 'F'))`. Move `f6h6`, rule 5.F2, step 2.
  Checkmate. Final FEN `7k/5K2/7R/8/8/8/8/8 b - - 33 17`.

The phase-four skip is the same situation as in game 2. The repeated 3.3 pairs are real choices; least UCI kept the king on the e-file until `e6f7`.

## Game 4 — one-rank cage along the edge

White king f2, rook e2, Black king c1. They are connected. The rectangle a1–e2 is a valid one-rank cage, and the pieces are not yet on c2 and b3, so phase four starts on the rank track and stores locks `c2` and `b3`. Black is kept on the first rank by the edge policy. On the first two Black turns there were two legal moves; after that, one.

Start `8/8/8/8/8/8/4RK2/2k5 w - - 0 1`.

- White 1. FEN `8/8/8/8/8/8/4RK2/2k5 w - - 0 1`. Memory `('enter', 1, None, None, None, None)`. Move `f2e3`, rule 4.R4. Only permitted move. The king is on the rook's rank, so this is the diagonal bullet.
  Black `c1b1` (2 legal).
- White 2. FEN `8/8/8/8/8/4K3/4R3/1k6 w - - 2 2`. Memory `('rules', 4, '4.R1', None, None, ('c2', 'b3', 'R'))`. Move `e2d2`, rule 4.R1. Only permitted move.
  Black `b1a1` (2 legal).
- White 3. FEN `8/8/8/8/8/4K3/3R4/k7 w - - 4 3`. Memory `('rules', 4, '4.R1', None, None, ('c2', 'b3', 'R'))`. Move `e3d3`, rule 4.R4. Only permitted move. One square along the lock rank toward b3.
  Black `a1b1` (1 legal).
- White 4. FEN `8/8/8/8/8/3K4/3R4/1k6 w - - 6 4`. Memory `('rules', 4, '4.R1', None, None, ('c2', 'b3', 'R'))`. Move `d2c2`, rule 4.R1. Only permitted move. The rook arrives on the rook lock.
  Black `b1a1` (1 legal).
- White 5. FEN `8/8/8/8/8/3K4/2R5/k7 w - - 8 5`. Memory `('rules', 4, '4.R1', None, None, ('c2', 'b3', 'R'))`. Move `d3c3`, rule 4.R4. Only permitted move.
  Black `a1b1` (1 legal).
- White 6. FEN `8/8/8/8/8/2K5/2R5/1k6 w - - 10 6`. Memory `('rules', 4, '4.R1', None, None, ('c2', 'b3', 'R'))`. Move `c3b3`, rule 4.R2. Only permitted move. The king steps onto the king lock.
  Black `b1a1` (1 legal).
- White 7. FEN `8/8/8/8/8/1K6/2R5/k7 w - - 12 7`. Memory `('rules', 5, '5.R1', None, None, ('c2', 'b3', 'R'))`. Move `c2c1`, rule 5.R1.
  Checkmate. Final FEN `8/8/8/8/8/1K6/8/k1R5 b - - 13 7`.

Black's reply to 4.R2 put the king in the corner, so 5.R1 mates at once. The stored locks stay `c2`, `b3`, `R` from the second White move through the mate.

## Game 5 — one-file cage on the a-file

White king c5, rook b5, Black king a2. Connected, valid one-file cage toward a1, not yet the target (locks `b3` and `c2`). Phase four uses the file track. Black's distance policy oscillates on the a-file and finishes in the corner.

Start `8/8/8/1RK5/8/8/k7/8 w - - 0 1`.

- White 1. FEN `8/8/8/1RK5/8/8/k7/8 w - - 0 1`. Memory `('enter', 1, None, None, None, None)`. Move `b5b4`, rule 4.F1. Only permitted move.
  Black `a2a1` (2 legal).
- White 2. FEN `8/8/8/2K5/1R6/8/8/k7 w - - 2 2`. Memory `('rules', 4, '4.F1', None, None, ('b3', 'c2', 'F'))`. Move `c5c4`, rule 4.F4. Only permitted move. One square along the lock file toward c2.
  Black `a1a2` (1 legal).
- White 3. FEN `8/8/8/8/1RK5/8/k7/8 w - - 4 3`. Memory `('rules', 4, '4.F1', None, None, ('b3', 'c2', 'F'))`. Move `b4b3`, rule 4.F1. Only permitted move. The rook arrives on the rook lock.
  Black `a2a1` (1 legal).
- White 4. FEN `8/8/8/8/2K5/1R6/8/k7 w - - 6 4`. Memory `('rules', 4, '4.F1', None, None, ('b3', 'c2', 'F'))`. Move `c4c3`, rule 4.F4. Only permitted move.
  Black `a1a2` (1 legal).
- White 5. FEN `8/8/8/8/8/1RK5/k7/8 w - - 8 5`. Memory `('rules', 4, '4.F1', None, None, ('b3', 'c2', 'F'))`. Move `c3c2`, rule 4.F2. Only permitted move.
  Black `a2a1` (1 legal).
- White 6. FEN `8/8/8/8/8/1R6/2K5/k7 w - - 10 6`. Memory `('rules', 5, '5.F1', None, None, ('b3', 'c2', 'F'))`. Move `b3a3`, rule 5.F1.
  Checkmate. Final FEN `8/8/8/8/8/R7/2K5/k7 b - - 11 6`.

The locks stay `b3`, `c2`, `F` for the whole phase. Black is in the corner after the reply to 4.F2, so 5.F1 mates on the a-file.
