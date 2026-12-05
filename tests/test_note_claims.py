"""Rejection controls for the check of the claims made in the Notes of the three method documents."""
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools/checks"))
import note_claims_check as check  # noqa: E402


def graph(*nodes):
    """Lines for nodes given as (id, value, FEN, [(label, move, [(reply, target)])])."""
    lines = []
    for node, value, fen, choices in nodes:
        lines.append(f"node\t{node}\t1\t0\t{value}\t{fen}\tmemory\n")
        for index, (label, move, replies) in enumerate(choices):
            lines += [f"edge\t{node}\t{index}\t{move}\t{reply}\t{target}\t{label}\n" for reply, target in replies]
    return lines


class NoteClaims(unittest.TestCase):
    QUARTER = "8/8/8/8/8/4k3/8/RK6 w - - 0 1"

    def claims(self, method, *nodes):
        return check.audit(method, graph(*nodes))["claims"]

    def test_every_note_of_the_three_documents_is_known(self):
        self.assertEqual([len(check.notes(m)) for m in ("krk-half", "krk-quarter", "kqk-knight-follow")], [2, 7, 4])
        for method in check.DOCUMENT:
            problems = check.audit(method, [])["problems"]
            self.assertFalse([p for p in problems if p.startswith(("a Note", "the document"))], method)

    def test_a_new_or_a_removed_note_is_reported(self):
        text = (ROOT / check.DOCUMENT["krk-half"]).read_text(encoding="utf-8")
        added = text.replace("\n## Explanations", "\n**Note:** The rook never moves twice in a row.\n\n## Explanations", 1)
        self.assertTrue(any(p.startswith("a Note that this check does not know")
                            for p in check.audit("krk-half", [], added)["problems"]))
        removed = text.replace("**Note:** The king approach square is a knight's move from Black's king.", "", 1)
        self.assertTrue(any(p.startswith("the document no longer has the Note")
                            for p in check.audit("krk-half", [], removed)["problems"]))

    def test_changing_the_piece_named_at_the_end_of_a_note_is_reported(self):
        text = (ROOT / check.DOCUMENT["krk-half"]).read_text(encoding="utf-8")
        original = "The king approach square is a knight's move from Black's king."
        altered = "The king approach square is a knight's move from the rook."
        self.assertEqual(text.count(original), 1)
        lines = graph(("0", 2, "3k4/8/2K5/R7/8/8/8/8 w - - 0 1",
                       [("1.1 Half cage now", "a5a7", [("d8c8", "1")])]),
                      ("1", 1, "2k5/R7/2K5/8/8/8/8/8 w - - 0 2",
                       [("2.R4 Mate", "a7a8", [("-", "-")])]))
        self.assertEqual(check.audit("krk-half", lines, text)["problems"], [])
        problems = check.audit("krk-half", lines, text.replace(original, altered))["problems"]
        self.assertIn(f"a Note that this check does not know: {altered}", problems)

    def test_a_rook_shrink_of_three_squares_is_reported(self):
        name = "When 3.1 applies, the rook moves at most two squares"
        far = self.claims("krk-quarter", ("0", 2, self.QUARTER, [("3.1 Shrink", "a1a4", [("e3e2", "1")])]),
                          ("1", 1, self.QUARTER, [("5.R1 Mate", "a1a2", [("-", "-")])]))
        self.assertFalse(far[name]["holds"])
        near = self.claims("krk-quarter", ("0", 2, self.QUARTER, [("3.1 Shrink", "a1a3", [("e3e2", "1")])]),
                           ("1", 1, self.QUARTER, [("5.R1 Mate", "a1a2", [("-", "-")])]))
        self.assertTrue(near[name]["holds"])

    def test_a_rule_played_twice_on_one_game_is_reported(self):
        twice = self.claims("krk-quarter",
                            ("0", 3, self.QUARTER, [("2.3 Step the rook off the shared line", "a1a2", [("e3e2", "1")])]),
                            ("1", 2, self.QUARTER, [("2.3 Step the rook off the shared line", "a1a2", [("e3e2", "2")])]),
                            ("2", 1, self.QUARTER, [("5.R1 Mate", "a1a2", [("-", "-")])]))
        self.assertFalse(twice["2.3 is played at most once"]["holds"])

    def test_a_return_to_an_earlier_phase_is_reported(self):
        back = self.claims("krk-half",
                           ("0", 2, self.QUARTER, [("2.R1 Tighten the rank cage", "a1a2", [("e3e2", "1")])]),
                           ("1", 1, self.QUARTER, [("1.1 Half cage now", "a1a2", [("-", "-")])]))
        self.assertFalse(back["Phases go forward only"]["holds"])

    def test_two_reachable_lock_squares_at_the_corner_finish_are_reported(self):
        # From d5 the queen reaches both lock squares of a8, d7 and b5.
        fen = "k7/8/8/3Q4/8/8/8/7K w - - 0 1"
        claims = self.claims("kqk-knight-follow", ("0", 2, fen, [("3.1 Corner finish", "d5d7", [("a8b8", "1")])]),
                             ("1", 1, fen, [("4.1 Mate", "d5b7", [("-", "-")])]))
        name = "At 3.1 the queen reaches exactly one of the two lock squares, and the move creates the target cage"
        self.assertFalse(claims[name]["holds"])


if __name__ == "__main__":
    unittest.main()
