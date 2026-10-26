# Witness lines (C12-threefold-black-first)

## REP2 / black-to-move: 1 affected starts, 2 distinct state instances

- state `8/5K1k/1R6/8/8/8/8/8 b - - 0 1` memory `1` detail: second occurrence reachable at state 5
  - start `8/5K1k/R7/8/8/8/8/8 w - - 0 1`; line (5 plies): 1. Rb6 {T-shuttle; 0} Kh8 2. Rc6 {T-shuttle; 1} Kh7 3. Rb6 {T-shuttle; 2}
  - final `8/5K1k/1R6/8/8/8/8/8 b - - 5 3` memory `3`; python-chess: rep2=True rep3=False claim3=False occurrences=2 hmc=5 mate=False stalemate=False 
- state `8/5K1k/1R6/8/8/8/8/8 b - - 0 1` memory `3` detail: second occurrence reachable at state 9
  - start `8/5K1k/R7/8/8/8/8/8 w - - 0 1`; line (9 plies): 1. Rb6 {T-shuttle; 0} Kh8 2. Rc6 {T-shuttle; 1} Kh7 3. Rb6 {T-shuttle; 2} Kh8 4. Rd6 {T-shuttle; 3} Kh7 5. Rb6 {T-shuttle; 4}
  - final `8/5K1k/1R6/8/8/8/8/8 b - - 9 5` memory `5`; python-chess: rep2=True rep3=True claim3=True occurrences=3 hmc=9 mate=False stalemate=False 

## REP2 / white-to-move: 1 affected starts, 2 distinct state instances

- state `7k/5K2/1R6/8/8/8/8/8 w - - 0 1` memory `1` detail: second occurrence reachable at state 6
  - start `8/5K1k/R7/8/8/8/8/8 w - - 0 1`; line (6 plies): 1. Rb6 {T-shuttle; 0} Kh8 2. Rc6 {T-shuttle; 1} Kh7 3. Rb6 {T-shuttle; 2} Kh8
  - final `7k/5K2/1R6/8/8/8/8/8 w - - 6 4` memory `3`; python-chess: rep2=True rep3=False claim3=False occurrences=2 hmc=6 mate=False stalemate=False 
- state `7k/5K2/1R6/8/8/8/8/8 w - - 0 1` memory `3` detail: second occurrence reachable at state 10
  - start `8/5K1k/R7/8/8/8/8/8 w - - 0 1`; line (10 plies): 1. Rb6 {T-shuttle; 0} Kh8 2. Rc6 {T-shuttle; 1} Kh7 3. Rb6 {T-shuttle; 2} Kh8 4. Rd6 {T-shuttle; 3} Kh7 5. Rb6 {T-shuttle; 4} Kh8
  - final `7k/5K2/1R6/8/8/8/8/8 w - - 10 6` memory `5`; python-chess: rep2=True rep3=True claim3=True occurrences=3 hmc=10 mate=False stalemate=False 

## REP3 / black-to-move: 1 affected starts, 1 distinct state instances

- state `8/5K1k/1R6/8/8/8/8/8 b - - 0 1` memory `1` detail: third occurrence reachable via state 5
  - start `8/5K1k/R7/8/8/8/8/8 w - - 0 1`; line (9 plies): 1. Rb6 {T-shuttle; 0} Kh8 2. Rc6 {T-shuttle; 1} Kh7 3. Rb6 {T-shuttle; 2} Kh8 4. Rd6 {T-shuttle; 3} Kh7 5. Rb6 {T-shuttle; 4}
  - final `8/5K1k/1R6/8/8/8/8/8 b - - 9 5` memory `5`; python-chess: rep2=True rep3=True claim3=True occurrences=3 hmc=9 mate=False stalemate=False 

## REP3 / white-to-move: 1 affected starts, 1 distinct state instances

- state `7k/5K2/1R6/8/8/8/8/8 w - - 0 1` memory `1` detail: third occurrence reachable via state 6
  - start `8/5K1k/R7/8/8/8/8/8 w - - 0 1`; line (10 plies): 1. Rb6 {T-shuttle; 0} Kh8 2. Rc6 {T-shuttle; 1} Kh7 3. Rb6 {T-shuttle; 2} Kh8 4. Rd6 {T-shuttle; 3} Kh7 5. Rb6 {T-shuttle; 4} Kh8
  - final `7k/5K2/1R6/8/8/8/8/8 w - - 10 6` memory `5`; python-chess: rep2=True rep3=True claim3=True occurrences=3 hmc=10 mate=False stalemate=False 

