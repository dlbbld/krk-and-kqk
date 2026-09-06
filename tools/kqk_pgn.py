#!/usr/bin/env python3
"""Turn kqk_daniel's `game` mode output into checked, headered PGN.

Every line comes from `kqk_daniel game`, which plays Daniel's candidate KQK
method against Black's worst-case defense (by the exact DTM table computed
from scratch — no tablebase read or needed).  This script does not invent or
retype a single move: it only replays the UCI moves kqk_daniel already chose,
through python-chess, so every move is checked for legality and the final
position is checked for checkmate before anything is printed.

Usage, matching tools/krk_pgn.py's convention:

    printf '8/8/8/8/8/8/2k2K2/6Q1 w - - 0 1\\n' \\
        | ./target/release/kqk_daniel game | .venv/bin/python tools/kqk_pgn.py
"""
import sys

import chess
import chess.pgn


def build_game(fen: str, uci_moves: list[str]) -> chess.pgn.Game:
    board = chess.Board(fen)
    game = chess.pgn.Game()
    game.headers["Event"] = "KQK candidate method (Daniel's cage + knight-distance rule)"
    game.headers["Site"] = "kqk_daniel, exhaustive fixpoint audit"
    game.headers["Variant"] = "From Position"
    game.headers["SetUp"] = "1"
    game.headers["FEN"] = fen
    game.headers["Result"] = "*"
    node = game
    for u in uci_moves:
        mv = chess.Move.from_uci(u)
        if mv not in board.legal_moves:
            raise ValueError(f"ILLEGAL move {u} at {board.fen()}")
        node = node.add_variation(mv)
        board.push(mv)
    if not board.is_checkmate():
        raise ValueError(f"final position is NOT checkmate: {board.fen()}")
    game.headers["Result"] = "1-0"
    return game


def main() -> None:
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        fen, moves_part = line.split(" | ")
        uci_moves = moves_part.split()
        game = build_game(fen, uci_moves)
        exporter = chess.pgn.StringExporter(headers=True, variations=False, comments=False)
        print(game.accept(exporter))
        print()


if __name__ == "__main__":
    main()
