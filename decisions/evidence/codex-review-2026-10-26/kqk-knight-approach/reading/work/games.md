# Five selected local games

These are chosen examples, not a sample supporting a population claim. All start with half-move clock zero. White uses the full candidate set returned by `method.select`, with Python `random.Random(seed)` choice from the sorted UCI set. Black maximizes king distance from the White king, then distance from the nearest edge, with seeded choice among tied replies. This is a stated local defensive policy, not optimal defence or an engine. `checks.json` retains every candidate and audit.

Memory notation: `cursor` is the next entry check or named-rule resume point. The decision memory records the resolved phase/rule start; the selecting rule can be later in that same ordered pass. Corner and final-cage table values are read from the position; last_white_knight records the K1 exit fact and need not remain true after Black replies.

## A — cage building and a central defender

Start: `8/8/8/8/3Q4/1k6/8/K7 w - - 0 1`. Seed: 17.

1. **Qf2** (`d4f2`), **C1**; Black **Kc4** (`b3c4`).
   - Before White: `8/8/8/8/3Q4/1k6/8/K7 w - - 0 1`
   - Required/resolved memory: `{"corner": null, "cursor": "rule:C1", "last_white_knight": null, "lock": null, "mating": null, "support": null}`
   - All candidates: `d4d2`, `d4f2`.
   - Skipped entry checks: ZA, ZB.

2. **Qe3** (`f2e3`), **K1**; Black **Kd5** (`c4d5`).
   - Before White: `8/8/8/8/2k5/8/5Q2/K7 w - - 2 2`
   - Required/resolved memory: `{"corner": "a8", "cursor": "rule:K1", "last_white_knight": null, "lock": null, "mating": null, "support": null}`
   - All candidates: `f2d2`, `f2e3`.

3. **Qf4** (`e3f4`), **F3**; Black **Ke6** (`d5e6`).
   - Before White: `8/8/8/3k4/8/4Q3/8/K7 w - - 4 3`
   - Required/resolved memory: `{"corner": "a8", "cursor": "rule:F1", "last_white_knight": true, "lock": null, "mating": null, "support": null}`
   - All candidates: `e3f4`.

4. **Qg5** (`f4g5`), **F3**; Black **Kd7** (`e6d7`).
   - Before White: `8/8/4k3/8/5Q2/8/8/K7 w - - 6 4`
   - Required/resolved memory: `{"corner": "a8", "cursor": "rule:F1", "last_white_knight": true, "lock": null, "mating": null, "support": null}`
   - All candidates: `f4g5`.

5. **Qe5** (`g5e5`), **F3**; Black **Kd8** (`d7d8`).
   - Before White: `8/3k4/8/6Q1/8/8/8/K7 w - - 8 5`
   - Required/resolved memory: `{"corner": "a8", "cursor": "rule:F1", "last_white_knight": true, "lock": null, "mating": null, "support": null}`
   - All candidates: `g5e5`, `g5f6`.

6. **Qe6** (`e5e6`), **F3**; Black **Kc7** (`d8c7`).
   - Before White: `3k4/8/8/4Q3/8/8/8/K7 w - - 10 6`
   - Required/resolved memory: `{"corner": "a8", "cursor": "rule:F1", "last_white_knight": true, "lock": null, "mating": null, "support": null}`
   - All candidates: `e5e6`.

7. **Qd5** (`e6d5`), **F3**; Black **Kc8** (`c7c8`).
   - Before White: `8/2k5/4Q3/8/8/8/8/K7 w - - 12 7`
   - Required/resolved memory: `{"corner": "a8", "cursor": "rule:F1", "last_white_knight": true, "lock": null, "mating": null, "support": null}`
   - All candidates: `e6d5`.

8. **Qd6** (`d5d6`), **F3**; Black **Kb7** (`c8b7`).
   - Before White: `2k5/8/8/3Q4/8/8/8/K7 w - - 14 8`
   - Required/resolved memory: `{"corner": "a8", "cursor": "rule:F1", "last_white_knight": true, "lock": null, "mating": null, "support": null}`
   - All candidates: `d5d6`.

