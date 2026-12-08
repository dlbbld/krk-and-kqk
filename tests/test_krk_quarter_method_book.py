"""Check that the quarter-board method book quotes its formal method in place and agrees with the program."""
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import method_tools  # noqa: E402
import sync_quarter_book  # noqa: E402

CHECKER = ROOT / "tools/checks/krk_quarter_book_html_check.py"


class QuarterBookQuotations(unittest.TestCase):
    def setUp(self):
        self.book = sync_quarter_book.BOOK.read_bytes().decode("utf-8")
        self.excerpts = sync_quarter_book.excerpts(sync_quarter_book.SOURCE.read_text(encoding="utf-8"))

    def test_formal_quotations_match_the_method_in_source_order(self):
        # synchronized() also refuses a missing, repeated or misplaced quotation and a rule out of order.
        _, stale = sync_quarter_book.synchronized(self.book, self.excerpts)
        self.assertEqual(stale, [], "run tools/sync_quarter_book.py --write")
        rules = [key for key in self.excerpts[0] if re.fullmatch(sync_quarter_book.RULE_NUMBER, key)]
        self.assertEqual(len(rules), 23)
        self.assertEqual(rules[:4] + rules[-4:], ["1.1", "1.2", "1.3", "1.4", "5.R1", "5.R2", "5.F1", "5.F2"])
        for view in ("lesson", "reference"):
            quoted = re.findall(r"<!-- formal:" + view + r" (\S+) -->", self.book)
            self.assertEqual([key for key in quoted if key in rules], rules)

    def test_a_changed_quotation_is_reported(self):
        opening = "<!-- formal:reference 3.3 -->"
        start = self.book.index(opening) + len(opening)
        body = self.book[start:self.book.index("<!-- /formal -->", start)]
        self.assertIn("Either move may be chosen.", body)
        changed = self.book[:start] + body.replace("Either move may be chosen.", "The first move must be chosen.") + self.book[start + len(body):]
        _, stale = sync_quarter_book.synchronized(changed, self.excerpts)
        self.assertEqual(stale, ["reference 3.3"])

    def test_a_removed_quotation_is_refused(self):
        block = re.search(r"<!-- formal:lesson 2\.3 -->.*?<!-- /formal -->", self.book, re.S)
        with self.assertRaises(ValueError):
            sync_quarter_book.synchronized(self.book.replace(block[0], ""), self.excerpts)


class QuarterBookAgainstTheProgram(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        try:
            method_tools.artifact_identity("quarter")
        except (OSError, ValueError) as error:
            raise unittest.SkipTest(f"build the release binaries first: {error}")
        cls.folder = tempfile.TemporaryDirectory()
        cls.graph = Path(cls.folder.name) / "krk-quarter.tsv"
        cls.graph.write_text(method_tools.checked_run(method_tools.command("quarter", "graph")), encoding="utf-8")

    @classmethod
    def tearDownClass(cls):
        cls.folder.cleanup()

    def check(self, graph):
        return subprocess.run([sys.executable, str(CHECKER), str(sync_quarter_book.BOOK), str(graph)],
                              capture_output=True, text=True, cwd=ROOT)

    def test_boards_scores_and_rule_names_agree_with_the_program(self):
        result = self.check(self.graph)
        self.assertEqual(result.returncode, 0, result.stdout[-2000:])
        self.assertIn("differences: 0", result.stdout)
        self.assertNotIn("DIFF  ", result.stdout)

    def test_a_program_with_another_rule_name_is_reported(self):
        altered = self.graph.with_name("altered.tsv")
        text = self.graph.read_text(encoding="utf-8")
        self.assertIn("\t3.3 Approach\n", text)
        altered.write_text(text.replace("\t3.3 Approach\n", "\t3.4 King waiting move\n"), encoding="utf-8")
        result = self.check(altered)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("DIFF  ", result.stdout)


if __name__ == "__main__":
    unittest.main()
