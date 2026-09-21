#!/usr/bin/env python3
"""Turn krk_multi's "fen | uci [| why]" lines into checked PGN.

    ./target/release/krk_multi king-follow-worst fwd-near pass \\
        < fens.txt | .venv/bin/python tools/krk_multi_pgn.py "Daniel's king rule"

Every move is replayed in python-chess and must be legal.  A line without a
third field, or with an empty one, must end in checkmate.  A line whose third
field is "repeats" must end in a position that already occurred in the same
line with the same side to move; this script checks that itself rather than
trusting the Rust side.  Anything else is printed as a failing line with the
reason krk_multi gave, still move-checked.
"""
import sys

import chess
import chess.pgn


def build(fen, uci, why, event):
    board = chess.Board(fen)
    seen = [board.epd()]
    game = chess.pgn.Game()
    game.headers["Event"] = event
    game.headers["Site"] = "krk_multi, exhaustive multi-valued fixpoint"
    game.headers["Variant"] = "From Position"
    game.headers["SetUp"] = "1"
    game.headers["FEN"] = fen
    node = game
    for u in uci:
        mv = chess.Move.from_uci(u)
        if mv not in board.legal_moves:
            raise SystemExit(f"ILLEGAL move {u} at {board.fen()} (line from {fen})")
        node = node.add_variation(mv)
        board.push(mv)
        seen.append(board.epd())
    if why in ("", "mate"):
        if not board.is_checkmate():
            raise SystemExit(f"NOT MATE at the end of the line from {fen}: {board.fen()}")
        game.headers["Result"] = "1-0"
    elif why == "repeats":
        if board.epd() not in seen[:-1]:
            raise SystemExit(f"NO REPEAT at the end of the line from {fen}: {board.fen()}")
        first = seen.index(board.epd())
        node.comment = (f"This position already stood after ply {first}: "
                        "the line repeats and never mates.")
        game.headers["Result"] = "*"
    else:
        node.comment = f"The line stops here: {why}."
        game.headers["Result"] = "*"
    return game


def main():
    event = sys.argv[1] if len(sys.argv) > 1 else "KRK half-board, krk_multi line"
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        parts = [p.strip() for p in line.split("|")]
        fen, uci = parts[0], parts[1].split()
        why = parts[2] if len(parts) > 2 else ""
        print(build(fen, uci, why, event), end="\n\n")


if __name__ == "__main__":
    main()
