"""Rejection controls for the rule-priority check and the mating-rules check of all three methods."""
import io
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools/checks"))
import mating_rules_check  # noqa: E402
import skipped_condition_check as priority  # noqa: E402


def graph(*choices):
    """Graph lines for (FEN, label, replies) choices; '-' as the only reply is a mate."""
    lines = []
    for number, (fen, label, replies) in enumerate(choices):
        lines.append(f"node\t{number}\t1\t0\t1\t{fen}\tmemory\n")
        lines += [f"edge\t{number}\t0\ta1a2\t{reply}\t-\t{label}\n" for reply in replies]
    return lines


class MatingRules(unittest.TestCase):
    FEN = "8/8/8/8/8/8/8/8 w - - 0 1"

    def problems(self, method, *choices):
        return mating_rules_check.audit(method, graph(*choices))["problems"]

    def test_the_documents_announce_mate_where_the_methods_mate(self):
        expected = {
            "krk-half": {"0.1(3) Rank mate": "always", "0.2(3) File mate": "always",
                         "2.R4 Check in king opposition": "sometimes", "2.F4 Check in king opposition": "sometimes",
                         "2.R5(2) File mate": "always", "2.F5(2) Rank mate": "always"},
            "kqk-knight-follow": {"0.1 Corner mate": "always", "1.2 Reach the edge": "sometimes", "4.1 Mate": "always"},
        }
        for method, announced in expected.items():
            found = mating_rules_check.audit(method, graph((self.FEN, "1.1 x", ["a8a7"])))
            self.assertEqual(found["instructions that announce mate"], announced)
        quarter = mating_rules_check.audit("krk-quarter", [])["instructions that announce mate"]
        self.assertEqual(set(quarter.values()), {"always"})
        self.assertEqual(len(quarter), 12)
        self.assertIn("5.R2(2) Rank mate", quarter)
        self.assertNotIn("1.1(1) Prepare rook waiting move", quarter)

    def test_a_mate_under_a_rule_without_announcement_is_reported(self):
        for method, label in (("krk-half", "2.R6 King approach"), ("krk-quarter", "3.1 Shrink"),
                              ("kqk-knight-follow", "3.4 Follow")):
            self.assertEqual(len(self.problems(method, (self.FEN, label, ["-"]))), 1, method)
            self.assertEqual(self.problems(method, (self.FEN, label, ["a8a7"])), [], method)

    def test_an_announced_mate_with_a_reply_is_reported(self):
        for method, label in (("krk-half", "0.1(3) Rank mate"), ("krk-quarter", "5.R1 Mate"),
                              ("kqk-knight-follow", "4.1 Mate")):
            self.assertEqual(len(self.problems(method, (self.FEN, label, ["a8a7"]))), 1, method)
            self.assertEqual(self.problems(method, (self.FEN, label, ["-"])), [], method)

    def test_a_conditional_announcement_allows_both(self):
        for method, label in (("krk-half", "2.R4 Check in king opposition"), ("kqk-knight-follow", "1.2 Reach the edge")):
            self.assertEqual(self.problems(method, (self.FEN, label, ["-"]), (self.FEN, label, ["a8a7"])), [])

    def test_a_label_that_is_no_rule_of_the_document_is_reported(self):
        self.assertEqual(len(self.problems("krk-half", (self.FEN, "2.R9 Invented rule", ["a8a7"]))), 1)
        self.assertEqual(len(self.problems("krk-quarter", (self.FEN, "1.1(1) Invented step", ["a8a7"]))), 1)


