"""Checks for the current-method instruction examples, separate from legacy games.

Run: python -m unittest discover -s tests -p test_half_board_examples.py
Build release krk_multi and krk_daniel first.
"""
import io
from pathlib import Path
import sys
import tempfile
import unittest

import chess.pgn

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'tools'))
import krk_half_board_examples as examples
sys.path.insert(0, str(ROOT/'review-process'))
import q1_edge_line_check as q1


class InstructionExamples(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.games = examples.generate()

    def test_all_rules_and_both_orientations_are_covered(self):
        self.assertEqual(len(self.games), 40)
        self.assertEqual({s['id'].split('-')[0] for s in self.games},
                         {'q1','p1','p2','p3'} | {f'c{a}{n}' for a in 'rf' for n in range(1,7)})

    def test_q1_nonchecking_moves_on_rooks_current_rank_or_file_stalemate(self):
        roots = [0, 0]
        stalemates = [0, 0]
        for wk, wr, bk in q1.roots():
            axis = 0 if chess.square_rank(wk) == chess.square_rank(bk) else 1
            coordinate = chess.square_rank if axis == 0 else chess.square_file
            roots[axis] += 1
            board = q1.board_of(wk, wr, bk)
            self.assertTrue(board.is_valid())
            for move in list(board.legal_moves):
                if (move.from_square == wr
                        and coordinate(move.to_square) == coordinate(wr)
                        and not board.gives_check(move)):
                    after = board.copy()
                    after.push(move)
                    self.assertTrue(after.is_stalemate(), after.fen())
                    stalemates[axis] += 1
        self.assertEqual(roots, [24, 24])
        self.assertEqual(stalemates, [144, 144])

    def test_complete_games_replay_to_mate(self):
        for s in self.games:
            with self.subTest(example=s['id']):
                stream=io.StringIO(s['pgn'])
                game=chess.pgn.read_game(stream)
                self.assertFalse(game.errors)
                self.assertIsNone(chess.pgn.read_game(stream))
                board=game.board()
                self.assertTrue(board.is_valid())
                self.assertEqual(board.fen(),s['fen'])
                for move in game.mainline_moves():
                    self.assertIn(move,board.legal_moves)
                    board.push(move)
                self.assertTrue(board.is_checkmate())
                self.assertEqual(game.headers['Result'],'1-0')

    def test_published_files_match_current_generator(self):
        examples.check_published(self.games, ROOT/'docs/krk-half-board-examples', ROOT/'docs/krk-half-board-method.md')

    def fixture(self, tmp):
        folder=Path(tmp)/'games'; folder.mkdir()
        document=Path(tmp)/'method.md'
        document.write_text((ROOT/'docs/krk-half-board-method.md').read_text(encoding='utf-8'),encoding='utf-8')
        for s in self.games:
            (folder/(s['id']+'.pgn')).write_text(s['pgn']+'\n',encoding='utf-8')
        return folder,document

    def test_changed_game_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder,doc=self.fixture(tmp)
            path=folder/'q1-rank.pgn'
            path.write_text(path.read_text(encoding='utf-8').replace('1-0','*'),encoding='utf-8')
            with self.assertRaisesRegex(SystemExit,'Stale or altered'):
                examples.check_published(self.games,folder,doc)

    def test_missing_game_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder,doc=self.fixture(tmp)
            (folder/'q1-rank.pgn').unlink()
            with self.assertRaisesRegex(SystemExit,'inventory differs'):
                examples.check_published(self.games,folder,doc)

    def test_extra_game_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder,doc=self.fixture(tmp)
            (folder/'extra.pgn').write_text(self.games[0]['pgn'],encoding='utf-8')
            with self.assertRaisesRegex(SystemExit,'inventory differs'):
                examples.check_published(self.games,folder,doc)

    def test_wrong_position_in_its_section_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder,doc=self.fixture(tmp)
            text=doc.read_text(encoding='utf-8')
            doc.write_text(text.replace(self.games[0]['fen'],self.games[1]['fen']),encoding='utf-8')
            with self.assertRaisesRegex(SystemExit,'Missing example link or starting FEN'):
                examples.check_published(self.games,folder,doc)

    def test_wrong_piece_description_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder,doc=self.fixture(tmp)
            text=doc.read_text(encoding='utf-8')
            description=examples.position_description(self.games[0])
            doc.write_text(text.replace(description,description.replace('White king','Black king'),1),
                           encoding='utf-8')
            with self.assertRaisesRegex(SystemExit,'incorrect position description'):
                examples.check_published(self.games,folder,doc)

    def test_wrong_axis_before_position_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder,doc=self.fixture(tmp)
            text=doc.read_text(encoding='utf-8')
            doc.write_text(text.replace('Following **rank instructions**.',
                                        'Following **file instructions**.',1),encoding='utf-8')
            with self.assertRaisesRegex(SystemExit,'incorrect position description'):
                examples.check_published(self.games,folder,doc)


if __name__ == '__main__':
    unittest.main()