9. **Qc5** (`d6c5`), **F3**; Black **Ka8** (`b7a8`).
   - Before White: `8/1k6/3Q4/8/8/8/8/K7 w - - 16 9`
   - Required/resolved memory: `{"corner": "a8", "cursor": "rule:F1", "last_white_knight": true, "lock": null, "mating": null, "support": null}`
   - All candidates: `d6c5`.

10. **Qb5** (`c5b5`), **F1**; Black **Ka7** (`a8a7`).
   - Before White: `k7/8/8/2Q5/8/8/8/K7 w - - 18 10`
   - Required/resolved memory: `{"corner": "a8", "cursor": "rule:F1", "last_white_knight": true, "lock": null, "mating": null, "support": null}`
   - All candidates: `c5b5`.

11. **Kb2** (`a1b2`), **M1**; Black **Ka8** (`a7a8`).
   - Before White: `8/k7/8/1Q6/8/8/8/K7 w - - 20 11`
   - Required/resolved memory: `{"corner": "a8", "cursor": "rule:M1", "last_white_knight": true, "lock": "b5", "mating": "b7", "support": "c7"}`
   - All candidates: `a1a2`, `a1b2`.

12. **Kc3** (`b2c3`), **M1**; Black **Ka7** (`a8a7`).
   - Before White: `k7/8/8/1Q6/8/8/1K6/8 w - - 22 12`
   - Required/resolved memory: `{"corner": "a8", "cursor": "rule:M1", "last_white_knight": true, "lock": "b5", "mating": "b7", "support": "c7"}`
   - All candidates: `b2a3`, `b2b3`, `b2c3`.

13. **Kc4** (`c3c4`), **M1**; Black **Ka8** (`a7a8`).
   - Before White: `8/k7/8/1Q6/8/2K5/8/8 w - - 24 13`
   - Required/resolved memory: `{"corner": "a8", "cursor": "rule:M1", "last_white_knight": true, "lock": "b5", "mating": "b7", "support": "c7"}`
   - All candidates: `c3b4`, `c3c4`, `c3d4`.

14. **Kc5** (`c4c5`), **M1**; Black **Ka7** (`a8a7`).
   - Before White: `k7/8/8/1Q6/2K5/8/8/8 w - - 26 14`
   - Required/resolved memory: `{"corner": "a8", "cursor": "rule:M1", "last_white_knight": true, "lock": "b5", "mating": "b7", "support": "c7"}`
   - All candidates: `c4c5`, `c4d5`.

15. **Kc6** (`c5c6`), **M1**; Black **Ka8** (`a7a8`).
   - Before White: `8/k7/8/1QK5/8/8/8/8 w - - 28 15`
   - Required/resolved memory: `{"corner": "a8", "cursor": "rule:M1", "last_white_knight": true, "lock": "b5", "mating": "b7", "support": "c7"}`
   - All candidates: `c5c6`, `c5d6`.

16. **Kc7** (`c6c7`), **M1**; Black **Ka7** (`a8a7`).
   - Before White: `k7/8/2K5/1Q6/8/8/8/8 w - - 30 16`
   - Required/resolved memory: `{"corner": "a8", "cursor": "rule:M1", "last_white_knight": true, "lock": "b5", "mating": "b7", "support": "c7"}`
   - All candidates: `c6c7`.

17. **Qb7#** (`b5b7`), **M2**; White ends the game.
   - Before White: `8/k1K5/8/1Q6/8/8/8/8 w - - 32 17`
   - Required/resolved memory: `{"corner": "a8", "cursor": "rule:M1", "last_white_knight": true, "lock": "b5", "mating": "b7", "support": "c7"}`
   - All candidates: `b5b7`.

Outcome: Outcome(termination=<Termination.CHECKMATE: 1>, winner=True).
Terminal FEN: `8/kQK5/8/8/8/8/8/8 b - - 33 17`.
Instruction audits: `[]`.

## B — corner, cage-size ties, and stalemate risk

Start: `k7/8/8/8/3Q4/8/8/7K w - - 0 1`. Seed: 29.

