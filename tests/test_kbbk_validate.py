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


def line(moves=MATE, start=START):
    board = chess.Board(start)
    rows = ['fen\tmove\trule\tname']
    for token in moves.split():
        label = '1.1\tMove the bishop' if board.turn else '-\t-'
        rows.append(f'{board.fen()}\t{token}\t{label}')
        board.push_uci(token)
    return '\n'.join(rows) + '\n'


class KbbkReplay(unittest.TestCase):
    def test_pgn_round_trip(self):
        game = replay.build_game(line(), START)
        parsed = chess.pgn.read_game(io.StringIO(str(game)))
        self.assertFalse(parsed.errors)
        self.assertEqual(parsed.headers['FEN'], START)
        self.assertEqual(parsed.headers['Result'], '1-0')
        self.assertEqual([m.uci() for m in parsed.mainline_moves()], MATE.split())
        self.assertEqual(parsed.headers['WhiteMoveCount'], '3')
        label = '[%rule 1.1] Move the bishop.'
        self.assertEqual([n.comment for n in parsed.mainline()], [label, '', label, '', label])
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
