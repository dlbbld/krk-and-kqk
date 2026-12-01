# Longest Permitted Mating Line Witness (`longest-game.md`)

- **Starting FEN:** `8/8/8/8/8/1k6/8/K1R5 w - - 0 1`
- **Final FEN:** `7R/8/8/8/8/8/5K1k/8 b - - 73 37`
- **Length L(s):** `37` White moves (`73` plies)
- **PGN File:** [longest-game.pgn](file:///work/longest-game.pgn)

| Move | FEN Before White Move | Remembered State (Before) | White Move | Selecting Rule | Remembered State (After) | Black Reply |
| :---: | :--- | :--- | :--- | :---: | :--- | :--- |
| 1 | `8/8/8/8/8/1k6/8/K1R5 w - - 0 1` | `pointer=INITIAL` | `Rh1` (`c1h1`) | `1.3` | `pointer=RULE_1_1` | `Kc3` (`b3c3`) |
| 2 | `8/8/8/8/8/2k5/8/K6R w - - 2 2` | `pointer=RULE_1_1` | `Rb1` (`h1b1`) | `1.1` | `pointer=PHASE_2` | `Kd2` (`c3d2`) |
| 3 | `8/8/8/8/8/8/3k4/KR6 w - - 4 3` | `pointer=PHASE_2` | `Rb8` (`b1b8`) | `2.F2` | `pointer=RULE_2_F1, direction=file` | `Kc3` (`d2c3`) |
| 4 | `1R6/8/8/8/8/2k5/8/K7 w - - 6 4` | `pointer=RULE_2_F1, direction=file` | `Ka2` (`a1a2`) | `2.F6` | `pointer=RULE_2_F1, direction=file` | `Kc4` (`c3c4`) |
| 5 | `1R6/8/8/8/2k5/8/K7/8 w - - 8 5` | `pointer=RULE_2_F1, direction=file` | `Ka3` (`a2a3`) | `2.F6` | `pointer=RULE_2_F1, direction=file` | `Kc5` (`c4c5`) |
| 6 | `1R6/8/8/2k5/8/K7/8/8 w - - 10 6` | `pointer=RULE_2_F1, direction=file` | `Ka4` (`a3a4`) | `2.F6` | `pointer=RULE_2_F1, direction=file` | `Kc6` (`c5c6`) |
| 7 | `1R6/8/2k5/8/K7/8/8/8 w - - 12 7` | `pointer=RULE_2_F1, direction=file` | `Ka5` (`a4a5`) | `2.F6` | `pointer=RULE_2_F1, direction=file` | `Kd7` (`c6d7`) |
| 8 | `1R6/3k4/8/K7/8/8/8/8 w - - 14 8` | `pointer=RULE_2_F1, direction=file` | `Rb1` (`b8b1`) | `2.F2` | `pointer=RULE_2_F1, direction=file` | `Kc6` (`d7c6`) |
| 9 | `8/8/2k5/K7/8/8/8/1R6 w - - 16 9` | `pointer=RULE_2_F1, direction=file` | `Rb2` (`b1b2`) | `2.F7` | `pointer=RULE_2_F1, direction=file` | `Kc7` (`c6c7`) |
| 10 | `8/2k5/8/K7/8/8/1R6/8 w - - 18 10` | `pointer=RULE_2_F1, direction=file` | `Ka6` (`a5a6`) | `2.F6` | `pointer=RULE_2_F1, direction=file` | `Kd6` (`c7d6`) |
| 11 | `8/8/K2k4/8/8/8/1R6/8 w - - 20 11` | `pointer=RULE_2_F1, direction=file` | `Rc2` (`b2c2`) | `2.F1` | `pointer=RULE_2_F1, direction=file` | `Kd5` (`d6d5`) |
| 12 | `8/8/K7/3k4/8/8/2R5/8 w - - 22 12` | `pointer=RULE_2_F1, direction=file` | `Kb5` (`a6b5`) | `2.F6` | `pointer=RULE_2_F1, direction=file` | `Kd4` (`d5d4`) |
| 13 | `8/8/8/1K6/3k4/8/2R5/8 w - - 24 13` | `pointer=RULE_2_F1, direction=file` | `Rc8` (`c2c8`) | `2.F7` | `pointer=RULE_2_F1, direction=file` | `Kd3` (`d4d3`) |
| 14 | `2R5/8/8/1K6/8/3k4/8/8 w - - 26 14` | `pointer=RULE_2_F1, direction=file` | `Kb4` (`b5b4`) | `2.F6` | `pointer=RULE_2_F1, direction=file` | `Ke4` (`d3e4`) |
| 15 | `2R5/8/8/8/1K2k3/8/8/8 w - - 28 15` | `pointer=RULE_2_F1, direction=file` | `Rd8` (`c8d8`) | `2.F1` | `pointer=RULE_2_F1, direction=file` | `Ke5` (`e4e5`) |
| 16 | `3R4/8/8/4k3/1K6/8/8/8 w - - 30 16` | `pointer=RULE_2_F1, direction=file` | `Kc4` (`b4c4`) | `2.F6` | `pointer=RULE_2_F1, direction=file` | `Ke6` (`e5e6`) |
| 17 | `3R4/8/4k3/8/2K5/8/8/8 w - - 32 17` | `pointer=RULE_2_F1, direction=file` | `Kc5` (`c4c5`) | `2.F6` | `pointer=RULE_2_F1, direction=file` | `Kf7` (`e6f7`) |
| 18 | `3R4/5k2/8/2K5/8/8/8/8 w - - 34 18` | `pointer=RULE_2_F1, direction=file` | `Rd1` (`d8d1`) | `2.F2` | `pointer=RULE_2_F1, direction=file` | `Ke6` (`f7e6`) |
| 19 | `8/8/4k3/2K5/8/8/8/3R4 w - - 36 19` | `pointer=RULE_2_F1, direction=file` | `Rd2` (`d1d2`) | `2.F7` | `pointer=RULE_2_F1, direction=file` | `Ke7` (`e6e7`) |
| 20 | `8/4k3/8/2K5/8/8/3R4/8 w - - 38 20` | `pointer=RULE_2_F1, direction=file` | `Kc6` (`c5c6`) | `2.F6` | `pointer=RULE_2_F1, direction=file` | `Kf6` (`e7f6`) |
| 21 | `8/8/2K2k2/8/8/8/3R4/8 w - - 40 21` | `pointer=RULE_2_F1, direction=file` | `Re2` (`d2e2`) | `2.F1` | `pointer=RULE_2_F1, direction=file` | `Kf5` (`f6f5`) |
| 22 | `8/8/2K5/5k2/8/8/4R3/8 w - - 42 22` | `pointer=RULE_2_F1, direction=file` | `Kd5` (`c6d5`) | `2.F6` | `pointer=RULE_2_F1, direction=file` | `Kf4` (`f5f4`) |
| 23 | `8/8/8/3K4/5k2/8/4R3/8 w - - 44 23` | `pointer=RULE_2_F1, direction=file` | `Re8` (`e2e8`) | `2.F7` | `pointer=RULE_2_F1, direction=file` | `Kf3` (`f4f3`) |
| 24 | `4R3/8/8/3K4/8/5k2/8/8 w - - 46 24` | `pointer=RULE_2_F1, direction=file` | `Kd4` (`d5d4`) | `2.F6` | `pointer=RULE_2_F1, direction=file` | `Kg4` (`f3g4`) |
| 25 | `4R3/8/8/8/3K2k1/8/8/8 w - - 48 25` | `pointer=RULE_2_F1, direction=file` | `Rf8` (`e8f8`) | `2.F1` | `pointer=RULE_2_F1, direction=file` | `Kg5` (`g4g5`) |
| 26 | `5R2/8/8/6k1/3K4/8/8/8 w - - 50 26` | `pointer=RULE_2_F1, direction=file` | `Ke4` (`d4e4`) | `2.F6` | `pointer=RULE_2_F1, direction=file` | `Kg6` (`g5g6`) |
| 27 | `5R2/8/6k1/8/4K3/8/8/8 w - - 52 27` | `pointer=RULE_2_F1, direction=file` | `Ke5` (`e4e5`) | `2.F6` | `pointer=RULE_2_F1, direction=file` | `Kh7` (`g6h7`) |
| 28 | `5R2/7k/8/4K3/8/8/8/8 w - - 54 28` | `pointer=RULE_2_F1, direction=file` | `Rf1` (`f8f1`) | `2.F2` | `pointer=RULE_2_F1, direction=file` | `Kg6` (`h7g6`) |
| 29 | `8/8/6k1/4K3/8/8/8/5R2 w - - 56 29` | `pointer=RULE_2_F1, direction=file` | `Rf2` (`f1f2`) | `2.F7` | `pointer=RULE_2_F1, direction=file` | `Kg7` (`g6g7`) |
| 30 | `8/6k1/8/4K3/8/8/5R2/8 w - - 58 30` | `pointer=RULE_2_F1, direction=file` | `Ke6` (`e5e6`) | `2.F6` | `pointer=RULE_2_F1, direction=file` | `Kh6` (`g7h6`) |
| 31 | `8/8/4K2k/8/8/8/5R2/8 w - - 60 31` | `pointer=RULE_2_F1, direction=file` | `Rg2` (`f2g2`) | `2.F1` | `pointer=RULE_2_F1, direction=file` | `Kh5` (`h6h5`) |
| 32 | `8/8/4K3/7k/8/8/6R1/8 w - - 62 32` | `pointer=RULE_2_F1, direction=file` | `Kf5` (`e6f5`) | `2.F6` | `pointer=RULE_2_F1, direction=file` | `Kh4` (`h5h4`) |
| 33 | `8/8/8/5K2/7k/8/6R1/8 w - - 64 33` | `pointer=RULE_2_F1, direction=file` | `Rg8` (`g2g8`) | `2.F7` | `pointer=RULE_2_F1, direction=file` | `Kh3` (`h4h3`) |
| 34 | `6R1/8/8/5K2/8/7k/8/8 w - - 66 34` | `pointer=RULE_2_F1, direction=file` | `Kf4` (`f5f4`) | `2.F6` | `pointer=RULE_2_F1, direction=file` | `Kh2` (`h3h2`) |
| 35 | `6R1/8/8/8/5K2/8/7k/8 w - - 68 35` | `pointer=RULE_2_F1, direction=file` | `Kf3` (`f4f3`) | `2.F6` | `pointer=RULE_2_F1, direction=file` | `Kh1` (`h2h1`) |
| 36 | `6R1/8/8/8/8/5K2/8/7k w - - 70 36` | `pointer=RULE_2_F1, direction=file` | `Kf2` (`f3f2`) | `2.F6` | `pointer=RULE_2_F1, direction=file` | `Kh2` (`h1h2`) |
| 37 | `6R1/8/8/8/8/8/5K1k/8 w - - 72 37` | `pointer=RULE_2_F1, direction=file` | `Rh8#` (`g8h8`) | `2.F4` | `pointer=TERMINAL_MATE_EXPECTED, direction=file` | — (checkmate) |

## Rule-Annotated PGN

```pgn
[Event "KRK Half-Board Measurement Witness"]
[Site "/work"]
[FEN "8/8/8/8/8/1k6/8/K1R5 w - - 0 1"]
[SetUp "1"]
[Result "1-0"]

1. Rh1 {1.3} Kc3 2. Rb1 {1.1} Kd2 3. Rb8 {2.F2} Kc3 4. Ka2 {2.F6} Kc4 5. Ka3 {2.F6} Kc5 6. Ka4 {2.F6} Kc6 7. Ka5 {2.F6} Kd7 8. Rb1 {2.F2} Kc6 9. Rb2 {2.F7} Kc7 10. Ka6 {2.F6} Kd6 11. Rc2 {2.F1} Kd5 12. Kb5 {2.F6} Kd4 13. Rc8 {2.F7} Kd3 14. Kb4 {2.F6} Ke4 15. Rd8 {2.F1} Ke5 16. Kc4 {2.F6} Ke6 17. Kc5 {2.F6} Kf7 18. Rd1 {2.F2} Ke6 19. Rd2 {2.F7} Ke7 20. Kc6 {2.F6} Kf6 21. Re2 {2.F1} Kf5 22. Kd5 {2.F6} Kf4 23. Re8 {2.F7} Kf3 24. Kd4 {2.F6} Kg4 25. Rf8 {2.F1} Kg5 26. Ke4 {2.F6} Kg6 27. Ke5 {2.F6} Kh7 28. Rf1 {2.F2} Kg6 29. Rf2 {2.F7} Kg7 30. Ke6 {2.F6} Kh6 31. Rg2 {2.F1} Kh5 32. Kf5 {2.F6} Kh4 33. Rg8 {2.F7} Kh3 34. Kf4 {2.F6} Kh2 35. Kf3 {2.F6} Kh1 36. Kf2 {2.F6} Kh2 37. Rh8# {2.F4} 1-0
```
