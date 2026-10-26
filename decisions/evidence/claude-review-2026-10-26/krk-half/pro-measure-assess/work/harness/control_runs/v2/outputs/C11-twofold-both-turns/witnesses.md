# Witness lines (C11-twofold-both-turns)

## REP2 / black-to-move: 1 affected starts, 1 distinct state instances

- state `8/5K1k/1R6/8/8/8/8/8 b - - 0 1` memory `1` detail: second occurrence reachable at state 5
  - start `8/5K1k/R7/8/8/8/8/8 w - - 0 1`; line (5 plies): 1. Rb6 {T-shuttle; 0} Kh8 2. Rc6 {T-shuttle; 1} Kh7 3. Rb6 {T-shuttle; 2}
  - final `8/5K1k/1R6/8/8/8/8/8 b - - 5 3` memory `3`; python-chess: rep2=True rep3=False claim3=False occurrences=2 hmc=5 mate=False stalemate=False 

## REP2 / white-to-move: 1 affected starts, 1 distinct state instances

- state `7k/5K2/1R6/8/8/8/8/8 w - - 0 1` memory `1` detail: second occurrence reachable at state 6
  - start `8/5K1k/R7/8/8/8/8/8 w - - 0 1`; line (6 plies): 1. Rb6 {T-shuttle; 0} Kh8 2. Rc6 {T-shuttle; 1} Kh7 3. Rb6 {T-shuttle; 2} Kh8
  - final `7k/5K2/1R6/8/8/8/8/8 w - - 6 4` memory `3`; python-chess: rep2=True rep3=False claim3=False occurrences=2 hmc=6 mate=False stalemate=False 

## Longest mating line (success cohort)

```
[SetUp "1"]
[FEN "8/5K1k/R7/8/8/8/8/8 w - - 0 1"]

1. Rb6 {T-shuttle; 0} Kh8 2. Rc6 {T-shuttle; 1} Kh7 3. Rb6 {T-shuttle; 2} Kh8 4. Rh6# {T-mate; 3}
```

