"""Rejection controls for replay and the complete all-choice graph checker."""
import io
from pathlib import Path
import sys
import unittest
from unittest.mock import patch
import subprocess

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'tools'))
from method_tools import build_game, checked_run, records, source_digest
from method_graph import verify

FEN = '8/8/8/8/8/K7/2R5/k7 w - - 0 1'


def graph():
    positions = [
        '8/8/8/8/8/K7/1R6/k7 w - - 0 1',
        '8/8/8/8/8/K7/2R5/1k6 w - - 0 1',
        '8/8/8/8/8/K1R5/8/k7 w - - 0 1',
        '8/8/8/8/2R5/K7/8/1k6 w - - 0 1',
        '8/8/8/2R5/8/K7/8/k7 w - - 0 1',
    ]
    rows = [f'source\t{source_digest()}', 'method\tKRK half-board']
    for index, (fen, value) in enumerate(zip(positions, [5,4,3,2,1])):
        rows.append(f'node\t{index}\t{int(index == 0)}\t0\t{value}\t{fen}\tHalf-test')
    rows += [
        'edge\t0\t0\tb2c2\ta1b1\t1\ttest',
        'edge\t1\t0\tc2c3\tb1a1\t2\ttest',
        'edge\t2\t0\tc3c1\t-\t-\ttest',
        'edge\t2\t1\tc3c4\ta1b1\t3\ttest',
        'edge\t3\t0\tc4c5\tb1a1\t4\ttest',
        'edge\t4\t0\tc5c1\t-\t-\ttest',
    ]
    return '\n'.join(rows) + '\n'


class ReplayGuards(unittest.TestCase):
    def test_legal_mate_is_accepted(self):
        self.assertEqual(build_game(FEN, ['c2c1'], 'half').headers['Result'], '1-0')

    def test_illegal_move_and_incomplete_mate_are_rejected(self):
        for moves in [['c2d3'], ['c2c4']]:
            with self.assertRaises(ValueError):
                build_game(FEN, moves, 'half')

    def test_wrong_material_is_rejected(self):
        with self.assertRaises(ValueError):
            build_game(FEN.replace('R','Q'), ['c2c1'], 'half')

    def test_missing_duplicate_and_wrong_start_records_are_rejected(self):
        row = FEN + ' | c2c1\n'
        for output in ['', row + row, row.replace('c2c1', 'NO MOVE'), row.replace('K7','1K6')]:
            with self.assertRaises(ValueError):
                records(output, [FEN])

    def test_child_failure_and_stderr_are_rejected(self):
        for result in [subprocess.CompletedProcess([], 7, 'data', ''),
                       subprocess.CompletedProcess([], 0, 'data', 'warning')]:
            with patch('method_tools.subprocess.run', return_value=result):
                with self.assertRaises(ValueError):
                    checked_run(['producer'])


class GraphGuards(unittest.TestCase):
    def check(self, text):
        return verify(io.StringIO(text), 'half', require_complete=False)

    def test_longer_white_branch_counts(self):
        self.assertEqual(self.check(graph()), (1,1,5))

    def test_wrong_value_reply_and_successor_are_rejected(self):
        for text in [graph().replace('node\t0\t1\t0\t5', 'node\t0\t1\t0\t1'),
                     graph().replace('a1b1\t1', 'a1a2\t1'),
                     graph().replace('a1b1\t1', 'a1b1\t2')]:
            with self.assertRaises(ValueError):
                self.check(text)

    def test_a_cycle_stays_unresolved_even_with_a_mating_choice(self):
        text = graph()
        for index, value in enumerate([5,4,3,2,1]):
            text = text.replace(f'node\t{index}\t{int(index == 0)}\t0\t{value}',
                                f'node\t{index}\t{int(index == 0)}\t0\t-')
        text += 'edge\t4\t1\tc5c2\ta1b1\t1\ttest\n'
        self.assertEqual(self.check(text), (1,0,0))

    def test_incomplete_root_population_is_rejected(self):
        with self.assertRaisesRegex(ValueError, 'omits'):
            verify(io.StringIO(graph()), 'half')
