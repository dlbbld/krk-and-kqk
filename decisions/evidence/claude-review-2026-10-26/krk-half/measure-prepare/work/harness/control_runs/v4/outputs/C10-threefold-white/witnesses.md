# Witness lines (C10-threefold-white)

## REP2 / white-to-move: 1 affected starts, 3 distinct state instances

- state `7k/5K2/R7/8/8/8/8/8 w - - 0 1` memory `0` detail: second occurrence reachable at state 4
  - start `7k/5K2/R7/8/8/8/8/8 w - - 0 1`; line (4 plies): 1. Rb6 {T-shuttle; 0} Kh7 2. Ra6 {T-shuttle; 1} Kh8
  - final `7k/5K2/R7/8/8/8/8/8 w - - 4 3` memory `2`; python-chess: rep2=True rep3=False claim3=False occurrences=2 hmc=4 mate=False stalemate=False 
- state `7k/5K2/R7/8/8/8/8/8 w - - 0 1` memory `2` detail: second occurrence reachable at state 8
  - start `7k/5K2/R7/8/8/8/8/8 w - - 0 1`; line (8 plies): 1. Rb6 {T-shuttle; 0} Kh7 2. Ra6 {T-shuttle; 1} Kh8 3. Rb6 {T-shuttle; 2} Kh7 4. Ra6 {T-shuttle; 3} Kh8
  - final `7k/5K2/R7/8/8/8/8/8 w - - 8 5` memory `4`; python-chess: rep2=True rep3=True claim3=True occurrences=3 hmc=8 mate=False stalemate=False 
- state `8/5K1k/1R6/8/8/8/8/8 w - - 0 1` memory `1` detail: second occurrence reachable at state 6
  - start `7k/5K2/R7/8/8/8/8/8 w - - 0 1`; line (6 plies): 1. Rb6 {T-shuttle; 0} Kh7 2. Ra6 {T-shuttle; 1} Kh8 3. Rb6 {T-shuttle; 2} Kh7
  - final `8/5K1k/1R6/8/8/8/8/8 w - - 6 4` memory `3`; python-chess: rep2=True rep3=False claim3=False occurrences=2 hmc=6 mate=False stalemate=False 

## REP2 / black-to-move: 1 affected starts, 2 distinct state instances

- state `7k/5K2/1R6/8/8/8/8/8 b - - 0 1` memory `1` detail: second occurrence reachable at state 5
  - start `7k/5K2/R7/8/8/8/8/8 w - - 0 1`; line (5 plies): 1. Rb6 {T-shuttle; 0} Kh7 2. Ra6 {T-shuttle; 1} Kh8 3. Rb6 {T-shuttle; 2}
  - final `7k/5K2/1R6/8/8/8/8/8 b - - 5 3` memory `3`; python-chess: rep2=True rep3=False claim3=False occurrences=2 hmc=5 mate=False stalemate=False 
- state `8/5K1k/R7/8/8/8/8/8 b - - 0 1` memory `2` detail: second occurrence reachable at state 7
  - start `7k/5K2/R7/8/8/8/8/8 w - - 0 1`; line (7 plies): 1. Rb6 {T-shuttle; 0} Kh7 2. Ra6 {T-shuttle; 1} Kh8 3. Rb6 {T-shuttle; 2} Kh7 4. Ra6 {T-shuttle; 3}
  - final `8/5K1k/R7/8/8/8/8/8 b - - 7 4` memory `4`; python-chess: rep2=True rep3=False claim3=True occurrences=2 hmc=7 mate=False stalemate=False 

## REP3 / white-to-move: 1 affected starts, 1 distinct state instances

- state `7k/5K2/R7/8/8/8/8/8 w - - 0 1` memory `0` detail: third occurrence reachable via state 4
  - start `7k/5K2/R7/8/8/8/8/8 w - - 0 1`; line (8 plies): 1. Rb6 {T-shuttle; 0} Kh7 2. Ra6 {T-shuttle; 1} Kh8 3. Rb6 {T-shuttle; 2} Kh7 4. Ra6 {T-shuttle; 3} Kh8
  - final `7k/5K2/R7/8/8/8/8/8 w - - 8 5` memory `4`; python-chess: rep2=True rep3=True claim3=True occurrences=3 hmc=8 mate=False stalemate=False 

