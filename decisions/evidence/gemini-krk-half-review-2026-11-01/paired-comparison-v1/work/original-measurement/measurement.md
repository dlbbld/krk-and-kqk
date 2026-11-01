# Independent Measurement Report: KRK Half-Board Endgame Method (v4)

## 1. Executive Summary & Verification Status

- **Execution Status**: `INCOMPLETE`
- **Completed Full Domain Enumeration**: `False`
- **Total Legal Starting Positions Examined**: `696` of `175,168`
- **Universally Successful Starts**: `640`
- **Failed Starts**: `56`
- **Peak RSS Memory**: `97.89 MB`

## 2. Quantitative Indicators

| Indicator | Measurement Result |
| :--- | :--- |
| Legal starting positions examined | **696** / 175,168 |
| Starts that mate under every choice and reply | **640** |
| Maximum L(s) across all starts | **None** |
| Mean L(s), weighting each starting position once | **None** |
| Failure types and number of affected starts | {'INSTRUCTION_GAP': 56} |
| DEEP RED direct mate mismatches | **0** |
| Nonterminal continuation & phase mismatches | **0** |
| One-move claim violations | **0** |
| Instruction-gap results | **56** |
| Total cache weight at completion | **1,998,981** / 2,000,000 |
| Peak RSS Memory | **97.89 MB** |
| Exhaustive run and draw checks complete? | **No (Partial/Preparation)** |

## 3. Cryptographic Source Identities

| Component | File Path | SHA-256 Digest |
| :--- | :--- | :--- |
| `instructions.md` | `/work/instructions.md` | `ef657f657acda977c252396d5537e5a15bd202da9ed5aa2f609126884d09fc0c` |
| `selector.py` | `/work/selector.py` | `88e995a6332f1c48af22c743712a0e9451f85731ca3b33a7d196cac9ff1a1ea4` |
| `harness_v4.py` | `/work/harness_v4.py` | `b3bd4de4056bf7b426dd2ea8870cbf17db32040c8cc246702acaba767b7d9ad7` |
| `controls_v4.py` | `/work/controls_v4.py` | `16272fc767a96766db3254b4b60666104cb541ee0b9137bdcac1170d350544bf` |

## 4. Successful Cohort Distribution

- **Successful Subset Count**: `640`
- **Successful Subset Max Longest Line**: `46` moves
- **Successful Subset Mean Longest Line**: `30.8984375` moves

### Longest Line Frequency Distribution

| Line Length (White Moves) | Start Count | Percentage |
| :--- | :--- | :--- |
| 10 | 2 | 0.31% |
| 11 | 19 | 2.97% |
| 12 | 29 | 4.53% |
| 13 | 30 | 4.69% |
| 15 | 2 | 0.31% |
| 17 | 17 | 2.66% |
| 18 | 22 | 3.44% |
| 19 | 54 | 8.44% |
| 20 | 2 | 0.31% |
| 21 | 1 | 0.16% |
| 22 | 2 | 0.31% |
| 23 | 18 | 2.81% |
| 24 | 33 | 5.16% |
| 25 | 38 | 5.94% |
| 26 | 1 | 0.16% |
| 27 | 1 | 0.16% |
| 29 | 2 | 0.31% |
| 30 | 19 | 2.97% |
| 31 | 33 | 5.16% |
| 32 | 36 | 5.62% |
| 36 | 2 | 0.31% |
| 37 | 20 | 3.12% |
| 38 | 33 | 5.16% |
| 39 | 38 | 5.94% |
| 43 | 4 | 0.62% |
| 44 | 34 | 5.31% |
| 45 | 74 | 11.56% |
| 46 | 74 | 11.56% |

## 5. Exemplary Longest Mating Line (PGN)

```pgn
[Event "KRK Half-Board Endgame Independent Measurement"]
[Site "/work"]
[Date "2026.11.01"]
[Round "1"]
[White "KRK Half-Board Method"]
[Black "Worst-Case Defender"]
[Result "1-0"]
[FEN "8/8/8/8/8/R7/8/K1k5 w - - 0 1"]
[LongestLineWhiteMoves "46"]
[MaxPlies "91"]

1. Rb3 { [%rule 1.1] [%phase 1] } Kd2 2. Rb8 { [%rule 2.F2] [%phase 2] } Kc3 3. Ka2 { [%rule 2.F5] [%phase 2] } Kc4 4. Ka3 { [%rule 2.F5] [%phase 2] } Kc5 5. Ka4 { [%rule 2.F5] [%phase 2] } Kc6 6. Ka5 { [%rule 2.F5] [%phase 2] } Kd7 7. Rb1 { [%rule 2.F2] [%phase 2] } Kc8 8. Ka6 { [%rule 2.F5] [%phase 2] } Kc7 9. Rb2 { [%rule 2.F6] [%phase 2] } Kc8 10. Ka7 { [%rule 2.F5] [%phase 2] } Kd7 11. Rc2 { [%rule 2.F1] [%phase 2] } Kd6 12. Kb6 { [%rule 2.F5] [%phase 2] } Kd5 13. Kb5 { [%rule 2.F5] [%phase 2] } Kd4 14. Rc8 { [%rule 2.F6] [%phase 2] } Kd3 15. Kb4 { [%rule 2.F5] [%phase 2] } Kd2 16. Kb3 { [%rule 2.F5] [%phase 2] } Kd1 17. Kb2 { [%rule 2.F5] [%phase 2] } Ke2 18. Rd8 { [%rule 2.F1] [%phase 2] } Ke3 19. Kc3 { [%rule 2.F5] [%phase 2] } Ke4 20. Kc4 { [%rule 2.F5] [%phase 2] } Ke5 21. Rd1 { [%rule 2.F6] [%phase 2] } Ke6 22. Kc5 { [%rule 2.F5] [%phase 2] } Ke7 23. Kc6 { [%rule 2.F5] [%phase 2] } Ke8 24. Kc7 { [%rule 2.F5] [%phase 2] } Kf7 25. Re1 { [%rule 2.F1] [%phase 2] } Kf6 26. Kd6 { [%rule 2.F5] [%phase 2] } Kf5 27. Kd5 { [%rule 2.F5] [%phase 2] } Kf4 28. Re8 { [%rule 2.F6] [%phase 2] } Kf3 29. Kd4 { [%rule 2.F5] [%phase 2] } Kf2 30. Kd3 { [%rule 2.F5] [%phase 2] } Kf1 31. Kd2 { [%rule 2.F5] [%phase 2] } Kg2 32. Rf8 { [%rule 2.F1] [%phase 2] } Kg3 33. Ke3 { [%rule 2.F5] [%phase 2] } Kg4 34. Ke4 { [%rule 2.F5] [%phase 2] } Kg5 35. Rf1 { [%rule 2.F6] [%phase 2] } Kg6 36. Ke5 { [%rule 2.F5] [%phase 2] } Kg7 37. Ke6 { [%rule 2.F5] [%phase 2] } Kg8 38. Ke7 { [%rule 2.F5] [%phase 2] } Kh7 39. Rg1 { [%rule 2.F1] [%phase 2] } Kh6 40. Kf6 { [%rule 2.F5] [%phase 2] } Kh5 41. Kf5 { [%rule 2.F5] [%phase 2] } Kh4 42. Rg8 { [%rule 2.F6] [%phase 2] } Kh3 43. Kf4 { [%rule 2.F5] [%phase 2] } Kh2 44. Kf3 { [%rule 2.F5] [%phase 2] } Kh1 45. Kf2 { [%rule 2.F5] [%phase 2] } Kh2 46. Rh8# { [%rule 2.F4] [%phase 2] } 1-0
```