class RulePriority(unittest.TestCase):
    def run_check(self, method, *choices):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "graph.tsv"
            path.write_text("".join(graph(*choices)), encoding="utf-8")
            result = subprocess.run([sys.executable, str(ROOT / "tools/checks/skipped_condition_check.py"), method, str(path)],
                                    capture_output=True, text=True, cwd=ROOT)
        return result.returncode, json.loads(result.stdout)

    def test_mate_trap_condition_of_the_half_board(self):
        trap = ((2, 2), (7, 3), (0, 4))  # Kc3, Rh4 against Ka5
        self.assertTrue(priority.half_fr7(*trap, False))
        self.assertFalse(priority.half_fr7((3, 2), (7, 3), (0, 4), False))  # our king on file d
        self.assertFalse(priority.half_fr7((2, 5), (7, 6), (0, 7), False))  # Black's king on rank 8

    def test_a_king_approach_played_where_the_mate_trap_applies_is_reported(self):
        fen = "8/8/8/k7/7R/2K5/8/8 w - - 0 1"
        code, report = self.run_check("krk-half", (fen, "2.R6 King approach", ["a5a6"]))
        self.assertEqual(code, 1)
        self.assertEqual(report["passed-over true conditions"], {"FR7 condition true while FR5 was used": 1})
        code, report = self.run_check("krk-half", (fen, "2.R5 Check with mate trap", ["a5a6"]))
        self.assertEqual((code, report["passed-over true conditions"]), (0, {}))

    def test_phase_zero_of_the_half_board_checks_the_shared_file_first(self):
        shared_file = "k7/2R5/K7/8/8/8/8/8 w - - 0 1"
        code, report = self.run_check("krk-half", (shared_file, "0.2(1) Prepare rook waiting move", ["a8b8"]))
        self.assertEqual(code, 1)
        self.assertEqual(report["passed-over true conditions"], {"Z2.1 condition true while Z1.1 was used": 1})

    def test_wait_and_mate_with_the_king_in_the_corner_is_reported(self):
        fen = "8/8/8/8/8/1K6/2R5/k7 w - - 0 1"  # target cage with Black in the corner a1
        code, report = self.run_check("krk-quarter", (fen, "5.F2(1) Rook waiting move", ["a1b1"]))
        self.assertEqual(code, 1, report)
        code, report = self.run_check("krk-quarter", (fen, "5.F1 Mate", ["-"]))
        self.assertEqual(code, 0, report)

    def test_the_branch_of_the_rare_corner_start_mate(self):
        near = "8/8/8/8/8/K7/1R6/k7 w - - 0 1"   # kings share the a-file, rook on the adjacent file
        far = "8/8/8/8/8/K7/7R/k7 w - - 0 1"    # rook away from the kings' file
        self.assertEqual(self.run_check("krk-quarter", (near, "1.1(1) Prepare rook waiting move", ["a1b1"]))[0], 0)
        self.assertEqual(self.run_check("krk-quarter", (far, "1.1(1) Rank mate", ["-"]))[0], 0)
        self.assertEqual(self.run_check("krk-quarter", (near, "1.1(1) Rank mate", ["-"]))[0], 1)
        self.assertEqual(self.run_check("krk-quarter", (far, "2.1(1) Prepare rook waiting move", ["a1b1"]))[0], 1)

    def test_the_direction_of_the_direct_rare_corner_mate(self):
        shared_file = "8/8/8/8/8/K7/2R5/k7 w - - 0 1"   # A: kings on the a-file, 1.Rc1 is a rank mate
        shared_rank = "8/8/8/8/8/7R/8/k1K5 w - - 0 1"   # B: kings on rank 1, 1.Ra3 is a file mate
        self.assertEqual(self.run_check("krk-quarter", (shared_file, "1.1(1) Rank mate", ["-"]))[0], 0)
        self.assertEqual(self.run_check("krk-quarter", (shared_file, "1.1(1) File mate", ["-"]))[0], 1)
        self.assertEqual(self.run_check("krk-quarter", (shared_rank, "2.1(1) File mate", ["-"]))[0], 0)
        self.assertEqual(self.run_check("krk-quarter", (shared_rank, "2.1(1) Rank mate", ["-"]))[0], 1)

    def test_an_earlier_condition_that_cannot_be_evaluated_fails(self):
        # Black's king is three ranks from the rook, so the king target square of
        # 2.R6, the rule before 2.R7, is not defined.
        fen = "8/4k3/8/8/7R/8/4K3/8 w - - 0 1"
        code, report = self.run_check("krk-half", (fen, "2.R7 Rook waiting move", ["e7e6"]))
        self.assertEqual(code, 1)
        self.assertEqual(report["passed-over true conditions"], {})
        self.assertEqual(report["undefined conditions"], {"FR5 condition undefined while FR6 was used": 1})

    def test_an_unknown_label_fails_and_a_continuation_step_passes(self):
        fen = "8/8/8/k7/7R/2K5/8/8 w - - 0 1"
        code, report = self.run_check("krk-half", (fen, "2.R9 Invented rule", ["a5a6"]))
        self.assertEqual((code, report["unknown rule labels"]), (1, {"2.R9 Invented rule": 1}))
        code, report = self.run_check("kqk-knight-follow", (fen, "3.2(1) Invented step", ["a5a6"]))
        self.assertEqual(code, 1)
        code, report = self.run_check("krk-half", (fen, "2.R5(1) Rook waiting move", ["a5a6"]))
        self.assertEqual((code, report["continuation steps, not scanned"]), (0, {"2.R5(1)": 1}))


if __name__ == "__main__":
    unittest.main()