1. **Qb2** (`d4b2`), **K2**; Black **Ka7** (`a8a7`).
   - Before White: `k7/8/8/8/3Q4/8/8/7K w - - 0 1`
   - Required/resolved memory: `{"corner": "a8", "cursor": "rule:K1", "last_white_knight": null, "lock": null, "mating": null, "support": null}`
   - All candidates: `d4b2`, `d4b4`, `d4d7`, `d4g7`.
   - Skipped entry checks: ZA, ZB, C.

2. **Qb5** (`b2b5`), **K1**; Black **Ka8** (`a7a8`).
   - Before White: `8/k7/8/8/8/8/1Q6/7K w - - 2 2`
   - Required/resolved memory: `{"corner": "a8", "cursor": "rule:K1", "last_white_knight": null, "lock": null, "mating": null, "support": null}`
   - All candidates: `b2b5`.

3. **Kh2** (`h1h2`), **M1**; Black **Ka7** (`a8a7`).
   - Before White: `k7/8/8/1Q6/8/8/8/7K w - - 4 3`
   - Required/resolved memory: `{"corner": "a8", "cursor": "rule:M1", "last_white_knight": true, "lock": "b5", "mating": "b7", "support": "c7"}`
   - All candidates: `h1g2`, `h1h2`.
   - Skipped entry checks: F.

4. **Kg3** (`h2g3`), **M1**; Black **Ka8** (`a7a8`).
   - Before White: `8/k7/8/1Q6/8/8/7K/8 w - - 6 4`
   - Required/resolved memory: `{"corner": "a8", "cursor": "rule:M1", "last_white_knight": true, "lock": "b5", "mating": "b7", "support": "c7"}`
   - All candidates: `h2g3`.

5. **Kf4** (`g3f4`), **M1**; Black **Ka7** (`a8a7`).
   - Before White: `k7/8/8/1Q6/8/6K1/8/8 w - - 8 5`
   - Required/resolved memory: `{"corner": "a8", "cursor": "rule:M1", "last_white_knight": true, "lock": "b5", "mating": "b7", "support": "c7"}`
   - All candidates: `g3f4`.

6. **Ke5** (`f4e5`), **M1**; Black **Ka8** (`a7a8`).
   - Before White: `8/k7/8/1Q6/5K2/8/8/8 w - - 10 6`
   - Required/resolved memory: `{"corner": "a8", "cursor": "rule:M1", "last_white_knight": true, "lock": "b5", "mating": "b7", "support": "c7"}`
   - All candidates: `f4e5`.

7. **Kd6** (`e5d6`), **M1**; Black **Ka7** (`a8a7`).
   - Before White: `k7/8/8/1Q2K3/8/8/8/8 w - - 12 7`
   - Required/resolved memory: `{"corner": "a8", "cursor": "rule:M1", "last_white_knight": true, "lock": "b5", "mating": "b7", "support": "c7"}`
   - All candidates: `e5d6`.

8. **Kc7** (`d6c7`), **M1**; Black **Ka8** (`a7a8`).
   - Before White: `8/k7/3K4/1Q6/8/8/8/8 w - - 14 8`
   - Required/resolved memory: `{"corner": "a8", "cursor": "rule:M1", "last_white_knight": true, "lock": "b5", "mating": "b7", "support": "c7"}`
   - All candidates: `d6c7`.

9. **Qb7#** (`b5b7`), **M2**; White ends the game.
   - Before White: `k7/2K5/8/1Q6/8/8/8/8 w - - 16 9`
   - Required/resolved memory: `{"corner": "a8", "cursor": "rule:M1", "last_white_knight": true, "lock": "b5", "mating": "b7", "support": "c7"}`
   - All candidates: `b5b7`.

Outcome: Outcome(termination=<Termination.CHECKMATE: 1>, winner=True).
Terminal FEN: `k7/1QK5/8/8/8/8/8/8 b - - 17 9`.
Instruction audits: `[]`.

## C — edge inversion

Start: `8/8/8/1k6/8/Q7/8/7K w - - 0 1`. Seed: 41.

