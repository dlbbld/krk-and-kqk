# King-Pursuit from every starting position

**Replaced on 2026-12-25** by the [rules with rook cuts](../krk-king-pursuit-rook-cuts-2026-12-25.md).

**Working draft. Adopted by Daniel on 2026-12-15** as the King-Pursuit method for all starting positions. It extends the [basic method](krk-king-pursuit-basic-method.md) he adopted on 2026-12-14, which covered one starting position. Where the two differ, this page applies. The method starts from the idea in Jesús de la Villa's Ending 6. The [playing instructions](https://github.com/dlbbld/krk-and-kqk/blob/7925983f260cb198996e0d5a4248144e971393a1/docs/methods/krk-king-pursuit-method.md) state these rules in the form of the released methods.

White has a king and a rook, Black has only a king, and White moves first. The rules mate from all 175,168 such positions, within 39 White moves.

## The idea

The rook pushes Black's king from one side, and our king pushes from the other. First we set the pieces up, then we push until mate.

There are two kinds of push:

- **File push:** our king is below Black, and the rook pushes to the right, file by file.
- **Rank push:** our king is to the left of Black, and the rook pushes up, rank by rank.

The directions are described for pushing Black towards the top right corner, h8. For the other corners, turn or mirror the board: the corner is always the one on Black's side of the rook, by files and by ranks.

## Three placements to know

- **Opposition:** the kings face each other in a straight line with exactly one square between them. For a file push they stand on the same file, our king below. For a rank push they stand on the same rank, our king on the left.
- **Knight's distance:** our king stands a knight's move from Black. For a file push that is one file to the left and two ranks below; for a rank push, two files to the left and one rank below.
- **Rook behind the king:** the rook stands on the other side of our king from Black, both by files and by ranks. Going from the rook towards Black you pass our king's file and our king's rank. Black may stand on our king's file or rank; the rook may not.

No move may lose the rook or stalemate Black. If a step allows several moves, choose any of them.

## Part 1: Set up

Before the push has begun, play the first step that applies.

1. **Mate** if you can do it in one move.
2. **Start the push**, unless Black is in a corner.
   - If our king can move into the opposition and the rook is behind him after the move, play it. The king must not move back: for a file push he moves up, diagonally up to either side, or sideways to the right; for a rank push he moves right, diagonally right (up or down), or straight up.
   - If the kings already stand in opposition with the rook behind our king, the push has begun: play this move by Part 2.
3. **King off the edge.** If our king is on the edge of the board:
   - Move him off the edge, if the rook stays safe.
   - If he cannot, and he stands in a corner, step out of the corner along the edge, if the rook stays safe.
   - If he cannot do that either, move the rook. Look at the board with our king's edge at the bottom. Put the rook on the file beside Black's, on our king's side, at least three ranks above Black. If Black is on our king's file, either side will do. In a corner, either edge will do.
   - If no such square is available, move the rook as far from Black as possible, counting files plus ranks.
4. **Walk to Black.** This needs the rook behind our king. Of the king moves that keep the rook behind him, play one that ends nearest to a square a knight's move from Black, counting files plus ranks.
5. **Rook behind the king.** Move the rook behind our king, onto the square diagonally next to him.
6. **First half of that move.** If the rook cannot get there in one move, put it anywhere on the file next to our king, or anywhere on the rank next to him, on the side away from Black. If Black is on our king's file, the file on either side will do; the same goes for ranks.

## Part 2: Push

Once the push has begun, keep its direction until mate. Play the first rule that applies.

1. **Mate** if you can do it in one move.
2. **Corner.** If Black is in the corner you are pushing towards, move our king to the same knight's distance from him: two ranks below and one file to the left in a file push, two files to the left and one rank below in a rank push.
3. **Opposition.** Take the opposition with our king. He must not move back: in a file push he moves up, diagonally up to either side, or sideways to the right; in a rank push right, diagonally right (up or down), or straight up.
4. **Rook to the line beside Black.** In a file push, move the rook along its rank to the file directly left of Black. In a rank push, move it along its file to the rank directly below Black.
5. **Wait.** If the rook is already there, move it one square along that file (file push) or rank (rank push). It must stay below our king's rank in a file push, and left of our king's file in a rank push. If the rook is on the edge and has no such square, it steps level with our king.

