"""Check that the Knight Follow method book quotes its formal method in place."""
from pathlib import Path
import re
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import sync_method_book  # noqa: E402

METHODS = ROOT / "docs" / "methods"


class KnightFollowBookTests(unittest.TestCase):
    def test_formal_identifiers_in_source_order_and_place(self):
        html = (METHODS / "book/kqk-knight-follow-method-book.html").read_text(encoding="utf-8")
        method = sync_method_book.KNIGHT_FOLLOW
        source = sync_method_book.Source(method, (METHODS / "kqk-knight-follow-method.md").read_text(encoding="utf-8"))
        _, stale = sync_method_book.synchronized(html, source)
        self.assertEqual(stale, [], "run tools/sync_method_book.py --write")
        names = {rule: re.match(r"\*\*(\S+) (.+?)\.\*\*", source.blocks[rule])[2] for rule in source.rules}
        self.assertEqual(len(names), 16)

        # The playing instructions quote every rule with its identifier and name in source order.
        guide = re.search(r'<article\b[^>]*aria-labelledby="guide"[^>]*>(.*?)</article>', html, re.S)[1]
        self.assertEqual(re.findall(r'<p id="guide-[^"]+"><strong>(\d\.\d) ([^<]+)\.</strong>', guide),
                         list(names.items()))
        # Each phase opens with its complete rules; the overview links each rule to its lesson.
        for number, heading in enumerate(method.phase_ids):
            opening = html.split(f'<h2 id="{heading}">', 1)[1].split("<!-- /formal -->", 1)[0]
            self.assertEqual(re.findall(r'<strong><a href="#example-[^"]+">(\d\.\d) ([^<]+)\.</a></strong>', opening),
                             [(rule, names[rule]) for rule in source.rules if rule.startswith(f"{number}.")])
        # Each lesson heading names one rule; its quotation follows at once, in formal order.
        lessons = re.findall(r'<h3 id="example-([^"]+)">(\d\.\d) ([^<]+)</h3>\s*'
                             r'<div class="method-excerpt">\s*<!-- formal:lesson (\S+) -->', html)
        self.assertEqual([(rule, name) for _, rule, name, _ in lessons], list(names.items()))
        self.assertTrue(all(slug == rule.replace(".", "-") and quoted == rule for slug, rule, _, quoted in lessons))
        # The definitions keep the eight-row table of finishing squares.
        definitions = html.split("<!-- formal:front definitions -->", 1)[1].split("<!-- /formal -->", 1)[0]
        self.assertEqual(len(re.findall(r"<tr><td>", definitions)), 8)
        # The note between 3.1 and 3.2 follows the corner finish in its lesson.
        self.assertRegex(html, r'(?s)<!-- formal:lesson 3\.1 -->.*?<!-- /formal -->\s*</div>\s*'
                               r'<div class="method-excerpt">\s*<!-- formal:lesson phase-3-note -->')
        # The shared continuation closes the lessons of phase 4.
        self.assertRegex(html, r'(?s)<!-- formal:lesson 4\.4 -->.*?<!-- formal:lesson phase-4-after -->'
                               r'(?:(?!<!-- formal:lesson).)*?</section>\s*</article>')


if __name__ == "__main__":
    unittest.main()
