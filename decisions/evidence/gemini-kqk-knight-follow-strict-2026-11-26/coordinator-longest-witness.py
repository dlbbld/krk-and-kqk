"""Produce a rule-labelled witness from the coordinator's blind measurement."""
from functools import lru_cache
from pathlib import Path
import json

import chess
import chess.pgn
import selector


def stable_board(position):
    return chess.Board(f"{position} w - - 0 1")


@lru_cache(maxsize=None)
def longest(position, memory):
    board = stable_board(position)
    result = selector.select_moves(board, memory)
    candidates = []
    for choice in result.candidates:
        assert choice.move in board.legal_moves
        board.push(choice.move)
        if board.is_checkmate():
            candidates.append((1, choice.move.uci(), choice.rule, None, choice.next_state))
        else:
            for black in board.legal_moves:
                board.push(black)
                tail = longest(board.board_fen(), choice.next_state)
                candidates.append((tail[0] + 1, choice.move.uci(), choice.rule, black.uci(), choice.next_state))
                board.pop()
        board.pop()
    assert candidates
    return max(candidates, key=lambda entry: entry[:2])


def main():
    result = json.loads(Path("/work/full/summary.json").read_text())
    length = result["pre_repetition_length_maximum"]
    roots = (line.split("\t") for line in Path("/work/full/per-start.tsv").read_text().splitlines())
    fen = next(row[0] for row in roots if row[1] == str(length))
    board = chess.Board(fen)
    game = chess.pgn.Game()
    game.setup(board)
    game.headers["Event"] = "Blind strict-selector coordinator witness"
    game.headers["Result"] = "1-0"
    node = game
    memory = selector.MethodState()
    line = []
    for remaining in reversed(range(1, length + 1)):
        number, white, rule, black, next_memory = longest(board.board_fen(), memory)
        assert number == remaining
        move = chess.Move.from_uci(white)
        assert move in board.legal_moves
        row = {"fen": board.fen(), "memory": memory.describe(), "white": white, "rule": rule, "black": black}
        line.append(row)
        node = node.add_variation(move)
        node.comment = f"[%rule {rule}] {memory.describe()}"
        board.push(move)
        if black:
            move = chess.Move.from_uci(black)
            assert move in board.legal_moves
            node = node.add_variation(move)
            board.push(move)
        memory = next_memory
    assert board.is_checkmate()
    Path("/work/full/longest.pgn").write_text(str(game) + "\n")
    Path("/work/full/longest.json").write_text(json.dumps({"fen": fen, "length": length, "line": line}, indent=2) + "\n")
    print("Verified length", length, "from", fen)


if __name__ == "__main__":
    main()