## Examples

Each game shows the longest defence. The comments name the step of Part 1. The [saved games](../evidence/krk-king-pursuit-all-starts/games.pgn) contain these three and a longest game of 39 moves.

**Set-up and complete push.** White Kc3, Rh8; Black Kf6; White to move. After the set-up this is a file push: Black is driven towards file h.

```pgn
[FEN "7R/8/5k2/8/8/2K5/8/8 w - - 0 1"]

1. Rb8 { Step 6: line next to our king } 1... Ke6 2. Rb2 { Step 5: rook behind the king } 2... Kd5 3. Kd3 { Step 2: opposition, the push begins } 3... Kc5 4. Rb1 Kc6 5. Kc4 Kd6 6. Kd4 Kc6 7. Rb2 Kc7 8. Kc5 Kd7 9. Kd5 Kc7 10. Rb1 Kd7 11. Rc1 Ke7 12. Ke5 Kd7 13. Rc2 Ke7 14. Rd2 Kf7 15. Kf5 Ke7 16. Rd1 Kf7 17. Re1 Kg7 18. Kg5 Kf7 19. Re2 Kg7 20. Rf2 Kh7 21. Kh5 Kg7 22. Rf1 Kh7 23. Rg1 Kh8 24. Kg6 Kg8 25. Rf1 Kh8 26. Rf8# 1-0
```

**Walk to Black.** White Ke4, Rb4; Black Ka8; White to move. The game stops where the push begins.

```pgn
[FEN "k7/8/8/8/1R2K3/8/8/8 w - - 0 1"]

1. Rb3 { Step 6: line next to our king } 1... Ka7 2. Rf3 { Step 5: rook behind the king } 2... Kb6 3. Kd5 { Step 4: walk to Black } 3... Kb5 4. Rf4 { Step 2: already in opposition, the push begins } *
```

**King off the edge.** White Ka1, Rh5; Black Ka3; White to move. The game stops where the push begins.

```pgn
[FEN "8/8/8/7R/8/k7/8/K7 w - - 0 1"]

1. Kb1 { Step 3: out of the corner } 1... Kb3 2. Rh8 { Step 3: rook far from Black } 2... Kc3 3. Rb8 { Step 3: rook to the file beside Black } 3... Kd4 4. Kb2 { Step 3: king off the edge } 4... Kd5 5. Ra8 { Step 6: line next to our king } 5... Kc5 6. Ra1 { Step 5: rook behind the king } 6... Kb4 7. Ra2 { Step 2: already in opposition, the push begins } *
```

## What changes from the basic method

- Steps 3 to 6 of the set-up are new. Knight's distance, a separate rule before, is now the target of the walk in step 4.
- If the kings already stand in opposition, the push begins only with the rook behind our king.
- A push does not begin while Black is in a corner. With White Kg5, Rg6 and Black Kh8, the opposition move Kh6 would be stalemate.
- From the study start, White Kb4, Rb1 against Black Kd5, the mate still takes at most 26 moves. After 1.Rb3 Ke6 and 1.Rb3 Kd6 White first plays 2.Ra3, and the mate then takes up to 25 more moves instead of 20 and 23. The rules also allow 1.Ra1.

## Check

The [checker](../../tools/checks/krk_king_pursuit_all_starts.py) follows every move the rules permit and every legal Black reply, from all 175,168 legal positions with White to move and no castling rights.

| Result | Value |
| --- | ---: |
| Starts that always mate | 175,168 of 175,168 |
| Longest mate | 39 White moves |
| Mean of the longest mates | 24.99 |
| Positions without a rule move | 0 |

The mean takes, for each start, the number of White moves to mate with the longest defence and the slowest permitted choices.

A second program, written separately in Rust, gave the same number of moves for every start. An AI reader who saw only an earlier wording of these rules turned them into a program and also mated from every start. Six unclear phrases it named were then corrected; the corrected wording has not had a second independent reading.

From the repository root, with Python and `python-chess` installed:

```sh
python tools/checks/krk_king_pursuit_all_starts.py
```

It takes about a minute.