1. **Qc3** (`a3c3`), **F2**; Black **Ka6** (`b5a6`).
   - Before White: `8/8/8/1k6/8/Q7/8/7K w - - 0 1`
   - Required/resolved memory: `{"corner": "h8", "cursor": "rule:F1", "last_white_knight": null, "lock": null, "mating": null, "support": null}`
   - All candidates: `a3c3`.
   - Skipped entry checks: ZA, ZB, C, K.

2. **Qb4** (`c3b4`), **F3**; Black **Ka7** (`a6a7`).
   - Before White: `8/8/k7/8/8/2Q5/8/7K w - - 2 2`
   - Required/resolved memory: `{"corner": "a8", "cursor": "rule:F1", "last_white_knight": null, "lock": null, "mating": null, "support": null}`
   - All candidates: `c3b4`, `c3c5`.

3. **Qb5** (`b4b5`), **F3**; Black **Ka8** (`a7a8`).
   - Before White: `8/k7/8/8/1Q6/8/8/7K w - - 4 3`
   - Required/resolved memory: `{"corner": "a8", "cursor": "rule:F1", "last_white_knight": null, "lock": null, "mating": null, "support": null}`
   - All candidates: `b4b5`.

4. **Kh2** (`h1h2`), **M1**; Black **Ka7** (`a8a7`).
   - Before White: `k7/8/8/1Q6/8/8/8/7K w - - 6 4`
   - Required/resolved memory: `{"corner": "a8", "cursor": "rule:M1", "last_white_knight": null, "lock": "b5", "mating": "b7", "support": "c7"}`
   - All candidates: `h1g2`, `h1h2`.

5. **Kg3** (`h2g3`), **M1**; Black **Ka8** (`a7a8`).
   - Before White: `8/k7/8/1Q6/8/8/7K/8 w - - 8 5`
   - Required/resolved memory: `{"corner": "a8", "cursor": "rule:M1", "last_white_knight": null, "lock": "b5", "mating": "b7", "support": "c7"}`
   - All candidates: `h2g3`.

6. **Kf4** (`g3f4`), **M1**; Black **Ka7** (`a8a7`).
   - Before White: `k7/8/8/1Q6/8/6K1/8/8 w - - 10 6`
   - Required/resolved memory: `{"corner": "a8", "cursor": "rule:M1", "last_white_knight": null, "lock": "b5", "mating": "b7", "support": "c7"}`
   - All candidates: `g3f4`.

7. **Ke5** (`f4e5`), **M1**; Black **Ka8** (`a7a8`).
   - Before White: `8/k7/8/1Q6/5K2/8/8/8 w - - 12 7`
   - Required/resolved memory: `{"corner": "a8", "cursor": "rule:M1", "last_white_knight": null, "lock": "b5", "mating": "b7", "support": "c7"}`
   - All candidates: `f4e5`.

8. **Kd6** (`e5d6`), **M1**; Black **Ka7** (`a8a7`).
   - Before White: `k7/8/8/1Q2K3/8/8/8/8 w - - 14 8`
   - Required/resolved memory: `{"corner": "a8", "cursor": "rule:M1", "last_white_knight": null, "lock": "b5", "mating": "b7", "support": "c7"}`
   - All candidates: `e5d6`.

9. **Kc7** (`d6c7`), **M1**; Black **Ka8** (`a7a8`).
   - Before White: `8/k7/3K4/1Q6/8/8/8/8 w - - 16 9`
   - Required/resolved memory: `{"corner": "a8", "cursor": "rule:M1", "last_white_knight": null, "lock": "b5", "mating": "b7", "support": "c7"}`
   - All candidates: `d6c7`.

10. **Qb7#** (`b5b7`), **M2**; White ends the game.
   - Before White: `k7/2K5/8/1Q6/8/8/8/8 w - - 18 10`
   - Required/resolved memory: `{"corner": "a8", "cursor": "rule:M1", "last_white_knight": null, "lock": "b5", "mating": "b7", "support": "c7"}`
   - All candidates: `b5b7`.

Outcome: Outcome(termination=<Termination.CHECKMATE: 1>, winner=True).
Terminal FEN: `k7/1QK5/8/8/8/8/8/8 b - - 19 10`.
Instruction audits: `[]`.

