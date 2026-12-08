from io import StringIO
from pathlib import Path
import json

import chess
import chess.pgn
import selector

summary = json.loads(Path("/work/summary.json").read_text())
witness = summary["primary_witness"]
pgn = '[SetUp "1"]\n[FEN "' + witness["start_fen"] + '"]\n[Result "1-0"]\n\n' + witness["pgn_with_rules"]
game = chess.pgn.read_game(StringIO(pgn))
assert not game.errors
board = game.board()
assert board.is_valid()
state = selector.MethodState()
history = [(board.board_fen(), board.turn)]
count = 0
for node in game.mainline():
    assert node.move in board.legal_moves
    if board.turn == chess.WHITE:
        choice, = [c for c in selector.select_moves(board, state).candidates if c.move == node.move and c.rule == node.comment]
        count += 1
    else:
        state = choice.next_state
    board.push(node.move)
    history.append((board.board_fen(), board.turn))
assert board.is_checkmate()
assert count == witness["longest_white_moves"] == summary["all_starts_max_L"]
assert len(history) == len(set(history))
print(f"Validated all plies and rules in Gemini's {count}-move longest witness.")
