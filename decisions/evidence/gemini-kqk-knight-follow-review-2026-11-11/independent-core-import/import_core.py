import chess
import core

assert chess.__version__ == '1.11.2'
board = chess.Board('k7/2Q5/2K5/8/8/8/8/8 w - - 0 1')
assert board.is_valid()
result = core.select_phases_one_and_two(board)
print('Core imported with Python chess', chess.__version__)
print('Smoke API result:', result.phase, result.rule_id, [item.uci for item in result.candidates])
