"""Synthetic lines for the KBBK replay and PGN exporter. No Rust build needed."""
import io
from pathlib import Path
import subprocess
import sys
import unittest
from unittest.mock import patch

import chess
import chess.pgn

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'tools'))
import kbbk_validate as replay


START = '8/8/8/8/8/8/2KBB3/k7 w - - 0 1'
MATE = 'e2a6 a1a2 a6c4 a2a1 d2c3'


def line(moves=MATE, start=START, white_labels=()):
    board = chess.Board(start)
    rows = ['fen\tmove\trule\tname']
    labels = iter(white_labels)
    for token in moves.split():
        label = next(labels, '1.1\tMove the bishop') if board.turn else '-\t-'
        rows.append(f'{board.fen()}\t{token}\t{label}')
        board.push_uci(token)
    return '\n'.join(rows) + '\n'


class KbbkReplay(unittest.TestCase):
    def test_six_after_black_reply_and_king_inside(self):
        start = '8/8/8/8/6k1/8/1K5B/1B6 w - - 0 1'
        moves = ('b1e4 g4h5 h2e5 h5h6 b2c3 h6h5 c3d3 h5h6 d3e3 h6h5 e3f3 '
                 'h5h4 e5f6 h4h3 e4f5 h3h2 f3f2 h2h1 f5e6 h1h2 f6e5 h2h1 e6d5')
        game = replay.build_game(line(moves, start, ['1.1b\tPrepare', '1.1a\tComplete']))
        with patch('builtins.print') as output:
            replay.flag_setup(game, 'test')
        output.assert_not_called()
        for fen, expected in [
            ('8/8/7k/4B3/4B1K1/8/8/8 w - - 0 1', True),
            ('8/3k4/8/4B3/4B3/8/1K6/8 w - - 0 1', False),
            ('8/3k4/8/3BB3/8/8/1K6/8 w - - 0 1', True),
            ('8/8/4k3/4B3/4B3/8/1K6/8 w - - 0 1', False),
        ]:
            board = chess.Board(fen)
            for _ in range(4):
                self.assertEqual(replay.central_pair(board), expected)
                board = board.transform(chess.flip_diagonal).transform(chess.flip_vertical)

    def test_setup_warning_is_independent_of_mate_and_rule_label(self):
        fen = '8/8/8/8/3B4/2K5/8/kB6 w - - 0 1'
        game = replay.build_game(line('c3c2', fen, ['2.1\tApproach']))
        with patch('builtins.print') as output:
            replay.flag_setup(game, 'test')
        output.assert_called_once_with('test 1.Kc2# moves the king before the pair')
        self.assertIn('bishop-only', game.end().comment)

    def test_setup_warning_stops_at_pair_and_skips_phase_zero(self):
        for fen, move, rule in [
            ('8/8/8/3BB3/8/8/8/K1k5 w - - 0 1', 'a1a2', '2.1'),
            ('8/8/8/8/K3B3/8/kB6/8 w - - 0 1', 'b2a3', '0.1'),
        ]:
            board = chess.Board(fen)
            game = chess.pgn.Game()
            game.setup(board)
            node = game.add_variation(board.push_uci(move))
            node.comment = f'[%rule {rule}]'
            if rule == '0.1':
                for token in ['a2a1', 'e4d5', 'a1b1', 'a4b3']:
                    node = node.add_variation(board.push_uci(token))
            with patch('builtins.print') as output:
                replay.flag_setup(game, 'test')
            output.assert_not_called()

    def test_pgn_round_trip_preserves_all_five_steps_of_mate_from_b6(self):
        start = '2k5/8/1KBB4/8/8/8/8/8 w - - 0 1'
        moves = 'd6e7 c8b8 c6d7 b8a8 b6a6 a8b8 e7d6 b8a8 d7c6'
        names = ['Move to e7', 'Move to d7', 'Move to a6', 'Check on d6', 'Mate on c6']
        labels = [f'4.7({i})\t{name}' for i, name in enumerate(names, 1)]
        game = replay.build_game(line(moves, start, labels), start)
        parsed = chess.pgn.read_game(io.StringIO(str(game)))
        self.assertFalse(parsed.errors)
        self.assertEqual(parsed.headers['FEN'], start)
        self.assertEqual(parsed.headers['Result'], '1-0')
        self.assertEqual([m.uci() for m in parsed.mainline_moves()], moves.split())
        self.assertEqual(parsed.headers['WhiteMoveCount'], '5')
        comments = [n.comment for n in parsed.mainline()]
        self.assertEqual(comments[::2], [f'[%rule 4.7({i})] {name}.'
                                         for i, name in enumerate(names, 1)])
        self.assertEqual(comments[1::2], [''] * 4)
        self.assertTrue(parsed.end().board().is_checkmate())

    def test_reject_wrong_material_turn_and_history(self):
        for fen in (START.replace('2KBB3', '2KB1B2'), START.replace('BB', 'BQ'),
                    START.replace('BB', 'BR'), START.replace('BB3', 'B4'),
                    START.replace(' w ', ' b '), START.replace('0 1', '1 1')):
            with self.subTest(fen=fen), self.assertRaises(ValueError):
                replay.position(fen)

    def test_reject_illegal_moves_incomplete_lines_and_malformed_records(self):
        valid = line()
        for output in ('', valid.splitlines()[0], line('e2a6'), valid.replace('e2a6', 'e2e6'),
                       valid.replace('a1a2', 'a1b2'), valid.replace('1.1', '-'),
                       valid.replace('Move the bishop', ''), valid.replace('-\t-', '2.1\tWait'),
                       valid.replace('1 1\t', '0 1\t'), valid.replace('d2c3\t', 'd2c3\t\t')):
            with self.subTest(output=output), self.assertRaises(ValueError):
                replay.build_game(output)
        with self.assertRaisesRegex(ValueError, 'different starting'):
            replay.build_game(valid, START.replace('0 1', '0 2'))

    def test_reject_stalemate_and_even_an_unplayed_bishop_capture(self):
        with self.assertRaisesRegex(ValueError, 'stalemate'):
            replay.build_game(line('e2c4'))
        # In the rule 1.7 exercise, immediate Be4 stalemates. Be5+ forces Ka7.
        start = '1k1K4/8/2B5/8/3B4/8/8/8 w - - 0 1'
        with self.assertRaisesRegex(ValueError, 'stalemate after ply 1'):
            replay.build_game(line('c6e4', start, ['1.3\tOccupy the centre']))
        with self.assertRaisesRegex(ValueError, 'can capture'):
            replay.build_game(line('c1b2 a1a2', '8/8/8/8/8/8/4BK2/k1B5 w - - 0 1'))

    def test_reject_claim_by_intended_move_and_overlong_line(self):
        cycle = 'd2e3 a1a2 e3d2 a2a1 '
        with self.assertRaisesRegex(ValueError, 'threefold.*ply 7'):
            replay.build_game(line(cycle + 'd2e3 a1a2 e3d2'))
        with self.assertRaisesRegex(ValueError, '50th White'):
            replay.build_game(line(cycle * 25))

    def test_identity_and_process_errors(self):
        with patch.object(replay, 'source_digest', return_value='current'), \
                patch.object(replay, 'run', return_value='stale'):
            with self.assertRaisesRegex(ValueError, 'identity mismatch'):
                replay.validate(Path('producer'))
        for result in (subprocess.CompletedProcess([], 1, '', ''),
                       subprocess.CompletedProcess([], 0, 'partial', 'warning')):
            with patch('subprocess.run', return_value=result), self.assertRaises(ValueError):
                replay.run('producer', 'longest')
