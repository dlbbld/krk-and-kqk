# List all candidate moves (with rule labels and next state) for a FEN position:
python3 krk_half_board.py candidates "8/8/8/8/8/8/1R6/k1K5 w - - 0 1"

# Play out a full game from a FEN position (against Black's first legal reply or random legal reply) and label each move's selecting rule:
python3 krk_half_board.py play "k7/8/8/8/8/8/8/K6R w - - 0 1"