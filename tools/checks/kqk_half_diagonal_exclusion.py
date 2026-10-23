"""Independent legality/cage oracle for the diagonal B1 exclusion witnesses."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess

import chess

ROOT = Path(__file__).resolve().parents[2]


def transform(square, orientation):
    x, y = chess.square_file(square), chess.square_rank(square)
    if orientation & 1:
        x = 7 - x
    if orientation & 2:
        y = 7 - y
    if orientation & 4:
        x, y = y, x
    return chess.square(x, y)


def cages(king, queen, black):
    return [name for name, coordinate in (("rank", chess.square_rank), ("file", chess.square_file))
            if (coordinate(king) - coordinate(queen)) * (coordinate(black) - coordinate(queen)) < 0]


def knight(a, b):
    return sorted((abs(chess.square_file(a) - chess.square_file(b)),
                   abs(chess.square_rank(a) - chess.square_rank(b)))) == [1, 2]


def witnesses():
    cases = []
    for orientation in range(8):
        def t(name):
            return transform(chess.parse_square(name), orientation)
        king, queen, black = t("d6"), t("d8"), t("b7")
        board = chess.Board(None)
        for square, kind, color in ((king, chess.KING, chess.WHITE),
                                    (queen, chess.QUEEN, chess.WHITE),
                                    (black, chess.KING, chess.BLACK)):
            board.set_piece_at(square, chess.Piece(kind, color))
        board.turn = chess.WHITE
        assert board.is_valid() and not cages(king, queen, black)
        proposal, adopted = [], []
        for move in list(board.legal_moves):
            if move.from_square != queen:
                continue
            dest = move.to_square
            if chess.square_distance(dest, black) <= 1 and chess.square_distance(dest, king) > 1:
                continue
            if not cages(king, dest, black):
                continue
            proposal.append(move.uci())
            if not any(chess.square_distance(black, corner) == 1 and knight(dest, corner)
                       for corner in (chess.A1, chess.A8, chess.H1, chess.H8)):
                adopted.append(move.uci())
        first = chess.Move(queen, t("c7"))
        assert proposal == [first.uci()] and not adopted
        start = board.fen()
        line = [first, chess.Move(black, t("a8")), chess.Move(king, t("c6"))]
        for move in line:
            assert move in board.legal_moves
            board.push(move)
        assert board.is_stalemate()
        cases.append({"orientation": orientation, "start": start,
                      "unfiltered_safe_cage_builders": proposal, "adopted_B1_candidates": adopted,
                      "counterfactual_line": [move.uci() for move in line],
                      "final": board.fen(), "stalemate": True})
    return cases


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    result = {"source_commit": subprocess.check_output(
        ["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip(),
        "checker_sha256_lf": hashlib.sha256(Path(__file__).read_bytes().replace(b"\r\n", b"\n")).hexdigest(),
        "python_chess_version": chess.__version__, "cases": witnesses()}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print("PASS: raw/filtered B1 candidates and legal stalemate in all eight symmetries.")


if __name__ == "__main__":
    main()
