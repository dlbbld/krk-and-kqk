# Witness lines (C08-state-cycle)

## CYCLE / state: 1 affected starts, 1 distinct state instances

- state `7k/5K2/R7/8/8/8/8/8 w - - 0 1` memory `loop` detail: component of 4 states
  - start `7k/5K2/R7/8/8/8/8/8 w - - 0 1`; line (4 plies): 1. Rb6 {T-shuttle; loop} Kh7 2. Ra6 {T-shuttle; loop} Kh8
  - final `7k/5K2/R7/8/8/8/8/8 w - - 4 3` memory `loop`; python-chess: rep2=True rep3=False claim3=False occurrences=2 hmc=4 mate=False stalemate=False line ends where the board+memory state first repeats

## REP2 / white-to-move: 1 affected starts, 2 distinct state instances

- state `7k/5K2/R7/8/8/8/8/8 w - - 0 1` memory `loop` detail: in a state cycle
  - start `7k/5K2/R7/8/8/8/8/8 w - - 0 1`; line (4 plies): 1. Rb6 {T-shuttle; loop} Kh7 2. Ra6 {T-shuttle; loop} Kh8
  - final `7k/5K2/R7/8/8/8/8/8 w - - 4 3` memory `loop`; python-chess: rep2=True rep3=False claim3=False occurrences=2 hmc=4 mate=False stalemate=False line loops a state cycle
- state `8/5K1k/1R6/8/8/8/8/8 w - - 0 1` memory `loop` detail: in a state cycle
  - start `7k/5K2/R7/8/8/8/8/8 w - - 0 1`; line (6 plies): 1. Rb6 {T-shuttle; loop} Kh7 2. Ra6 {T-shuttle; loop} Kh8 3. Rb6 {T-shuttle; loop} Kh7
  - final `8/5K1k/1R6/8/8/8/8/8 w - - 6 4` memory `loop`; python-chess: rep2=True rep3=False claim3=False occurrences=2 hmc=6 mate=False stalemate=False line loops a state cycle

## REP3 / white-to-move: 1 affected starts, 2 distinct state instances

- state `7k/5K2/R7/8/8/8/8/8 w - - 0 1` memory `loop` detail: in a state cycle
  - start `7k/5K2/R7/8/8/8/8/8 w - - 0 1`; line (8 plies): 1. Rb6 {T-shuttle; loop} Kh7 2. Ra6 {T-shuttle; loop} Kh8 3. Rb6 {T-shuttle; loop} Kh7 4. Ra6 {T-shuttle; loop} Kh8
  - final `7k/5K2/R7/8/8/8/8/8 w - - 8 5` memory `loop`; python-chess: rep2=True rep3=True claim3=True occurrences=3 hmc=8 mate=False stalemate=False line loops a state cycle
- state `8/5K1k/1R6/8/8/8/8/8 w - - 0 1` memory `loop` detail: in a state cycle
  - start `7k/5K2/R7/8/8/8/8/8 w - - 0 1`; line (10 plies): 1. Rb6 {T-shuttle; loop} Kh7 2. Ra6 {T-shuttle; loop} Kh8 3. Rb6 {T-shuttle; loop} Kh7 4. Ra6 {T-shuttle; loop} Kh8 5. Rb6 {T-shuttle; loop} Kh7
  - final `8/5K1k/1R6/8/8/8/8/8 w - - 10 6` memory `loop`; python-chess: rep2=True rep3=True claim3=True occurrences=3 hmc=10 mate=False stalemate=False line loops a state cycle

## REP2 / black-to-move: 1 affected starts, 2 distinct state instances

- state `7k/5K2/1R6/8/8/8/8/8 b - - 0 1` memory `loop` detail: in a state cycle
  - start `7k/5K2/R7/8/8/8/8/8 w - - 0 1`; line (5 plies): 1. Rb6 {T-shuttle; loop} Kh7 2. Ra6 {T-shuttle; loop} Kh8 3. Rb6 {T-shuttle; loop}
  - final `7k/5K2/1R6/8/8/8/8/8 b - - 5 3` memory `loop`; python-chess: rep2=True rep3=False claim3=False occurrences=2 hmc=5 mate=False stalemate=False line loops a state cycle
- state `8/5K1k/R7/8/8/8/8/8 b - - 0 1` memory `loop` detail: in a state cycle
  - start `7k/5K2/R7/8/8/8/8/8 w - - 0 1`; line (7 plies): 1. Rb6 {T-shuttle; loop} Kh7 2. Ra6 {T-shuttle; loop} Kh8 3. Rb6 {T-shuttle; loop} Kh7 4. Ra6 {T-shuttle; loop}
  - final `8/5K1k/R7/8/8/8/8/8 b - - 7 4` memory `loop`; python-chess: rep2=True rep3=False claim3=True occurrences=2 hmc=7 mate=False stalemate=False line loops a state cycle

