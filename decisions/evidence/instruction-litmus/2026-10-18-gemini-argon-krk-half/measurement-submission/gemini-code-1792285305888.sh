# 1. Run built-in example traces and verify the failure FENs
python3 krk_turn4_frozen_2.py --fen "8/8/8/4k3/8/3K4/8/1R6 w - - 0 1"

# 2. Inspect candidate White moves for the failing step directly
python3 krk_turn4_frozen_2.py --fen "8/8/8/3k4/1R6/3K4/8/8 w - - 2 2" --phase "P3" --play-mode "rank" --continuation "FR1" --step