# Independent Measurement Report: KRK Half-Board Endgame Method (v4)

## 1. Executive Summary & Verification Status

- **Execution Status**: `COMPLETED`
- **Completed Full Domain Enumeration**: `True`
- **Total Legal Starting Positions Examined**: `175,168` of `175,168`
- **Universally Successful Starts**: `175,168`
- **Failed Starts**: `0`
- **Peak RSS Memory**: `721.71 MB`

## 2. Quantitative Indicators

| Indicator | Measurement Result |
| :--- | :--- |
| Legal starting positions examined | **175,168** / 175,168 |
| Starts that mate under every choice and reply | **175,168** |
| Maximum L(s) across all starts | **47** |
| Mean L(s), weighting each starting position once | **21.984654731457802** |
| Failure types and number of affected starts | {} |
| DEEP RED direct mate mismatches | **0** |
| Nonterminal continuation & phase mismatches | **0** |
| One-move claim violations | **0** |
| Instruction-gap results | **0** |
| Total cache weight at completion | **19,995,171** / 20,000,000 |
| Peak RSS Memory | **721.71 MB** |
| Exhaustive run and draw checks complete? | **Yes** |

## 3. Cryptographic Source Identities

| Component | File Path | SHA-256 Digest |
| :--- | :--- | :--- |
| `instructions.md` | `/work/instructions.md` | `ef657f657acda977c252396d5537e5a15bd202da9ed5aa2f609126884d09fc0c` |
| `selector.py` | `/work/selector.py` | `88e995a6332f1c48af22c743712a0e9451f85731ca3b33a7d196cac9ff1a1ea4` |
| `selector_revised.py` | `/work/selector_revised.py` | `a97e9beec858204f8756dfb8ec3a15cbef1f566e0eeb9094f867c14af1ec2a47` |
| `harness_v4.py` | `/work/harness_v4.py` | `b3bd4de4056bf7b426dd2ea8870cbf17db32040c8cc246702acaba767b7d9ad7` |
| `harness_revised.py` | `/work/harness_revised.py` | `276f8bb294d7561bf9f0469903dd72ed7e5f2bf735700867bfef666fd2dcf134` |
| `controls_revised.py` | `/work/controls_revised.py` | `80d982b0a2923910675e75aad2d19d8c5b82d565128b77e36f5a5ab2062360ee` |

## 4. Successful Cohort Distribution

- **Successful Subset Count**: `175,168`
- **Successful Subset Max Longest Line**: `47` moves
- **Successful Subset Mean Longest Line**: `21.984654731457802` moves

### Longest Line Frequency Distribution

| Line Length (White Moves) | Start Count | Percentage |
| :--- | :--- | :--- |
| 1 | 168 | 0.10% |
| 2 | 456 | 0.26% |
| 3 | 424 | 0.24% |
| 4 | 1,356 | 0.77% |
| 5 | 840 | 0.48% |
| 6 | 2,012 | 1.15% |
| 7 | 2,096 | 1.20% |
| 8 | 4,084 | 2.33% |
| 9 | 5,592 | 3.19% |
| 10 | 6,104 | 3.48% |
| 11 | 9,144 | 5.22% |
| 12 | 5,916 | 3.38% |
| 13 | 5,476 | 3.13% |
| 14 | 3,264 | 1.86% |
| 15 | 4,880 | 2.79% |
| 16 | 6,792 | 3.88% |
| 17 | 7,604 | 4.34% |
| 18 | 8,640 | 4.93% |
| 19 | 7,792 | 4.45% |
| 20 | 3,260 | 1.86% |
| 21 | 3,680 | 2.10% |
| 22 | 5,556 | 3.17% |
| 23 | 7,436 | 4.25% |
| 24 | 6,984 | 3.99% |
| 25 | 7,088 | 4.05% |
| 26 | 1,800 | 1.03% |
| 27 | 3,432 | 1.96% |
| 28 | 3,932 | 2.24% |
| 29 | 5,316 | 3.03% |
| 30 | 6,396 | 3.65% |
| 31 | 5,144 | 2.94% |
| 32 | 2,736 | 1.56% |
| 33 | 1,664 | 0.95% |
| 34 | 2,664 | 1.52% |
| 35 | 3,024 | 1.73% |
| 36 | 4,004 | 2.29% |
| 37 | 3,924 | 2.24% |
| 38 | 2,812 | 1.61% |
| 39 | 1,808 | 1.03% |
| 40 | 904 | 0.52% |
| 41 | 1,424 | 0.81% |
| 42 | 1,640 | 0.94% |
| 43 | 1,912 | 1.09% |
| 44 | 1,928 | 1.10% |
| 45 | 1,416 | 0.81% |
| 46 | 584 | 0.33% |
| 47 | 60 | 0.03% |