## REP3 / black-to-move: 1 affected starts, 2 distinct state instances

- state `7k/5K2/1R6/8/8/8/8/8 b - - 0 1` memory `loop` detail: in a state cycle
  - start `7k/5K2/R7/8/8/8/8/8 w - - 0 1`; line (9 plies): 1. Rb6 {T-shuttle; loop} Kh7 2. Ra6 {T-shuttle; loop} Kh8 3. Rb6 {T-shuttle; loop} Kh7 4. Ra6 {T-shuttle; loop} Kh8 5. Rb6 {T-shuttle; loop}
  - final `7k/5K2/1R6/8/8/8/8/8 b - - 9 5` memory `loop`; python-chess: rep2=True rep3=True claim3=True occurrences=3 hmc=9 mate=False stalemate=False line loops a state cycle
- state `8/5K1k/R7/8/8/8/8/8 b - - 0 1` memory `loop` detail: in a state cycle
  - start `7k/5K2/R7/8/8/8/8/8 w - - 0 1`; line (11 plies): 1. Rb6 {T-shuttle; loop} Kh7 2. Ra6 {T-shuttle; loop} Kh8 3. Rb6 {T-shuttle; loop} Kh7 4. Ra6 {T-shuttle; loop} Kh8 5. Rb6 {T-shuttle; loop} Kh7 6. Ra6 {T-shuttle; loop}
  - final `8/5K1k/R7/8/8/8/8/8 b - - 11 6` memory `loop`; python-chess: rep2=True rep3=True claim3=True occurrences=3 hmc=11 mate=False stalemate=False line loops a state cycle

## FIFTY

- start `7k/5K2/R7/8/8/8/8/8 w - - 0 1`: 1. Rb6 {T-shuttle; loop} Kh7 2. Ra6 {T-shuttle; loop} Kh8 3. Rb6 {T-shuttle; loop} Kh7 4. Ra6 {T-shuttle; loop} Kh8 5. Rb6 {T-shuttle; loop} Kh7 6. Ra6 {T-shuttle; loop} Kh8 7. Rb6 {T-shuttle; loop} Kh7 8. Ra6 {T-shuttle; loop} Kh8 9. Rb6 {T-shuttle; loop} Kh7 10. Ra6 {T-shuttle; loop} Kh8 11. Rb6 {T-shuttle; loop} Kh7 12. Ra6 {T-shuttle; loop} Kh8 13. Rb6 {T-shuttle; loop} Kh7 14. Ra6 {T-shuttle; loop} Kh8 15. Rb6 {T-shuttle; loop} Kh7 16. Ra6 {T-shuttle; loop} Kh8 17. Rb6 {T-shuttle; loop} Kh7 18. Ra6 {T-shuttle; loop} Kh8 19. Rb6 {T-shuttle; loop} Kh7 20. Ra6 {T-shuttle; loop} Kh8 21. Rb6 {T-shuttle; loop} Kh7 22. Ra6 {T-shuttle; loop} Kh8 23. Rb6 {T-shuttle; loop} Kh7 24. Ra6 {T-shuttle; loop} Kh8 25. Rb6 {T-shuttle; loop} Kh7 26. Ra6 {T-shuttle; loop} Kh8 27. Rb6 {T-shuttle; loop} Kh7 28. Ra6 {T-shuttle; loop} Kh8 29. Rb6 {T-shuttle; loop} Kh7 30. Ra6 {T-shuttle; loop} Kh8 31. Rb6 {T-shuttle; loop} Kh7 32. Ra6 {T-shuttle; loop} Kh8 33. Rb6 {T-shuttle; loop} Kh7 34. Ra6 {T-shuttle; loop} Kh8 35. Rb6 {T-shuttle; loop} Kh7 36. Ra6 {T-shuttle; loop} Kh8 37. Rb6 {T-shuttle; loop} Kh7 38. Ra6 {T-shuttle; loop} Kh8 39. Rb6 {T-shuttle; loop} Kh7 40. Ra6 {T-shuttle; loop} Kh8 41. Rb6 {T-shuttle; loop} Kh7 42. Ra6 {T-shuttle; loop} Kh8 43. Rb6 {T-shuttle; loop} Kh7 44. Ra6 {T-shuttle; loop} Kh8 45. Rb6 {T-shuttle; loop} Kh7 46. Ra6 {T-shuttle; loop} Kh8 47. Rb6 {T-shuttle; loop} Kh7 48. Ra6 {T-shuttle; loop} Kh8 49. Rb6 {T-shuttle; loop} Kh7 50. Ra6 {T-shuttle; loop} Kh8 51. Rb6 {T-shuttle; loop} Kh7
  - final hmc 102, python-chess can_claim_fifty=True

