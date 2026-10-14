# Game 2: mate in 20, explained by phase

White **Kb1, Qa1**; Black **Kd2**. White to move.

White chooses the fastest moves permitted by the instructions; Black resists as long as possible. When the method permits a choice, the move shown is one optimizing choice, not an extra rule to memorize.

Quick check Q1 does not apply: Black is not in a corner.

| Phase | White moves |
| --- | --- |
| 1: build a valid cage | 1-2 |
| 2: bring the queen to knight distance | 3 |
| 3: reach the final cage | 4-15 |
| 4: reach the target band | 16-19 |
| 5: mate | 20 |

## Phase 1: build a valid cage

**Enter:** there is no valid cage.

**1.Qh8.** C1 cannot yet build a valid cage. The queen is already in a corner, so C2 does not apply. C3 permits Qh8, reaching a safe corner. We remain in phase one: a valid cage has not yet been built. Black replies 1...Kd3. On our next turn, check C1 again before considering another preparation move.

**2.Qc8.** C1 now supplies a move and takes priority over further preparation. Qc8 builds a valid cage (files c-h, ranks 1-8): Black is inside and our king is outside. The phase-one goal is reached, so leave phase one. There is no final cage and the queen is not at knight distance: phase two is next. After 2...Ke4, the queen is still not at knight distance, so our next move belongs to phase two.

## Phase 2: bring the queen to knight distance

**Enter:** we have a valid cage, no final cage, and the queen is not at knight distance.

**3.Qc5.** L1 permits Qc5: the queen reaches knight distance from Black on e4 without crossing his rank or file. L2 is unnecessary. The phase-two goal is reached immediately after our queen move; leave phase two and enter phase three before Black replies. Black replies 3...Kf4, leaving knight distance. We remain in phase three; we do not return to phase two.

## Phase 3: reach the final cage

**Enter:** phase two reached knight distance on our previous queen move. Black has since stepped out of it, but we remember completing phase two.

On each turn check the rules in order: build the final cage (H1), invert if its conditions hold (H2), follow (H3), otherwise move the king (H4). Every move must keep the cage valid.

| Black on | Queen before our move | Our move | Decision |
| --- | --- | --- | --- |
| f4 | c5 | 4.Qd5 | H3: Restore knight distance |
| g4 | d5 | 5.Qe5 | H3: Restore knight distance |
| f3 | e5 | 6.Qd4 | H3: Move to the other knight-distance square |
| e2 | d4 | 7.Qc3 | H3: Move to the other knight-distance square |
| d1 | c3 | 8.Kb2 | H4: No valid queen follow; keep king distance |
| e2 | c3 | 9.Qd4 | H3: Move to the other knight-distance square |
| f3 | d4 | 10.Qe5 | H3: Move to the other knight-distance square |
| g4 | e5 | 11.Qf6 | H3: Move to the other knight-distance square |
| h5 | f6 | 12.Qg7 | H3: Move to the other knight-distance square |
| h4 | g7 | 13.Qg6 | H3: Restore knight distance |
| h3 | g6 | 14.Qg5 | H3: Restore knight distance |
| h2 | g5 | 15.Qg4 | H1: Build the final cage; leave phase three |

**8.Kb2.** H1 and H2 do not apply. The alternative knight-distance move Qb2 would put our king inside the queen's rectangle, so it does not keep a valid cage and H3 supplies no move. H4 requires Kb2. No legal step outside the cage reduces Manhattan distance, so we use the fallback: king distance stays two. Manhattan distance actually rises from two to three. Remain in phase three.

**15.Qg4.** H1 now applies and takes priority: Qg4 builds the final cage. Black is confined to h1 and h2. Stop following with the queen. The phase-three goal is reached; leave phase three. Our king is not yet on the target band f1/f2/f3, so enter phase four.

Notice that H3 can move the queen even when she is already at knight distance. A king move is used only when the earlier queen rules supply no move. All Follow moves in this line keep a valid cage and cross neither Black's rank nor his file.

## Phase 4: reach the target band

**Enter:** the final cage is ready, but our king is outside its target band. Keep the queen on g4; Black alternates between h1 and h2. The target band is f1/f2/f3.

**16.Kc1.** Keep the queen on g4. F1 cannot reach the band in one step yet. F2 permits Kc1, staying outside the cage and reducing king distance to the nearest band square from 4 to 3. Remain in phase four.

**17.Kd1.** Keep the queen on g4. F1 cannot reach the band in one step yet. F2 permits Kd1, staying outside the cage and reducing king distance to the nearest band square from 3 to 2. Remain in phase four.

**18.Ke1.** Keep the queen on g4. F1 cannot reach the band in one step yet. F2 permits Ke1, staying outside the cage and reducing king distance to the nearest band square from 2 to 1. Remain in phase four.

**19.Kf1.** F1 permits Kf1, stepping onto f1, a square of the target band. The phase-four goal is reached; leave phase four and enter phase five. The queen has stayed on g4 throughout the king march.

## Phase 5: mate

**Enter:** the final cage is ready and our king has reached f1 in the target band.

**20.Qg1#.** The final cage is present and our king is on f1 in the target band. M1 permits Qg1#: our king protects the queen, which gives check and covers the remaining escapes. Checkmate ends phase five.

## Complete game

```pgn
[SetUp "1"]
[FEN "8/8/8/8/8/8/3k4/QK6 w - - 0 1"]
[Result "1-0"]

1. Qh8 Kd3 2. Qc8 Ke4 3. Qc5 Kf4 4. Qd5 Kg4 5. Qe5 Kf3 6. Qd4 Ke2 7. Qc3 Kd1 8.
Kb2 Ke2 9. Qd4 Kf3 10. Qe5 Kg4 11. Qf6 Kh5 12. Qg7 Kh4 13. Qg6 Kh3 14. Qg5 Kh2
15. Qg4 Kh1 16. Kc1 Kh2 17. Kd1 Kh1 18. Ke1 Kh2 19. Kf1 Kh1 20. Qg1# 1-0
```

[PGN with the explanations in move comments](walkthrough-2.pgn).

The phase decisions, cage validity, distances, legal moves and final mate were checked against the independent instruction functions.
