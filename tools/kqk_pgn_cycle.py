#!/usr/bin/env python3
"""Turn kqk_daniel's `trace_fails_uci` output into checked PGN.

Unlike tools/kqk_pgn.py (which requires the final position to be
checkmate), this is for lines that do NOT mate: the shipped policy
enters a repeating cycle and never delivers mate.  Every move is still
replayed through python-chess and checked for legality; the script also
confirms, independently of the Rust side, that the final position
genuinely repeats an earlier position in the SAME line (same side to
move, same king/queen/king squares) before printing "CYCLE" comments,
so a rust-side accounting bug can't fake a repeat that isn't really
there.

Usage:

    ./target/release/kqk_daniel trace_fails_uci \\
        | .venv/bin/python tools/kqk_pgn_cycle.py
"""
import sys

import chess
import chess.pgn


def build_game(fen: str, uci_moves: list[str], tag: str) -> chess.pgn.Game:
    board = chess.Board(fen)
    positions = [board.epd()]  # position 0 = the root; epd drops move counters
    game = chess.pgn.Game()
    game.headers["Event"] = "KQK candidate method (Daniel's cage + knight-distance rule) - FAILING LINE"
    game.headers["Site"] = "kqk_daniel, exhaustive fixpoint audit, tie-break-only reading"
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
        positions.append(board.epd())

    final = positions[-1]
    if tag == "CYCLE":
        repeat_at = None
        for i, p in enumerate(positions[:-1]):
            if p == final:
                repeat_at = i
                break
        if repeat_at is None:
            raise ValueError(
                "rust side claimed CYCLE but no earlier position in this "
                "line matches the final one - NOT trusting the claim"
            )
        node.comment = (
            f"repeats position {repeat_at} (after {'White' if repeat_at % 2 == 0 else 'Black'}'s "
            f"move {(repeat_at + 1) // 2}) - the policy never mates from here"
        )
    elif tag == "OPEN":
        node.comment = "line cut off before a repeat was detected (increase max_steps)"
    else:
        raise ValueError(f"unknown tag {tag!r}")
    return game


def main() -> None:
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        fen, moves_part, tag = line.split(" | ")
        uci_moves = moves_part.split()
        game = build_game(fen, uci_moves, tag)
        exporter = chess.pgn.StringExporter(headers=True, variations=False, comments=True)
        print(game.accept(exporter))
        print()


if __name__ == "__main__":
    main()
