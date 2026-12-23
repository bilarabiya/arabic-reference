import sys
import unittest
from pathlib import Path

HERE = Path(__file__).parent.parent
sys.path[:0] = [str(HERE), str(HERE / "type/examples")]

import editing
from adapters.type import example, state
from check import load

RULES, CASES = load("type")


class Editing(unittest.TestCase):
    def test_cases(self):
        for case in CASES:
            answer = example(case["modes"][0], case["before"], case["keys"])
            self.assertIn(answer, (None, case["after"]), case["id"])

    def test_edges(self):
        for text in ("", "َ", "كَ"):
            for at in range(len(text) + 1):
                self.assertTrue(at <= editing.after(text, at) <= len(text))
                self.assertTrue(0 <= editing.before(text, at) <= at)
        self.assertEqual(editing.backspace("", 0), ("", 0))
        self.assertEqual(editing.backspace("كتاب", 0), ("كتاب", 0))
        self.assertEqual(editing.delete("كتاب", 4), ("كتاب", 4))
        self.assertEqual(state("كتاب", 3, 1), "ك[تا]ب")

    def test_every_old_lam_alef(self):
        import unicodedata

        for code in range(0xFEF5, 0xFEFD):
            self.assertEqual(editing.letters(chr(code)), unicodedata.normalize("NFKC", chr(code)))
        self.assertEqual(editing.letters("ﷺ ﷲ ﺏ"), "ﷺ ﷲ ﺏ")

    def test_names(self):
        for text, good in {"": False, " ": False, "َ": False, "Omar": True, "أبو بكر": True, "بن-علي": True, "<b>": False, "محمد٢": False}.items():
            self.assertEqual(editing.name(text), good, text)
