"""Check board annotations and the two transposed teaching games in the book."""
from html.parser import HTMLParser
from pathlib import Path
import unittest

import chess
import chess.pgn


METHODS = Path(__file__).resolve().parents[1] / "docs" / "methods"


class BookBoards(HTMLParser):
    def __init__(self):
        super().__init__()
        self.figures = []

    def handle_starttag(self, tag, attrs):
        if tag == "figure":
            self.figures.append(dict(attrs))


class MethodBookTests(unittest.TestCase):
    def test_arrows_checks_and_escape_squares(self):
        book = BookBoards()
        book.feed((METHODS / "illustrated/krk-half-board-method-book.html").read_text(encoding="utf-8"))
        self.assertTrue(book.figures)
        for figure in book.figures:
            with self.subTest(position=figure["data-pos"]):
                board = chess.Board(None)
                for square, piece in zip(figure["data-pos"].split(), "KRk", strict=True):
                    board.set_piece_at(chess.parse_square(square), chess.Piece.from_symbol(piece))
                board.turn = "data-turn" not in figure
                self.assertTrue(board.is_valid())
                for key in ("data-moves", "data-alternatives"):
                    for arrow in figure.get(key, "").split():
                        self.assertIn(chess.Move.from_uci(arrow), board.legal_moves)
                if "data-exits" in figure:
                    self.assertFalse(board.turn)
                    self.assertEqual(set(figure["data-exits"].split()),
                                     {chess.square_name(m.to_square) for m in board.legal_moves})
                if board.is_check():
                    self.assertIn(figure.get("data-control"), ("rank", "file"))
                self.assertEqual(board.is_checkmate(), figure.get("data-turn") == "mate")

    def test_rank_and_file_games_match_through_every_variation(self):
        def read_game(name):
            with (METHODS / "examples" / name).open(encoding="utf-8") as stream:
                game = chess.pgn.read_game(stream)
            self.assertFalse(game.errors)
            return game

        def compare(rank, file):
            self.assertEqual(rank.board().transform(chess.flip_diagonal).board_fen(),
                             file.board().board_fen())
            self.assertEqual(rank.comment.replace("2.R", "2.F"), file.comment)
            if rank.is_end():
                self.assertTrue(rank.board().is_checkmate())
            for r, f in zip(rank.variations, file.variations, strict=True):
                compare(r, f)

        compare(read_game("krk-half-method-book-game.pgn"),
                read_game("krk-half-method-book-file-game.pgn"))
