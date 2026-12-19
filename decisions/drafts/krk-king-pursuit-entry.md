# King-Pursuit direction and formation proposal

**Experiment for Daniel’s review.** The starting point is the existing [King-Pursuit study](../../docs/methods/krk-king-pursuit-method.md), inspired by the coordinated rook and king play in Jesús de la Villa’s Ending 6.

## Proposed direction rule

1. Take mate in one when available at the start.
2. Choose an edge nearest to Black’s king. That is the pushing edge. View it as the top of the board. The rook wall can be on either side, so each edge has two orientations.
3. Among the remaining orientations, prefer ones in which the rook is strictly to Black’s left. If still tied, prefer ones in which our king is strictly to Black’s left. Either remaining orientation is allowed. Keep it through the game.

This direction choice can be made at the board. The orientation fixes which side the rook uses and which way our king advances. The preparation choices below still require calculation.

## Proposed formation and preparation

On White’s turn, the formation has Black strictly above and to the right of the rook. Our king is on Black’s file, exactly two ranks below Black, and on or above the rook’s rank. The active priorities from the prototype must mate from that position under all their allowed choices and every Black reply. There are 567 such formations in the normalized orientation. The admissibility condition matters because the study only established the active priorities for the positions it reached.

A player with the experimental move table would use the following order.

1. If the formation has been reached, switch to the study’s active priorities.
2. Otherwise, compare the non-mating legal moves that avoid stalemate and immediate rook capture. Keep the ones that force the formation and minimize the largest number of White moves to mate under all replies. Each continuation is evaluated with the same rule, and with the active priorities once it reaches the formation. Ties are allowed.
3. After Black’s reply, look for the formation again. Every permitted preparation move strictly decreases the worst-case remaining mate distance in the table, so there is no waiting cycle.

The table was computed backwards. The certified formation positions start with their measured active mate lengths. For a preparation move, take one plus the largest value after any legal Black reply. Give a position the least such value. A separate calculation substitutes zero at the formation and minimizes preparation length first. It usually takes longer to mate.

## Results

All 175,168 legal White-to-move KRK placements with no castling rights were included. The table below assumes a fresh halfmove clock. In 1,512 starts the initial mate-in-one rule ends play. The solver also checked forced entry without mating first at all 175,168 placements, including those with mate in one, in all eight orientations.

| Move choice while preparing | Direction | Max preparation | Max to mate | Mean worst-case moves to mate |
| --- | --- | ---: | ---: | ---: |
| Minimize moves to mate through formation | Nearest edge | 20 | 21 | 11.806197 |
| Minimize moves to mate through formation | Compare all orientations by mate length | 19 | 20 | 11.060924 |
| Minimize moves to formation, then moves to mate | Nearest edge | 19 | 37 | 16.149091 |
| Minimize moves to formation, then moves to mate | Compare all orientations by formation length, then mate length | 17 | 35 | 15.471753 |

The strict control admits a formation only while Black is still off the pushing edge. Comparing all eight orientations and minimizing moves to mate under this restriction covers every start and has a maximum of 27 White moves. This measures a route that reaches the formation while Black still has room to be pushed.

In the original position (White Kb4, Rb1 against Black Kd5), the a-file and rank eight tie as nearest edges with the rook and king on the preferred side in their respective orientations. The rank-eight route can start **1.Rb3** and force mate in **17**, and the a-file route starts **1.Re1** and forces mate in **15**. The recovered study had a 27-move bound from that position.

## Still open for a player

I tried ranking preparation moves geometrically. The test gives preference to moves that create the formation, then guarded rook moves that preserve the rectangle, then king steps inside the rectangle. It uses rectangle size and distance to the opposition square to rank candidates. That rule fails from **167,456** starts even when allowed to pick its best orientation. One example is White Ka1 and Rb1 against Black Kc2. This was a test of that particular priority list.

The nearest-edge rule is ready to try on a board. Preparation is a complete computational reference. The remaining design work is to replace the table’s preparation choices and the set of certified formations with rules a player can apply directly. For the reference I would keep nearest edge and optimize mate through the formation, since comparing all eight orientations adds calculation for one move of improvement in the worst case.

## Reproduce

The [solver](../evidence/krk-king-pursuit-entry/entry.rs) is pinned at [`4e8c6a91cbb051859f32fcb70f15b9d28000db93`](https://github.com/dlbbld/krk-and-kqk/commit/4e8c6a91cbb051859f32fcb70f15b9d28000db93). It uses the repository’s KRK move generator. The active rule check reproduces the recovered 21-move result from the Black-to-move active study position. Separate forward checks verify the table against the legal replies and check the maximum over all allowed active choices. Neither the ordinary study command nor the released methods use the solver.

From the repository root in a shell with Rust installed:

```sh
rustc --edition 2024 -O decisions/evidence/krk-king-pursuit-entry/entry.rs -o /tmp/krk-king-pursuit-entry
/tmp/krk-king-pursuit-entry
/tmp/krk-king-pursuit-entry '8/8/8/3k4/1K6/8/8/1R6 w - - 0 1'
```

The FEN argument displays the transformed board, the entry and mating lengths, and the qualifying first moves for each orientation. The moves use the original board coordinates. See the [WSL run](../evidence/krk-king-pursuit-entry/results.txt).