## 5. Exemplary Longest Mating Line (PGN)

```pgn
[Event "KRK Half-Board Endgame Independent Measurement"]
[Site "/work"]
[Date "2026.11.01"]
[Round "1"]
[White "KRK Half-Board Method"]
[Black "Worst-Case Defender"]
[Result "1-0"]
[FEN "8/8/8/8/8/R7/2k5/K7 w - - 0 1"]
[LongestLineWhiteMoves "47"]
[MaxPlies "93"]

1. Ra8 { [%rule 1.2] [%phase 1] } Kc3 2. Ra2 { [%rule 1.1] [%phase 1] } Kb4 3. Rh2 { [%rule 2.R2] [%phase 2] } Kc3 4. Kb1 { [%rule 2.R5] [%phase 2] } Kd3 5. Kc1 { [%rule 2.R5] [%phase 2] } Ke3 6. Kd1 { [%rule 2.R5] [%phase 2] } Kf3 7. Ke1 { [%rule 2.R5] [%phase 2] } Kg4 8. Ra2 { [%rule 2.R2] [%phase 2] } Kh3 9. Kf1 { [%rule 2.R5] [%phase 2] } Kg3 10. Rb2 { [%rule 2.R6] [%phase 2] } Kh3 11. Kg1 { [%rule 2.R5] [%phase 2] } Kg4 12. Rb3 { [%rule 2.R1] [%phase 2] } Kf4 13. Kf2 { [%rule 2.R5] [%phase 2] } Ke4 14. Ke2 { [%rule 2.R5] [%phase 2] } Kd4 15. Rh3 { [%rule 2.R6] [%phase 2] } Kc4 16. Kd2 { [%rule 2.R5] [%phase 2] } Kb4 17. Kc2 { [%rule 2.R5] [%phase 2] } Ka4 18. Kb2 { [%rule 2.R5] [%phase 2] } Kb5 19. Rh4 { [%rule 2.R1] [%phase 2] } Kc5 20. Kc3 { [%rule 2.R5] [%phase 2] } Kd5 21. Kd3 { [%rule 2.R5] [%phase 2] } Ke5 22. Ra4 { [%rule 2.R6] [%phase 2] } Kf5 23. Ke3 { [%rule 2.R5] [%phase 2] } Kg5 24. Kf3 { [%rule 2.R5] [%phase 2] } Kh5 25. Kg3 { [%rule 2.R5] [%phase 2] } Kg6 26. Ra5 { [%rule 2.R1] [%phase 2] } Kf6 27. Kf4 { [%rule 2.R5] [%phase 2] } Ke6 28. Ke4 { [%rule 2.R5] [%phase 2] } Kd6 29. Rh5 { [%rule 2.R6] [%phase 2] } Kc6 30. Kd4 { [%rule 2.R5] [%phase 2] } Kb6 31. Kc4 { [%rule 2.R5] [%phase 2] } Ka6 32. Kb4 { [%rule 2.R5] [%phase 2] } Kb7 33. Rh6 { [%rule 2.R1] [%phase 2] } Kc7 34. Kc5 { [%rule 2.R5] [%phase 2] } Kd7 35. Kd5 { [%rule 2.R5] [%phase 2] } Ke7 36. Ra6 { [%rule 2.R6] [%phase 2] } Kf7 37. Ke5 { [%rule 2.R5] [%phase 2] } Kg7 38. Kf5 { [%rule 2.R5] [%phase 2] } Kh7 39. Kg5 { [%rule 2.R5] [%phase 2] } Kg8 40. Ra7 { [%rule 2.R1] [%phase 2] } Kf8 41. Kf6 { [%rule 2.R5] [%phase 2] } Ke8 42. Ke6 { [%rule 2.R5] [%phase 2] } Kd8 43. Rh7 { [%rule 2.R6] [%phase 2] } Kc8 44. Kd6 { [%rule 2.R5] [%phase 2] } Kb8 45. Kc6 { [%rule 2.R5] [%phase 2] } Ka8 46. Kb6 { [%rule 2.R5] [%phase 2] } Kb8 47. Rh8# { [%rule 2.R4] [%phase 2] } 1-0
```
