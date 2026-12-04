"""Check the board annotations, transposed lessons and game scores in the book."""
from html.parser import HTMLParser
from io import StringIO
from pathlib import Path
import re
import sys
import unittest

import chess
import chess.pgn

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import sync_method_book  # noqa: E402


METHODS = Path(__file__).resolve().parents[1] / "docs" / "methods"


def file_play_comment(rank_comment):
    """Reflect the rank-play rule numbers and the two directional rule names used in the rank-game comments."""
    return (rank_comment.replace("Tighten the rank cage", "Tighten the file cage").replace("File mate", "Rank mate")
            .replace("2.R", "2.F"))


class BookBoards(HTMLParser):
    def __init__(self):
        super().__init__()
        self.figures = []
        self.lesson_figures = {"chapter-rank-play": [], "chapter-directions": []}
        self.lesson = None
        self.parent_lessons = []
        self.in_caption = False
        self.in_notation = False
        self.scores = {}
        self.score_id = None
        self.text = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "section":
            self.parent_lessons.append(self.lesson)
            label = attrs.get("aria-labelledby")
            if label in self.lesson_figures:
                self.lesson = label
        if tag == "figure":
            self.figures.append(attrs)
            if self.lesson:
                self.lesson_figures[self.lesson].append((attrs, [], []))
        if tag == "figcaption":
            self.in_caption = True
        if tag == "span" and attrs.get("class") == "notation":
            self.in_notation = True
        if tag == "pre":
            self.score_id = attrs["id"]
            self.scores[self.score_id] = ""

    def handle_data(self, data):
        self.text.append(data)
        if self.in_notation and self.lesson:
            self.lesson_figures[self.lesson][-1][1].append(data)
        if self.in_caption and self.lesson:
            self.lesson_figures[self.lesson][-1][2].append(data)
        if self.score_id:
            self.scores[self.score_id] += data

    def handle_endtag(self, tag):
        if tag == "section":
            self.lesson = self.parent_lessons.pop()
        if tag == "span":
            self.in_notation = False
        if tag == "figcaption":
            self.in_caption = False
        if tag == "pre":
            self.score_id = None


