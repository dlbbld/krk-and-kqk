"""Graph-analysis controls, not examples of legal method play."""
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'tools' / 'checks'))
import kqk_quarter_full_check as checker


class RepetitionControls(unittest.TestCase):
    def test_threefold_on_either_turn_is_detected_across_contexts(self):
        states = [(0, 9, 63, phase, -1) for phase in ('A', 'R', 'L', 'M')]
        nodes = {
            state: (rule, [('b2b3', 'h8g7', states[index + 1])])
            for index, (state, rule) in enumerate(zip(states[:-1], ('A1', 'R3', 'L2')))
        }
        nodes[states[-1]] = ('M1', [('b2b3', None, None)])
        values, _ = checker.universal_bounds(nodes)
        result = checker.repetition_check(nodes, values)
        self.assertEqual({item['turn'] for item in result['threefold_paths_found']}, {'white', 'black'})

    def test_three_disconnected_occurrences_are_not_a_repetition(self):
        nodes = {(0, 9, 63, phase, -1): ('M1', [('b2b3', None, None)])
                 for phase in ('A', 'R', 'L')}
        values, _ = checker.universal_bounds(nodes)
        result = checker.repetition_check(nodes, values)
        self.assertEqual(result['threefold_paths_found'], [])


if __name__ == '__main__':
    unittest.main()
