import json
from pathlib import Path
import chess
import kqk_method as method

witness = json.loads(Path("/work/summary.json").read_text())["longest_witness"]
board = chess.Board(witness["start_fen"])
memory = method.STATE_START
states = [(board.board_fen(), board.turn)]
assert len(witness["line"]) == witness["length"]
for entry in witness["line"]:
    result = method.select_white_moves(board, memory)
    move = chess.Move.from_uci(entry["white_move"])
    (choice,) = [c for c in result.choices if c.move == move and c.rule == entry["rule"]]
    assert result.phase == entry["phase"] and move in board.legal_moves
    board.push(move)
    states.append((board.board_fen(), board.turn))
    reply = entry["black_reply"]
    if reply:
        move = chess.Move.from_uci(reply)
        assert move in board.legal_moves
        board.push(move)
        memory = method.next_remembered_state_after_black_move(board, choice)
        states.append((board.board_fen(), board.turn))
    else:
        assert choice.rule in method.TERMINAL_RULES and board.is_checkmate()
assert board.is_checkmate() and len(states) == len(set(states))
print(f"Replayed all {witness['length']} White moves with their rules and all Black replies, through checkmate.")
