# Measurement Results: KQK Quarter-Board Endgame Method

**Implementation Measured:** `revision-02`  
**Date:** 2026-10-21  
**Measurement Harness:** [`measure.py`](file:///C:/temp/agy-kqk-quarter/revision-02/measure.py)  
**Harness SHA-256:** `28749d78fab9bb63f6ae8db9dbeaf0a94f03f0b63c986b553742b2304719e655` 
**Execution Window:** 2026-10-21 13:16:04 to 2026-10-21 13:18:30  
**Total Elapsed Time:** 146.21 seconds  

## 1. Frozen Artifact Hashes

| File | Path | SHA-256 |
| --- | --- | --- |
| Instruction Input | `C:/temp/agy-kqk-quarter-board/instructions.md` | `9eb42a8f5ca5fc38dbdb97c0acaa96969e827378086632f8d83cc7405797c52a` |
| Revised Selector (`kqk.py`) | `C:\temp\agy-kqk-quarter\revision-02\kqk.py` | `0483a3392ff78b035981da00fe24013ff6faf3e7c3a52daf2b617c28cf331ed3` |
| Revised Reading (`reading.md`) | `C:\temp\agy-kqk-quarter\revision-02\reading.md` | `de4d87d922e8ab31d10a72800bc03381f7540d0843efdc5c0b49e2e47f3d1601` |
| Revision Access Addendum | `C:\temp\agy-kqk-quarter\revision-02\access.md` | `3240582858f773a66bb80efc65569099e975ea5c4400be843313122ee2b29e48` |

## 2. Standard Indicators Table

| Indicator | Result |
| --- | --- |
| Legal starting positions examined | 144,508 |
| Starts that mate under every choice and reply | 144,508 |
| Maximum L(s) across all starts | 37 |
| Mean L(s), weighting each starting position once | 15.5313 |
| Failure types and number of affected starts | None (0 failures) |
| Exhaustive run and draw checks complete? | Yes |

## 3. Evaluator Controls Verification

The evaluator was tested on small synthetic controls exercising the exact traversal mechanics used on the full graph:
- **Control 1 (Standard start):** Reaches checkmate in 7 moves (`k7/8/8/8/8/8/8/3QK3 w - - 0 1`). Passed.
- **Control 2 (Failing choice beside mate):** White has mate candidate and failing candidate; evaluator rejects start. Branch failure cannot be hidden by mate. Passed.
- **Control 3 (Empty candidates):** Non-terminal position with empty candidates returns `empty_candidates`. Passed.
- **Control 4 (Second vs. third visit on both turns under distinct memory):** Second occurrence continues play; third occurrence correctly triggers `threefold_repetition`. Passed.
- **Control 5 (Sibling history isolation):** Separate sibling branches maintain independent board history counters. Passed.
- **Control 6 (Fifty-move limit):** Lines reaching 100 plies without mate trigger `fifty_move_limit`. Passed.

## 4. Length Histogram

Exact distribution of $L(s)$ across all legal starts:

| Length $L(s)$ (White moves) | Number of Starting Positions |
| :---: | :---: |
| 1 | 472 |
| 2 | 240 |
| 3 | 896 |
| 4 | 1,996 |
| 5 | 3,552 |
| 6 | 6,672 |
| 7 | 8,432 |
| 8 | 9,332 |
| 9 | 10,576 |
| 10 | 9,032 |
| 11 | 7,888 |
| 12 | 7,184 |
| 13 | 4,140 |
| 14 | 4,832 |
| 15 | 6,184 |
| 16 | 3,344 |
| 17 | 4,168 |
| 18 | 5,728 |
| 19 | 3,796 |
| 20 | 3,712 |
| 21 | 7,164 |
| 22 | 3,568 |
| 23 | 3,648 |
| 24 | 4,144 |
| 25 | 3,204 |
| 26 | 3,864 |
| 27 | 3,324 |
| 28 | 2,232 |
| 29 | 2,688 |
| 30 | 2,232 |
| 31 | 1,512 |
| 32 | 2,128 |
| 33 | 856 |
| 34 | 928 |
| 35 | 400 |
| 36 | 296 |
| 37 | 144 |

## 5. Longest Mating Line

- **Starting FEN:** `8/8/8/8/8/4k3/8/K6Q w - - 0 1`
- **Length:** 37 White moves

```pgn
[Event "KQK Quarter-Board Measurement: Longest Line"]
[Site "Local Verification"]
[Date "2026.10.21"]
[FEN "8/8/8/8/8/4k3/8/K6Q w - - 0 1"]
[Result "1-0"]

1. Qh2 {B1} Kf3 2. Kb1 {R3} Kg4 3. Kc1 {R3} Kf3 4. Kd1 {R3} Kg4 5. Ke1 {R3} Kf3 6. Kf1 {R3} Kg4 7. Kg1 {R4} Kg5 8. Qh3 {R2} Kf4 9. Kh2 {R3} Kg5 10. Kg2 {R4} Kg6 11. Qh4 {R2} Kf5 12. Kh3 {R3} Kg6 13. Kg3 {R4} Kg7 14. Qh5 {R2} Kf6 15. Kg4 {R3} Kg7 16. Kh4 {R4} Kf8 17. Qg5 {R2} Kf7 18. Kh5 {R3} Ke6 19. Kh6 {R4} Kd7 20. Qf5+ {R2} Ke7 21. Kg7 {R3} Kd6 22. Kg6 {R4} Kc7 23. Qe5+ {R2} Kd7 24. Kf7 {R3} Kc6 25. Kf6 {R4} Kb7 26. Qd5+ {R2} Kc7 27. Ke6 {R3} Kb6 28. Ke7 {R4} Kc7 29. Qd6+ {R2} Kb7 30. Ke8 {R4} Ka7 31. Qc6 {R2} Kb8 32. Qd7 {R1} Ka8 33. Ke7 {M1} Kb8 34. Kd6 {M1} Ka8 35. Kc6 {M1} Kb8 36. Kb6 {M1} Ka8 37. Qb7# {M2} 1-0
```

### Move-by-Move Line Details

| Move # | White Move | Rule Selected | Black Reply | FEN |
| :---: | :---: | :---: | :---: | :--- |
| 1 | `h1h2` | **B1** | `e3f3` | `8/8/8/8/8/5k2/7Q/K7 w - - 2 2` |
| 2 | `a1b1` | **R3** | `f3g4` | `8/8/8/8/6k1/8/7Q/1K6 w - - 4 3` |
| 3 | `b1c1` | **R3** | `g4f3` | `8/8/8/8/8/5k2/7Q/2K5 w - - 6 4` |
| 4 | `c1d1` | **R3** | `f3g4` | `8/8/8/8/6k1/8/7Q/3K4 w - - 8 5` |
| 5 | `d1e1` | **R3** | `g4f3` | `8/8/8/8/8/5k2/7Q/4K3 w - - 10 6` |
| 6 | `e1f1` | **R3** | `f3g4` | `8/8/8/8/6k1/8/7Q/5K2 w - - 12 7` |
| 7 | `f1g1` | **R4** | `g4g5` | `8/8/8/6k1/8/8/7Q/6K1 w - - 14 8` |
| 8 | `h2h3` | **R2** | `g5f4` | `8/8/8/8/5k2/7Q/8/6K1 w - - 16 9` |
| 9 | `g1h2` | **R3** | `f4g5` | `8/8/8/6k1/8/7Q/7K/8 w - - 18 10` |
| 10 | `h2g2` | **R4** | `g5g6` | `8/8/6k1/8/8/7Q/6K1/8 w - - 20 11` |
| 11 | `h3h4` | **R2** | `g6f5` | `8/8/8/5k2/7Q/8/6K1/8 w - - 22 12` |
| 12 | `g2h3` | **R3** | `f5g6` | `8/8/6k1/8/7Q/7K/8/8 w - - 24 13` |
| 13 | `h3g3` | **R4** | `g6g7` | `8/6k1/8/8/7Q/6K1/8/8 w - - 26 14` |
| 14 | `h4h5` | **R2** | `g7f6` | `8/8/5k2/7Q/8/6K1/8/8 w - - 28 15` |
| 15 | `g3g4` | **R3** | `f6g7` | `8/6k1/8/7Q/6K1/8/8/8 w - - 30 16` |
| 16 | `g4h4` | **R4** | `g7f8` | `5k2/8/8/7Q/7K/8/8/8 w - - 32 17` |
| 17 | `h5g5` | **R2** | `f8f7` | `8/5k2/8/6Q1/7K/8/8/8 w - - 34 18` |
| 18 | `h4h5` | **R3** | `f7e6` | `8/8/4k3/6QK/8/8/8/8 w - - 36 19` |
| 19 | `h5h6` | **R4** | `e6d7` | `8/3k4/7K/6Q1/8/8/8/8 w - - 38 20` |
| 20 | `g5f5` | **R2** | `d7e7` | `8/4k3/7K/5Q2/8/8/8/8 w - - 40 21` |
| 21 | `h6g7` | **R3** | `e7d6` | `8/6K1/3k4/5Q2/8/8/8/8 w - - 42 22` |
| 22 | `g7g6` | **R4** | `d6c7` | `8/2k5/6K1/5Q2/8/8/8/8 w - - 44 23` |
| 23 | `f5e5` | **R2** | `c7d7` | `8/3k4/6K1/4Q3/8/8/8/8 w - - 46 24` |
| 24 | `g6f7` | **R3** | `d7c6` | `8/5K2/2k5/4Q3/8/8/8/8 w - - 48 25` |
| 25 | `f7f6` | **R4** | `c6b7` | `8/1k6/5K2/4Q3/8/8/8/8 w - - 50 26` |
| 26 | `e5d5` | **R2** | `b7c7` | `8/2k5/5K2/3Q4/8/8/8/8 w - - 52 27` |
| 27 | `f6e6` | **R3** | `c7b6` | `8/8/1k2K3/3Q4/8/8/8/8 w - - 54 28` |
| 28 | `e6e7` | **R4** | `b6c7` | `8/2k1K3/8/3Q4/8/8/8/8 w - - 56 29` |
| 29 | `d5d6` | **R2** | `c7b7` | `8/1k2K3/3Q4/8/8/8/8/8 w - - 58 30` |
| 30 | `e7e8` | **R4** | `b7a7` | `4K3/k7/3Q4/8/8/8/8/8 w - - 60 31` |
| 31 | `d6c6` | **R2** | `a7b8` | `1k2K3/8/2Q5/8/8/8/8/8 w - - 62 32` |
| 32 | `c6d7` | **R1** | `b8a8` | `k3K3/3Q4/8/8/8/8/8/8 w - - 64 33` |
| 33 | `e8e7` | **M1** | `a8b8` | `1k6/3QK3/8/8/8/8/8/8 w - - 66 34` |
| 34 | `e7d6` | **M1** | `b8a8` | `k7/3Q4/3K4/8/8/8/8/8 w - - 68 35` |
| 35 | `d6c6` | **M1** | `a8b8` | `1k6/3Q4/2K5/8/8/8/8/8 w - - 70 36` |
| 36 | `c6b6` | **M1** | `b8a8` | `k7/3Q4/1K6/8/8/8/8/8 w - - 72 37` |
| 37 | `d7b7` | **M2** | `-` | `k7/1Q6/1K6/8/8/8/8/8 b - - 73 37` |
## 6. Graph and Artifact Retention

- **Per-Start Lengths:** Saved to `per_start_lengths.json` (144,508 entries, one per legal start).
- **State Graph Coverage:** The graph memo table visited and retained 407,360 reachable states `(board, method_state)` during the exhaustive run.
- **Machine-Readable Summary:** Saved to `measurement_summary.json` with complete histogram, indicators, and longest line replay.
- **Log File:** Execution stdout and progress saved to `measure.log`.
