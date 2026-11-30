# Exhaustive Measurement Report: KQK Knight Follow

## Summary Table

| Indicator | Result |
| --- | --- |
| Legal starting positions examined | 144508 |
| Starts that mate under every choice and reply | 144508 |
| Maximum L(s) | 31 |
| Mean L(s), each start weighted once, to nine decimals | 14.381792012 |
| States reached (board together with remembered state) | 159548 (resolved phase/entry rule); 285496 (post-reply directive); 288336 (pre-reply directive) |
| Failure types and number of affected starts | None (0 affected starts) |
| Instruction-gap results, rules and affected starts | None (0 results, 0 affected starts) |
| Rules marked as one-move rules that gave no move or several | None (0 occurrences across all reachable states) |
| Moves that end the game under a rule whose text requires a Black reply and a continuation | None (0 occurrences; only rules 0.1, 1.2 and 4.1 ever give checkmate) |
| Threefold repetition possible? | No (0 boards repeat even twice on either White's turn or Black's turn) |
| Exhaustive run complete? | Yes |

---

## Derivation of the Number of Legal Starting Positions

A legal KQK position with White to move and half-move clock zero consists of three distinct squares $(wk, wq, bk) \in \{0,\dots,63\}^3$ for White's king, White's queen, and Black's king such that:

1. **Kings are not adjacent** ($\max(|f(wk)-f(bk)|, |r(wk)-r(bk)|) > 1$):
   - If $wk$ is on one of the $4$ corner squares, it excludes $4$ squares ($wk$ and $3$ neighbours), leaving $64 - 4 = 60$ squares for $bk$: $4 \times 60 = 240$ king pairs.
   - If $wk$ is on one of the $24$ non-corner edge squares, it excludes $6$ squares, leaving $64 - 6 = 58$ squares for $bk$: $24 \times 58 = 1{,}392$ king pairs.
   - If $wk$ is on one of the $36$ interior squares, it excludes $9$ squares, leaving $64 - 9 = 55$ squares for $bk$: $36 \times 55 = 1{,}980$ king pairs.
   - Total valid $(wk, bk)$ king placements: $240 + 1{,}392 + 1{,}980 = 3{,}612$.
   - Placing $wq$ on any of the remaining $62$ squares gives $3{,}612 \times 62 = 223{,}944$ three-piece placements without adjacent kings.
2. **Black's king is not in check** (since it is White to move):
   - Because the kings are not adjacent, Black's king is in check if and only if $wq$ attacks $bk$ along a rank, file, or diagonal without $wk$ standing strictly between $wq$ and $bk$.
   - Across the $223{,}944$ placements, $wq$ attacks $bk$ in $79{,}436$ placements.
   - Subtracting those gives $223{,}944 - 79{,}436 = \mathbf{144{,}508}$ legal starting positions.

---

## Breakdown of States Reached and Distribution of $L(s)$

### States Reached by Remembered-State Representation

Depending on the granularity at which the player's remembered state is recorded on White's turn, the number of reachable `(board, remembered_state)` pairs across all permitted games from all $144{,}508$ starts is:

