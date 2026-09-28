"""Regression checks for the maximum-line / one-switch demonstration."""
import io
from pathlib import Path
import sys
import unittest

import chess.pgn

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'tools'))
import krk_half_board_efficiency as efficiency
from krk_half_board_examples import cage_depth


class EfficiencyExample(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.result=efficiency.generate()
        cls.games=[chess.pgn.read_game(io.StringIO(g['pgn'])) for g in cls.result['games']]

    def test_lengths_and_shared_prefix(self):
        lines=[list(g.mainline_moves()) for g in self.games]
        self.assertEqual([(len(m)+1)//2 for m in lines],[47,21])
        self.assertEqual(lines[0][:20],lines[1][:20])
        self.assertNotEqual(lines[0][20],lines[1][20])
        self.assertEqual(self.result['remaining_without_switch'],37)
        self.assertEqual(self.result['remaining_with_switch'],11)
        self.assertEqual(self.result['saved_white_moves'],26)

    def test_switch_changes_depth_six_to_one(self):
        board=self.games[1].board()
        moves=list(self.games[1].mainline_moves())
        for move in moves[:20]: board.push(move)
        self.assertEqual(board.fen(),self.result['switch']['fen'])
        self.assertEqual(cage_depth(board,1),6)
        board.push(moves[20])
        self.assertEqual(cage_depth(board,2),1)

    def test_both_complete_games_mate(self):
        for game in self.games:
            self.assertFalse(game.errors)
            board=game.board()
            for move in game.mainline_moves():
                self.assertIn(move,board.legal_moves)
                board.push(move)
            self.assertTrue(board.is_checkmate())
            self.assertEqual(game.headers['Result'],'1-0')


if __name__=='__main__': unittest.main()
