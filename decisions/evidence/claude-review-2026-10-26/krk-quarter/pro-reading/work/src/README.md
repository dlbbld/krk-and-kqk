# Running the first-reading implementation

Requires Python 3 and python-chess (tested with 1.11.2).

```sh
# play the method from a FEN, every White move labelled with its rule
python3 /work/src/krk_play.py "8/8/8/3k4/8/8/8/K6R w - - 0 1"
#   --white first|last|i,j,...   pick among tied candidates (UCI order)
#   --black defend|uci,uci,...   my Black heuristic, or forced replies

# list every candidate the instructions allow in one position
python3 /work/src/krk_probe.py "8/8/8/8/1k2KR2/8/8/8 w - - 0 1"            # method start
python3 /work/src/krk_probe.py "k7/7R/1K6/8/8/8/8/8 w - - 0 1" rule:C1   # with memory

# regenerate /work/games.md
python3 /work/src/make_games.py
```

`krk_method.py` holds the method. `candidates(board, state)` returns all allowed
moves with rule labels; `after_black(board, cand)` gives the memory for White's next turn.
Instruction gaps raise `InstructionGap(rule, fen, detail)`; there is no fallback move.