## D — a final cage with a distant supporting king

Start: `K7/8/8/8/8/8/4Q3/7k w - - 0 1`. Seed: 53.

1. **Kb7** (`a8b7`), **M1**; Black **Kg1** (`h1g1`).
   - Before White: `K7/8/8/8/8/8/4Q3/7k w - - 0 1`
   - Required/resolved memory: `{"corner": "h1", "cursor": "rule:M1", "last_white_knight": null, "lock": "e2", "mating": "g2", "support": "g3"}`
   - All candidates: `a8b7`, `a8b8`.
   - Skipped entry checks: ZA, ZB, C, K, F.

2. **Kc7** (`b7c7`), **M1**; Black **Kh1** (`g1h1`).
   - Before White: `8/1K6/8/8/8/8/4Q3/6k1 w - - 2 2`
   - Required/resolved memory: `{"corner": "h1", "cursor": "rule:M1", "last_white_knight": null, "lock": "e2", "mating": "g2", "support": "g3"}`
   - All candidates: `b7c6`, `b7c7`.

3. **Kd6** (`c7d6`), **M1**; Black **Kg1** (`h1g1`).
   - Before White: `8/2K5/8/8/8/8/4Q3/7k w - - 4 3`
   - Required/resolved memory: `{"corner": "h1", "cursor": "rule:M1", "last_white_knight": null, "lock": "e2", "mating": "g2", "support": "g3"}`
   - All candidates: `c7d6`.

4. **Ke5** (`d6e5`), **M1**; Black **Kh1** (`g1h1`).
   - Before White: `8/8/3K4/8/8/8/4Q3/6k1 w - - 6 4`
   - Required/resolved memory: `{"corner": "h1", "cursor": "rule:M1", "last_white_knight": null, "lock": "e2", "mating": "g2", "support": "g3"}`
   - All candidates: `d6e5`.

5. **Kf4** (`e5f4`), **M1**; Black **Kg1** (`h1g1`).
   - Before White: `8/8/8/4K3/8/8/4Q3/7k w - - 8 5`
   - Required/resolved memory: `{"corner": "h1", "cursor": "rule:M1", "last_white_knight": null, "lock": "e2", "mating": "g2", "support": "g3"}`
   - All candidates: `e5f4`.

6. **Kg3** (`f4g3`), **M1**; Black **Kh1** (`g1h1`).
   - Before White: `8/8/8/8/5K2/8/4Q3/6k1 w - - 10 6`
   - Required/resolved memory: `{"corner": "h1", "cursor": "rule:M1", "last_white_knight": null, "lock": "e2", "mating": "g2", "support": "g3"}`
   - All candidates: `f4g3`.

7. **Qg2#** (`e2g2`), **M2**; White ends the game.
   - Before White: `8/8/8/8/8/6K1/4Q3/7k w - - 12 7`
   - Required/resolved memory: `{"corner": "h1", "cursor": "rule:M1", "last_white_knight": null, "lock": "e2", "mating": "g2", "support": "g3"}`
   - All candidates: `e2g2`.

Outcome: Outcome(termination=<Termination.CHECKMATE: 1>, winner=True).
Terminal FEN: `8/8/8/8/8/6K1/6Q1/7k b - - 13 7`.
Instruction audits: `[]`.

## E — guarded corner termination

Start: `7k/8/5KQ1/8/8/8/8/8 w - - 0 1`. Seed: 67.

1. **Qg7#** (`g6g7`), **ZB1**; White ends the game.
   - Before White: `7k/8/5KQ1/8/8/8/8/8 w - - 0 1`
   - Required/resolved memory: `{"corner": null, "cursor": "rule:ZB1", "last_white_knight": null, "lock": null, "mating": null, "support": null}`
   - All candidates: `g6g7`.
   - Skipped entry checks: ZA.

Outcome: Outcome(termination=<Termination.CHECKMATE: 1>, winner=True).
Terminal FEN: `7k/6Q1/5K2/8/8/8/8/8 b - - 1 1`.
Instruction audits: `[]`.

