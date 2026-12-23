"""Explore the 8 December King-Pursuit prototype from its recorded start.

For the adopted rules see checks/krk_king_pursuit_all_starts.py.
"""

import argparse
from pathlib import Path

import chess
import chess.pgn

from checks import active_krk_probe as study


WITNESS = (Path(__file__).resolve().parents[1] / "decisions" / "evidence"
           / "krk-king-pursuit-study" / "krk-active-king-longest.pgn")


def choices(board, phase):
    if board.turn == chess.BLACK:
        return {move: (phase, "Black reply") for move in board.legal_moves}
    return {
        move: (next_phase, reason)
        for move, _, next_phase, reason in study.choose(study.key(board), phase)
    }


def advance(board, phase, move):
    allowed = choices(board, phase)
    if move not in allowed:
        raise ValueError(f"{board.san(move)} is outside the King-Pursuit prototype at {board.fen()}")
    next_phase, _ = allowed[move]
    board.push(move)
    return next_phase


def verify():
    from checks.krk_dec1_audit import audit

    edges, lengths = audit()
    root = (study.key(study.start), "open")
    with WITNESS.open(encoding="utf-8") as source:
        game = chess.pgn.read_game(source)
    if game is None or game.errors or game.board().fen() != study.start.fen():
        raise ValueError("The saved longest game must start at the study position")
    board = game.board()
    phase = "open"
    white_moves = 0
    for move in game.mainline_moves():
        white_moves += int(board.turn == chess.WHITE)
        phase = advance(board, phase, move)
    if not board.is_checkmate() or white_moves != lengths[root]:
        raise ValueError("The saved game must reach checkmate at the graph maximum")
    print(f"{len(edges):,} reachable states. The saved game attains the maximum "
          f"of {white_moves} White moves.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("moves", nargs="*", help="moves from the study start in SAN, e.g. Rb3 Ke5")
    parser.add_argument("--verify", action="store_true", help="audit the study and replay the longest game")
    args = parser.parse_args()
    if args.verify:
        if args.moves:
            parser.error("--verify takes no moves")
        verify()
        return
    board = study.start.copy()
    phase = "open"
    for san in args.moves:
        try:
            phase = advance(board, phase, board.parse_san(san))
        except ValueError as error:
            parser.error(str(error))
    print(board.fen())
    if board.is_checkmate():
        print("Checkmate")
        return
    print(f"{'White' if board.turn else 'Black'} to move ({phase})")
    for move, (_, reason) in choices(board, phase).items():
        print(f"{board.san(move)}  {reason}")


if __name__ == "__main__":
    main()