- **Resolved phase / entry rule on White's turn** (`0.1`, `1.1`, `2.1`, `3.1`, `4.1`, corresponding to entering or continuing in Phase 0, 1, 2, 3, or 4): **`159,548`** states across `144,508` unique White-to-move boards (`129,468` boards reached under 1 entry rule, and `15,040` boards reached under 2 entry rules: `96` under `{0.1, 2.1}`, `24` under `{0.1, 4.1}`, and `14,920` under `{2.1, 3.1}`).
- **Initial `start` marker vs. resolved entry rule on subsequent turns** (`start` at move 1; `1.1`, `2.1`, `3.1`, `4.1` at moves $\ge 2$): **`233,640`** states.
- **Post-reply transition directive before checking phase entry conditions** (`start`, `continue_1.1`, `proceed_phase_2`, `continue_2.1`, `proceed_phase_3`, `continue_3.1`, `continue_4.1`): **`285,496`** states.
- **Pre-reply continuation directive held across Black's move** (also distinguishing `after_1.2` and `after_2.2` prior to inspecting Black's reply): **`288,336`** states.
- *(If Black-to-move positions after White's move are also counted: `79,312` unique Black-to-move boards, or `111,264` Black-to-move `(board, next_directive)` pairs.)*

### Mean and Sum of $L(s)$

- Sum of $L(s)$ over all $144{,}508$ legal starts: $\sum_{s} L(s) = 2{,}078{,}284$.
- Mean $L(s)$: $\frac{2{,}078{,}284}{144{,}508} \approx \mathbf{14.381792012}$.
- Maximum $L(s)$: $\mathbf{31}$ White moves (matching the 31-move figure in `companion/companion.md`).

---

## Witnesses for Failures, Gaps, One-Move Anomalies, and Continuation Anomalies

- **Failures**: `0` affected starts. Every legal start terminates in checkmate under every permitted White choice and every legal Black reply. No queen loss, stalemate, illegal move, or non-terminating play occurs.
- **Instruction-gap results**: `0` affected starts. At every reachable state, the method determines a non-empty set of legal candidate moves.
- **One-move rules (`*`) giving no move or several**: `0` occurrences. In every reachable state where rule `0.1`, `3.1`, `3.2`, `3.3`, `4.1`, `4.2`, `4.3`, or `4.4` is checked and its condition holds, the rule permits **exactly one** legal move.
- **Moves ending the game under a rule requiring a Black reply and a continuation**: `0` occurrences. Across the entire reachable game tree, checkmate is delivered exclusively by rules `0.1`, `1.2`, and `4.1`, all three of which explicitly state that the move ends the game (`0.1`: *"This is mate"*; `1.2`: *"If this move gives checkmate, the game is over"*; `4.1`: *"This is mate"*).
- **Board repetitions on White's or Black's turn**: `0` occurrences. Not only is threefold repetition impossible (`0` instances), no board position ever occurs even a **second** time (twofold repetition is `0` on White's turn and `0` on Black's turn) along any permitted game from any start.

---

## Longest Permitted Line ($L(s) = 31$ White Moves)

- **Starting FEN**: `8/8/8/8/8/7Q/2k5/K7 w - - 0 1` (White king `a1`, queen `h3`; Black king `c2`)

### Move-by-Move Line with Rules (SAN and UCI)

1. `1. Qh8 {1.3} Kd3` (`h3h8 {1.3} c2d3`) — *Note: `1. Qh1 {1.3}` also leads to a 31-move line.*
2. `2. Qh2 {1.1} Ke3` (`h8h2 {1.1} d3e3`)
3. `3. Qg2 {2.1} Kf4` (`h2g2 {2.1} e3f4`)
4. `4. Qh3 {3.4} Ke5` (`g2h3 {3.4} f4e5`)
5. `5. Qf3 {3.4} Kd4` (`h3f3 {3.4} e5d4`)
6. `6. Qe2 {3.4} Kc3` (`f3e2 {3.4} d4c3`)
7. `7. Kb1 {3.5} Kd4` (`a1b1 {3.5} c3d4`)
8. `8. Qf3 {3.4} Ke5` (`e2f3 {3.4} d4e5`)
9. `9. Qg4 {3.4} Kf6` (`f3g4 {3.4} e5f6`)
10. `10. Qh5 {3.4} Ke7` (`g4h5 {3.4} f6e7`)
11. `11. Qf5 {3.4} Kd6` (`h5f5 {3.4} e7d6`)
12. `12. Qe4 {3.4} Kc5` (`f5e4 {3.4} d6c5`)
13. `13. Qd3 {3.4} Kb4` (`e4d3 {3.4} c5b4`)
14. `14. Qc2 {3.4} Ka3` (`d3c2 {3.4} b4a3`)
15. `15. Ka1 {3.5} Kb4` (`b1a1 {3.5} a3b4`)
16. `16. Qd3 {3.4} Kc5` (`c2d3 {3.4} b4c5`)
17. `17. Qe4 {3.4} Kd6` (`d3e4 {3.4} c5d6`)
18. `18. Qf5 {3.4} Ke7` (`e4f5 {3.4} d6e7`)
19. `19. Qg6 {3.4} Kd8` (`f5g6 {3.4} e7d8`)
20. `20. Qe6 {3.4} Kc7` (`g6e6 {3.4} d8c7`)
21. `21. Qd5 {3.4} Kb6` (`e6d5 {3.4} c7b6`)
22. `22. Qc4 {3.4} Ka5` (`d5c4 {3.4} b6a5`)
23. `23. Qb3 {3.4} Ka6` (`c4b3 {3.4} a5a6`)
24. `24. Qb4 {3.4} Ka7` (`b3b4 {3.4} a6a7`)
25. `25. Qb5 {3.4} Ka8` (`b4b5 {3.4} a7a8`)
26. `26. Kb2 {4.4} Ka7` (`a1b2 {4.4} a8a7`)
27. `27. Kc3 {4.4} Ka8` (`b2c3 {4.4} a7a8`)
28. `28. Kc4 {4.2} Ka7` (`c3c4 {4.2} a8a7`)
29. `29. Kc5 {4.2} Ka8` (`c4c5 {4.2} a8a7`)
30. `30. Kc6 {4.2} Ka7` (`c5c6 {4.2} a8a7`)
31. `31. Qb7# {4.1}` (`b5b7# {4.1}`)

*(And starting with `1. Qh1 {1.3} Kd3 2. Qg2 {1.1} Ke3 3. Kb1 {3.5} Kf4 4. Qh3 {3.4} ...` as in `companion/games/kqk-knight-follow-illustrated-longest.pgn` also achieves $L(s) = 31$ White moves.)*

---

## Reproducible Commands

To compile and run the exhaustive measurement and regenerate `/work/per-start.tsv` and `/work/reached.tsv` within the memory limit:

```bash
g++ -O3 -std=c++17 /work/kqk_exhaustive.cpp -o /work/kqk_exhaustive
bash -c "ulimit -v 1100000 && /work/kqk_exhaustive"
```

To run the Python reference implementation and companion PGN verifier:

```bash
python3 /work/kqk_method.py
```
