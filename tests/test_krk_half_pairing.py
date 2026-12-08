"""Starting-position coverage in the KRK half-board instruction-model comparison."""
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools/checks"))
import krk_half_pairing_check as pairing


class HalfBoardPairing(unittest.TestCase):
    def test_a_second_root_for_the_same_start_is_rejected(self):
        # Kc6, Ra7 against Kc8. The half-board method plays 1.Ra8#.
        board = pairing.position("2k5/R7/2K5/8/8/8/8/8 w - - 0 1")
        nodes = {0: (True, 1, board)}
        edges = {0: {("a7a8", "2.R4"): [("-", None)]}}
        with patch.object(pairing.model, "legal_starts", return_value=[board]):
            self.assertEqual(pairing.compare(nodes, edges)["roots"], 1)
            nodes[1] = nodes[0]
            edges[1] = edges[0]
            with self.assertRaisesRegex(pairing.Difference, "duplicate start"):
                pairing.compare(nodes, edges)
