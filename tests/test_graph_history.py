"""Synthetic graph controls; these are not examples of legal method play."""
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'tools/checks'))
from acyclic_board_history import graph_history


class GraphHistoryControls(unittest.TestCase):
    def check_graph(self, linked):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory)/'graph.tsv'
            rows = []
            for i, label in enumerate(('3.3', '3.3(2)', '3.1', '5.2')):
                rows.append(f'node\t{i}\t1\t0\t{4-i}\t7k/8/8/8/8/8/1Q6/K7 w - - 0 1\tcontext-{i}')
                target = str(i+1) if linked and i < 3 else '-'
                reply = 'h8g8' if target != '-' else '-'
                rows.append(f'edge\t{i}\t0\tb2b3\t{reply}\t{target}\t{label}')
            path.write_text('\n'.join(rows)+'\n', encoding='utf-8')
            return graph_history(path)

    def test_new_rule_labels_cannot_hide_a_third_visit_on_either_turn(self):
        result = self.check_graph(True)
        self.assertFalse(result['passed'])
        for turn in ('white', 'black'):
            self.assertEqual(result[turn]['groups_with_a_third_visit_on_one_path'], 1)

    def test_disconnected_occurrences_are_not_a_repetition(self):
        result = self.check_graph(False)
        self.assertTrue(result['passed'])


if __name__ == '__main__':
    unittest.main()
