"""Verify ordinary chess mechanics in rule-labelled review PGNs."""
import argparse
import hashlib
import json
from pathlib import Path

import chess
import chess.pgn


def verify_game(game):
    if game.errors:
        raise ValueError(f"PGN parse errors: {game.errors}")
    board = game.board()
    if not (
        board.is_valid()
        and board.turn == chess.WHITE
        and board.halfmove_clock == 0
    ):
        raise ValueError(f"Invalid starting position: {board.fen()}")
    material = sorted(piece.symbol() for piece in board.piece_map().values())
    if material != ["K", "Q", "k"]:
        raise ValueError(f"Unexpected starting material: {material}")
    start = board.fen()
    positions = []
    white_moves = 0
    for node in game.mainline():
        move = node.move
        if move not in board.legal_moves:
            raise ValueError(f"Illegal move {move.uci()} in {board.fen()}")
        if board.is_game_over():
            raise ValueError(f"Move beyond chess terminal in {board.fen()}")
        if board.turn:
            white_moves += 1
        positions.append({
            "fen": board.fen(),
            "move": move.uci(),
            "san": board.san(move),
            "comment": node.comment,
            "threefold_present": board.is_repetition(3),
            "fifty_move_present": board.is_fifty_moves(),
        })
        board.push(move)
    outcome = board.outcome(claim_draw=False)
    expected = outcome.result() if outcome else "*"
    declared = game.headers["Result"]
    recorded_draw_claim = (
        declared == "1/2-1/2" and outcome is None
        and (board.is_repetition(3) or board.is_fifty_moves())
    )
    if declared != expected and not recorded_draw_claim:
        raise ValueError(f"PGN result {declared} differs from physical result {expected} at {board.fen()}")
    return {
        "start_fen": start,
        "end_fen": board.fen(),
        "white_moves": white_moves,
        "actual_outcome": outcome.termination.name if outcome else None,
        "claimed_or_actual_result": declared,
        "claimable_draw_recorded": recorded_draw_claim,
        "final_threefold_present": board.is_repetition(3),
        "final_fifty_move_present": board.is_fifty_moves(),
        "positions": positions,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pgn", type=Path)
    parser.add_argument("report", type=Path)
    args = parser.parse_args()
    games = []
    with args.pgn.open(encoding="utf-8") as handle:
        while (game := chess.pgn.read_game(handle)) is not None:
            games.append(verify_game(game))
    if not games:
        raise ValueError("No PGNs were read")
    report = {
        "coverage": "Sample game chess legality, actual board history and terminal results",
        "mechanics_version": chess.__version__,
        "pgn_sha256": hashlib.sha256(args.pgn.read_bytes()).hexdigest(),
        "checker_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "games": games,
    }
    with args.report.open("x", encoding="utf-8") as handle:
        json.dump(report, handle, indent=2)
        handle.write("\n")
    print(f"Replayed {len(games)} sample games")


if __name__ == "__main__":
    main()