class MethodBookTests(unittest.TestCase):
    def test_copyable_games_and_the_teaching_main_lines(self):
        book = BookBoards()
        book.feed((METHODS / "book/krk-half-board-method-book.html").read_text(encoding="utf-8"))
        games = {}
        for key, plies in (("pgn", 73), ("longest-file-pgn", 73), ("old-pgn", 93), ("file-old-pgn", 93),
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
        for rank_key, file_key in (("pgn", "longest-file-pgn"), ("old-pgn", "file-old-pgn")):
            rank_game, file_game = games[rank_key], games[file_key]
            for rank_node, file_node in zip([rank_game, *rank_game.mainline()],
                                            [file_game, *file_game.mainline()], strict=True):
                self.assertEqual(rank_node.board().transform(chess.flip_diagonal), file_node.board())
                self.assertEqual(file_play_comment(rank_node.comment), file_node.comment)
        for key, filename in (("rank-pgn", "krk-half-method-book-game.pgn"),
                              ("file-pgn", "krk-half-method-book-file-game.pgn")):
            self.assertEqual(book.scores[key].strip(), (METHODS / "examples" / filename).read_text(encoding="utf-8").strip())
        for axis in ("rank", "file"):
            with (METHODS / "examples" / f"krk-half-explanation-{axis}.pgn").open(encoding="utf-8") as stream:
                source = chess.pgn.read_game(stream)
            teaching = games[f"{axis}-pgn"]
            self.assertEqual(teaching.board(), source.board())
            self.assertEqual(list(teaching.mainline_moves()), list(source.mainline_moves()))

    def test_formal_identifiers_in_source_order_and_place(self):
        html = (METHODS / "book/krk-half-board-method-book.html").read_text(encoding="utf-8")
        source = sync_method_book.Source(sync_method_book.HALF,
                                         (METHODS / "krk-half-board-method.md").read_text(encoding="utf-8"))
        _, stale = sync_method_book.synchronized(html, source)
        self.assertEqual(stale, [], "run tools/sync_method_book.py --write")
        names = {rule: re.match(r"\*\*(\S+) (.+?)\.\*\*", source.blocks[rule])[2] for rule in source.rules}
        self.assertEqual(len(names), 20)

        def chapter(label):
            return re.search(r'<article\b[^>]*aria-labelledby="' + label + r'"[^>]*>(.*?)</article>', html, re.S)[1]

        def labelled(text, prefix):
            return re.findall(r'<p id="' + prefix + r'[^"]+"><strong>(\d\.[RF]?\d) ([^<]+)\.</strong>', text)

        # The playing instructions quote every rule with its identifier and name in source order.
        self.assertEqual(labelled(chapter("chapter-instructions"), "guide-"), list(names.items()))
        # Each phase opens with its complete rules; the overview links each rule to its lesson.
        for number, heading in enumerate(sync_method_book.HALF.phase_ids):
            opening = html.split(f'<h2 id="{heading}">', 1)[1].split("<!-- /formal -->", 1)[0]
            expected = [(rule, names[rule]) for rule in source.rules if rule.startswith(f"{number}.")]
            self.assertEqual(re.findall(r'<strong><a href="#example-[^"]+">(\d\.[RF]?\d) ([^<]+)\.</a></strong>',
                                        opening), expected)
        # Each lesson heading names one rule; its quotation follows at once, in the order of the lessons.
        lessons = re.findall(r'<h[3-6] id="example-([^"]+)">(\d\.[RF]?\d) ([^<]+)</h[3-6]>\s*'
                             r'<div class="method-excerpt">\s*<!-- formal:lesson (\S+) -->', html)
        self.assertEqual([(rule, name) for _, rule, name, _ in lessons],
                         [(rule, names[rule]) for rule in sync_method_book.piece_order(source.rules)])
        self.assertTrue(all(slug == rule.lower().replace(".", "-") and quoted == rule
                            for slug, rule, _, quoted in lessons))
        # The appendices repeat the rank and the file instructions with their identifiers.
        for side, axis in (("rank", "R"), ("file", "F")):
            self.assertEqual(labelled(chapter(f"{side}-reference"), f"{side}-ref-"),
                             [(rule, names[rule]) for rule in source.rules if rule.startswith(f"2.{axis}")])
        # Practice follows the phases: their literal titles, then Q0.1, Q1.1, Q2.1 ... in reading order.
        practice = chapter("chapter-practice-chapter")
        self.assertEqual(re.findall(r"<section id=\"practice-[a-z]+\"><h3>([^<]+)</h3>", practice),
                         list(source.phase_titles.values()))
        for side in ("Q", "A"):
            found = re.findall(r">" + side + r"(\d)\.(\d+)</a>", practice)
            expected, count = [], {}
            for phase, number in found:
                count[phase] = count.get(phase, 0) + 1
                expected.append((phase, str(count[phase])))
            self.assertEqual(found, expected)
            self.assertEqual(sorted({phase for phase, _ in found}), ["0", "1", "2"])
        # Each answer and each PGN comment on a White move begins with a formal rule or step number and name.
        steps = {"Prepare rook waiting move", "Rook waiting move", "Rank mate", "File mate"}
        headings = re.findall(r">A\d\.\d+</a></b><figcaption><b>(.*?)</b>", practice)
        self.assertEqual(len(headings), 31)
        for heading in headings:
            links = re.findall(r'<a href="#(guide-[^"]+)">([^<]+)</a>', heading)
            self.assertTrue(links, heading)
            for target, label in links:
                number, name = label.split(" ", 1)
                self.assertTrue(names.get(number) == name or ("(" in number and name in steps), label)
                self.assertIn(f'id="{target}"', chapter("chapter-instructions"))
        book = BookBoards()
        book.feed(html)
        for key in ("rank-pgn", "file-pgn", "pgn", "longest-file-pgn"):
            game = chess.pgn.read_game(StringIO(book.scores[key]))
            nodes = [game]
            while nodes:
                node = nodes.pop()
                for child in node.variations:
                    nodes.append(child)
                    if not child.turn():  # a White move: Black is to move after it
                        number, name = child.comment.strip().rstrip(".").split(" ", 1)
                        self.assertTrue(names.get(number) == name or ("(" in number and name in steps),
                                        f"{key}: {child.comment!r}")

    def test_file_lesson_mirrors_every_rank_diagram_and_printed_move(self):
        book = BookBoards()
        book.feed((METHODS / "book/krk-half-board-method-book.html").read_text(encoding="utf-8"))
        rank_figures = book.lesson_figures["chapter-rank-play"]
        file_figures = book.lesson_figures["chapter-directions"]
        self.assertTrue(rank_figures)
        self.assertEqual(len(rank_figures), len(file_figures))

        def transpose_square(match):
            square = chess.parse_square(match.group())
            return chess.square_name(chess.square(chess.square_rank(square), chess.square_file(square)))

        def transpose(text):
            return re.sub(r"[a-h][1-8]", transpose_square, text)

        for (rank, rank_notation, rank_caption), (file, file_notation, file_caption) in zip(
                rank_figures, file_figures, strict=True):
            with self.subTest(rank_position=rank["data-pos"], file_position=file["data-pos"]):
                expected = {}
                for key, value in rank.items():
                    if key.startswith("data-"):
                        if value in ("rank", "file"):
                            value = {"rank": "file", "file": "rank"}[value]
                        elif value is not None:
                            value = transpose(value)
                        expected[key] = value
                self.assertEqual(expected, {key: value for key, value in file.items() if key.startswith("data-")})
                san = r"[KR]x?[a-h][1-8][+#]?"
                self.assertEqual(re.findall(san, transpose("".join(rank_notation))),
                                 re.findall(san, "".join(file_notation)))
                square_or_move = r"(?:[KR]x?)?[a-h][1-8][+#]?"
                self.assertEqual(re.findall(square_or_move, transpose(" ".join(rank_caption))),
                                 re.findall(square_or_move, " ".join(file_caption)))

    def test_arrows_checks_and_escape_squares(self):
        book = BookBoards()
        book.feed((METHODS / "book/krk-half-board-method-book.html").read_text(encoding="utf-8"))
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
            self.assertEqual(file_play_comment(rank.comment), file.comment)
            if rank.is_end():
                self.assertTrue(rank.board().is_checkmate())
            for r, f in zip(rank.variations, file.variations, strict=True):
                compare(r, f)

        compare(read_game("krk-half-method-book-game.pgn"),
                read_game("krk-half-method-book-file-game.pgn"))
