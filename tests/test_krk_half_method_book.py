"""Check board annotations and the two transposed teaching games in the book."""
from html.parser import HTMLParser
from io import StringIO
from pathlib import Path
import unittest

import chess
import chess.pgn


METHODS = Path(__file__).resolve().parents[1] / "docs" / "methods"


class BookBoards(HTMLParser):
    def __init__(self):
        super().__init__()
        self.figures = []
        self.scores = {}
        self.score_id = None
        self.text = []

    def handle_starttag(self, tag, attrs):
        if tag == "figure":
            self.figures.append(dict(attrs))
        if tag == "pre":
            self.score_id = dict(attrs)["id"]
            self.scores[self.score_id] = ""

    def handle_data(self, data):
        self.text.append(data)
        if self.score_id:
            self.scores[self.score_id] += data

    def handle_endtag(self, tag):
        if tag == "pre":
            self.score_id = None


class MethodBookTests(unittest.TestCase):
    def test_five_copyable_games_and_the_teaching_main_lines(self):
        book = BookBoards()
        book.feed((METHODS / "illustrated/krk-half-board-method-book.html").read_text(encoding="utf-8"))
        self.assertNotRegex(" ".join(book.text), r"\b2\.[RF][1-7]\b|\(rule [01]\.\d\)")
        games = {}
        for key, plies in (("pgn", 73), ("longest-file-pgn", 73), ("old-pgn", 93),
                           ("rank-pgn", 37), ("file-pgn", 37)):
            game = chess.pgn.read_game(StringIO(book.scores[key]))
            self.assertFalse(game.errors)
            self.assertEqual(len(list(game.mainline_moves())), plies)
            self.assertTrue(game.end().board().is_checkmate())
            games[key] = game
        for key in ("pgn", "old-pgn"):
            # After the build, the rook's rank separates the kings on every subsequent White turn.
            for node in list(games[key].mainline())[3::2]:
                board = node.board()
                rook_rank = chess.square_rank(next(iter(board.pieces(chess.ROOK, chess.WHITE))))
                king_ranks = [chess.square_rank(board.king(color)) for color in (chess.WHITE, chess.BLACK)]
                self.assertLess(min(king_ranks), rook_rank)
                self.assertLess(rook_rank, max(king_ranks))
        self.assertEqual(games["pgn"].board(), games["old-pgn"].board())
        rank_game, file_game = games["pgn"], games["longest-file-pgn"]
        for rank_node, file_node in zip([rank_game, *rank_game.mainline()],
                                        [file_game, *file_game.mainline()], strict=True):
            self.assertEqual(rank_node.board().transform(chess.flip_diagonal), file_node.board())
            self.assertEqual(rank_node.comment, file_node.comment)
        for key, filename in (("rank-pgn", "krk-half-method-book-game.pgn"),
                              ("file-pgn", "krk-half-method-book-file-game.pgn")):
            self.assertEqual(book.scores[key].strip(), (METHODS / "examples" / filename).read_text(encoding="utf-8").strip())
        for axis in ("rank", "file"):
            with (METHODS / "examples" / f"krk-half-explanation-{axis}.pgn").open(encoding="utf-8") as stream:
                source = chess.pgn.read_game(stream)
            teaching = games[f"{axis}-pgn"]
            self.assertEqual(teaching.board(), source.board())
            self.assertEqual(list(teaching.mainline_moves()), list(source.mainline_moves()))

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
            self.assertEqual(rank.comment, file.comment)
            if rank.is_end():
                self.assertTrue(rank.board().is_checkmate())
            for r, f in zip(rank.variations, file.variations, strict=True):
                compare(r, f)

        compare(read_game("krk-half-method-book-game.pgn"),
                read_game("krk-half-method-book-file-game.pgn"))
