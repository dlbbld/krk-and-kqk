"""Enumerate the KQK starting domain using only chess legality."""
import argparse
import hashlib
import json
from pathlib import Path

import chess


def placements():
    board = chess.Board.empty()
    board.turn = chess.WHITE
    white_king = chess.Piece(chess.KING, chess.WHITE)
    queen = chess.Piece(chess.QUEEN, chess.WHITE)
    black_king = chess.Piece(chess.KING, chess.BLACK)
    for wk in chess.SQUARES:
        board.set_piece_at(wk, white_king)
        for wq in chess.SQUARES:
            if wq == wk:
                continue
            board.set_piece_at(wq, queen)
            for bk in chess.SQUARES:
                if bk == wk or bk == wq:
                    continue
                board.set_piece_at(bk, black_king)
                if board.is_valid():
                    yield wk, wq, bk
                board.remove_piece_at(bk)
            board.remove_piece_at(wq)
        board.remove_piece_at(wk)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("report", type=Path)
    args = parser.parse_args()
    roots = b"".join(bytes(placement) for placement in placements())
    assert len(roots) % 3 == 0
    report = {
        "domain": "Legal KQK placements with White to move, clock zero and no castling or en passant",
        "ordering": "White king, White queen, Black king. Three unsigned square indices per placement, a1=0, in lexicographic order.",
        "chess_version": chess.__version__,
        "count": len(roots) // 3,
        "root_square_bytes_sha256": hashlib.sha256(roots).hexdigest(),
        "source_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
    }
    with args.report.open("x", encoding="utf-8") as handle:
        json.dump(report, handle, indent=2)
        handle.write("\n")
    print(f"Counted {report['count']} legal starting placements")


if __name__ == "__main__":
    main()
