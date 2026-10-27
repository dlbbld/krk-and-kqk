# Witness lines (C03-failing-choice-stalemate)

## STALEMATE / T-wait: 1 affected starts, 1 distinct state instances

- state `k7/8/K7/8/8/8/8/7R w - - 0 1` memory `s` detail: stalemate
  - start `k7/8/K7/8/8/8/8/7R w - - 0 1`; line (1 plies): 1. Rb1 {T-wait; s}
  - final `k7/8/K7/8/8/8/8/1R6 b - - 1 1` memory `None`; python-chess: rep2=False rep3=False claim3=False occurrences=1 hmc=1 mate=False stalemate=True 

## RED / T-wait stalemate: 1 affected starts, 1 distinct state instances

- state `k7/8/K7/8/8/8/8/7R w - - 0 1` memory `s` detail: stalemate; rule continuation requires a Black move
  - start `k7/8/K7/8/8/8/8/7R w - - 0 1`; line (1 plies): 1. Rb1 {T-wait; s}
  - final `k7/8/K7/8/8/8/8/1R6 b - - 1 1` memory `None`; python-chess: rep2=False rep3=False claim3=False occurrences=1 hmc=1 mate=False stalemate=True 

