# Witness lines (C09-twofold-white-only)

## REP2 / white-to-move: 1 affected starts, 1 distinct state instances

- state `7k/5K2/R7/8/8/8/8/8 w - - 0 1` memory `0` detail: second occurrence reachable at state 4
  - start `7k/5K2/R7/8/8/8/8/8 w - - 0 1`; line (4 plies): 1. Rb6 {T-shuttle; 0} Kh7 2. Ra6 {T-shuttle; 1} Kh8
  - final `7k/5K2/R7/8/8/8/8/8 w - - 4 3` memory `2`; python-chess: rep2=True rep3=False claim3=False occurrences=2 hmc=4 mate=False stalemate=False 

## Longest mating line (success cohort)

```
[SetUp "1"]
[FEN "7k/5K2/R7/8/8/8/8/8 w - - 0 1"]

1. Rb6 {T-shuttle; 0} Kh7 2. Ra6 {T-shuttle; 1} Kh8 3. Rh6# {T-mate; 2}
```

