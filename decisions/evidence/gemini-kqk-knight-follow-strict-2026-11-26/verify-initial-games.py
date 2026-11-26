"""Replay the strict review's rule-labelled initial games without author data."""
from pathlib import Path
import re

import chess
import selector


def complete_line(lines):
    board, state = None, selector.MethodState()
    sequence = []
    for raw in lines:
        if not re.match(r"^\| \d+ \|", raw):
            continue
        cells = [part.strip() for part in raw.strip("|").split(" | ")]
        _, fen, memory, rule_cell, white_options, chosen, _, reply_cell = cells
        fen = fen.strip("`")
        if board is None:
            board = chess.Board(fen)
            assert board.is_valid() and board.turn == chess.WHITE
        assert board.fen() == fen, (board.fen(), fen)
        assert memory.strip("`") == state.describe(), (memory, state)
        rule = re.search(r"\*\*(\d+\.\d+)\*\*", rule_cell)[1]
        move = chess.Move.from_uci(re.search(r"`([a-h][1-8][a-h][1-8])`", chosen)[1])
        result = selector.select_moves(board, state)
        listed = set(re.findall(r"`([a-h][1-8][a-h][1-8])`", white_options))
        assert listed == {c.move.uci() for c in result.candidates}
        (choice,) = [c for c in result.candidates if c.move == move and c.rule == rule]
        assert move in board.legal_moves
        board.push(move)
        sequence.append(rule)
        replies = re.findall(r"`([a-h][1-8][a-h][1-8])`", reply_cell)
        if replies:
            move = chess.Move.from_uci(replies[0])
            assert move in board.legal_moves
            board.push(move)
            state = choice.next_state
        else:
            assert choice.next_state.mode == "terminal" and board.is_checkmate()
    assert board is not None and board.is_checkmate()
    return sequence


def main():
    data = Path("/work/games.md").read_text()
    parts = re.split(r"^## Game \d+[^\n]*\n", data, flags=re.M)[1:]
    assert 3 <= len(parts) <= 5
    for n, segment in enumerate(parts, 1):
        sequence = complete_line(segment.splitlines())
        print(f"Game {n}: {len(sequence)} White moves, rules {', '.join(dict.fromkeys(sequence))}.")


if __name__ == "__main__":
    main()
