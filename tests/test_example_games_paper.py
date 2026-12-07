"""Rejection controls for the Appendix B games in the example games check."""
import os
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools/checks"))
import example_games_check as check  # noqa: E402

BIN = ROOT / "target/release"
KRK = BIN / ("krk_daniel.exe" if os.name == "nt" else "krk_daniel")
TEX = check.PAPER.read_text(encoding="utf-8")


class PaperGamesParse(unittest.TestCase):
    def test_the_three_games_are_read_from_the_paper(self):
        games = {label: (method, pgn, rows) for label, method, pgn, rows in check.paper_games(TEX)}
        self.assertEqual(sorted(games), sorted(check.PAPER_GAMES))
        self.assertEqual([len(games[k][2]) for k in ("app:game-half", "app:game-quarter", "app:game-follow")],
                         [24, 19, 16])
        self.assertEqual(games["app:game-half"][2][0], (1, "Rb3", "Kc5", "1.1 Half cage now"))
        self.assertEqual(games["app:game-half"][2][-1], (24, "Ra8#", "", "2.R4 Check in king opposition"))
        self.assertIn("(6... Ka3", games["app:game-half"][1])

    def test_the_shading_marks_are_read_from_the_paper(self):
        marks = check.reply_marks(TEX)
        self.assertEqual([(len(marks[k]), sum(marks[k]))
                          for k in ("app:game-half", "app:game-quarter", "app:game-follow")],
                         [(23, 2), (18, 4), (15, 2)])
        self.assertEqual(marks["app:game-half"][4:6], [True, True])


@unittest.skipUnless(KRK.exists(), "release binaries not built")
class PaperGamesReject(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.games = {label: (pgn, rows) for label, _, pgn, rows in check.paper_games(TEX)}
        cls.half = check.load(BIN, "krk-half")

    def run_half(self, pgn, rows):
        return check.check_paper_game(pgn, rows, *self.half)

    def test_the_published_game_passes(self):
        self.assertIsNone(self.run_half(*self.games["app:game-half"]))

    def test_a_wrong_rule_label_is_rejected(self):
        pgn, rows = self.games["app:game-half"]
        rows = list(rows)
        rows[3] = (4, "Kd2", "Kb4", "2.R7 Rook waiting move")
        self.assertIn("incorrect rule label", self.run_half(pgn, rows))

    def test_a_table_move_that_differs_from_the_pgn_is_rejected(self):
        pgn, rows = self.games["app:game-half"]
        rows = list(rows)
        rows[0] = (1, "Rb3", "Kc4", rows[0][3])
        self.assertEqual(self.run_half(pgn, rows), "the move table does not match the PGN main line")

    def run_marks(self, marks):
        pgn, _ = self.games["app:game-half"]
        return check.check_reply_marks(pgn, marks, *self.half, {})

    def test_the_published_shading_marks_pass(self):
        self.assertEqual(self.run_marks(check.reply_marks(TEX)["app:game-half"]), (None, 2, 21))

    def test_a_missing_shading_mark_is_rejected(self):
        marks = list(check.reply_marks(TEX)["app:game-half"])
        marks[4] = False
        self.assertIn("reply to move 5", self.run_marks(marks)[0])

    def test_an_extra_shading_mark_is_rejected(self):
        marks = list(check.reply_marks(TEX)["app:game-half"])
        marks[0] = True
        self.assertIn("reply to move 1", self.run_marks(marks)[0])

    def test_a_side_line_without_mate_is_rejected(self):
        pgn, rows = self.games["app:game-half"]
        pgn = pgn.replace("(6... Ka3 7. Rh4 Ka2 8. Ra4#)", "(6... Ka3 7. Rh4 Ka2)")
        self.assertEqual(self.run_half(pgn, rows), "side line: the line does not end in the method's mate")


if __name__ == "__main__":
    unittest.main()
