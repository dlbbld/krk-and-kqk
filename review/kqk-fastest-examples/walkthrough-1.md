# Game 1: mate in 21, explained by phase

White **Ka1, Qh3**; Black **Kc2**. White to move.

White chooses the fastest moves permitted by the instructions; Black resists as long as possible. When the method permits a choice, the move shown is one optimizing choice, not an extra rule to memorize.

Quick check Q1 does not apply: Black is not in a corner.

| Phase | White moves |
| --- | --- |
| 1: build a valid cage | 1-2 |
| 2: bring the queen to knight distance | 3 |
| 3: reach the final cage | 4-15 |
| 4: reach the target band | 16-20 |
| 5: mate | 21 |

## Phase 1: build a valid cage

**Enter:** there is no valid cage.

**1.Qh1.** C1 cannot yet build a valid cage. The queen is on an empty edge line, so C2 does not apply. C3 permits Qh1, reaching a safe corner. We remain in phase one: a valid cage has not yet been built. Black replies 1...Kc3. On our next turn, check C1 again before considering another preparation move.

**2.Qb7.** C1 now supplies a move and takes priority over further preparation. Qb7 builds a valid cage (files b-h, ranks 1-7): Black is inside and our king is outside. The phase-one goal is reached, so leave phase one. There is no final cage and the queen is not at knight distance: phase two is next. After 2...Kd3, the queen is still not at knight distance, so our next move belongs to phase two.

## Phase 2: bring the queen to knight distance

**Enter:** we have a valid cage, no final cage, and the queen is not at knight distance.

**3.Qb4.** L1 permits Qb4: the queen reaches knight distance from Black on d3 without crossing his rank or file. L2 is unnecessary. The phase-two goal is reached immediately after our queen move; leave phase two and enter phase three before Black replies. Black replies 3...Ke3, leaving knight distance. We remain in phase three; we do not return to phase two.

## Phase 3: reach the final cage

**Enter:** phase two reached knight distance on our previous queen move. Black has since stepped out of it, but we remember completing phase two.

On each turn check the rules in order: build the final cage (H1), invert if its conditions hold (H2), follow (H3), otherwise move the king (H4). Every move must keep the cage valid.

| Black on | Queen before our move | Our move | Decision |
| --- | --- | --- | --- |
| e3 | b4 | 4.Qc4 | H3: Restore knight distance |
| d2 | c4 | 5.Qb3 | H3: Move to the other knight-distance square |
| c1 | b3 | 6.Ka2 | H4: No valid queen follow; keep king distance |
| d2 | b3 | 7.Qc4 | H3: Move to the other knight-distance square |
| e3 | c4 | 8.Qd5 | H3: Move to the other knight-distance square |
| f4 | d5 | 9.Qe6 | H3: Move to the other knight-distance square |
| g5 | e6 | 10.Qf7 | H3: Move to the other knight-distance square |
| h6 | f7 | 11.Qg8 | H3: Move to the other knight-distance square |
| h5 | g8 | 12.Qg7 | H3: Restore knight distance |
| h4 | g7 | 13.Qg6 | H3: Restore knight distance |
| h3 | g6 | 14.Qg5 | H3: Restore knight distance |
| h2 | g5 | 15.Qg4 | H1: Build the final cage; leave phase three |

**6.Ka2.** H1 and H2 do not apply. The alternative knight-distance move Qa2 would put our king inside the queen's rectangle, so it does not keep a valid cage and H3 supplies no move. H4 requires Ka2. No legal step outside the cage reduces Manhattan distance, so we use the fallback: king distance stays two. Manhattan distance actually rises from two to three. Remain in phase three.

**12.Qg7.** The queen is on an edge before 12.Qg7, but Black is not at knight distance. Therefore this is Follow (H3), not Invert (H2).

**15.Qg4.** H1 now applies and takes priority: Qg4 builds the final cage. Black is confined to h1 and h2. Stop following with the queen. The phase-three goal is reached; leave phase three. Our king is not yet on the target band f1/f2/f3, so enter phase four.

Notice that H3 can move the queen even when she is already at knight distance. A king move is used only when the earlier queen rules supply no move. All Follow moves in this line keep a valid cage and cross neither Black's rank nor his file.

## Phase 4: reach the target band

**Enter:** the final cage is ready, but our king is outside its target band. Keep the queen on g4; Black alternates between h1 and h2. The target band is f1/f2/f3.

**16.Kb1.** Keep the queen on g4. F1 cannot reach the band in one step yet. F2 permits Kb1, staying outside the cage and reducing king distance to the nearest band square from 5 to 4. Remain in phase four.

**17.Kc1.** Keep the queen on g4. F1 cannot reach the band in one step yet. F2 permits Kc1, staying outside the cage and reducing king distance to the nearest band square from 4 to 3. Remain in phase four.

**18.Kd1.** Keep the queen on g4. F1 cannot reach the band in one step yet. F2 permits Kd1, staying outside the cage and reducing king distance to the nearest band square from 3 to 2. Remain in phase four.

**19.Ke1.** Keep the queen on g4. F1 cannot reach the band in one step yet. F2 permits Ke1, staying outside the cage and reducing king distance to the nearest band square from 2 to 1. Remain in phase four.

**20.Kf1.** F1 permits Kf1, stepping onto f1, a square of the target band. The phase-four goal is reached; leave phase four and enter phase five. The queen has stayed on g4 throughout the king march.

## Phase 5: mate

**Enter:** the final cage is ready and our king has reached f1 in the target band.

**21.Qg2#.** The final cage is present and our king is on f1 in the target band. M1 permits Qg2#: our king protects the queen, which gives check and covers the remaining escapes. Checkmate ends phase five.

## Complete game

```pgn
[SetUp "1"]
[FEN "8/8/8/8/8/7Q/2k5/K7 w - - 0 1"]
[Result "1-0"]

1. Qh1 Kc3 2. Qb7 Kd3 3. Qb4 Ke3 4. Qc4 Kd2 5. Qb3 Kc1 6. Ka2 Kd2 7. Qc4 Ke3 8.
Qd5 Kf4 9. Qe6 Kg5 10. Qf7 Kh6 11. Qg8 Kh5 12. Qg7 Kh4 13. Qg6 Kh3 14. Qg5 Kh2
15. Qg4 Kh1 16. Kb1 Kh2 17. Kc1 Kh1 18. Kd1 Kh2 19. Ke1 Kh1 20. Kf1 Kh2 21.
Qg2# 1-0
```

[PGN with the explanations in move comments](walkthrough-1.pgn).

The phase decisions, cage validity, distances, legal moves and final mate were checked against the independent instruction functions.
