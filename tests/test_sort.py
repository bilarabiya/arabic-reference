import json
import sqlite3
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).parent.parent
sys.path[:0] = [str(HERE), str(HERE / "sort/examples")]

from build import ranked
from check import judge_order, load
from sorting import heading, key, order

RULES, CASES = load("sort")
OPTIONS = {"list": {}, "value": {"value": True}, "names": {"names": True}}


class Cases(unittest.TestCase):
    def test_given_lists_are_not_already_right(self):
        for case in CASES:
            self.assertFalse(ranked(case["list"], case["order"]), case["id"])

    def test_the_example_answers_every_arabic_case(self):
        for case in CASES:
            if case["language"] == "ar":
                for words in (case["list"], case["list"][::-1]):
                    self.assertTrue(ranked(order(words, **OPTIONS[case["modes"][0]]), case["order"]), case["id"])


class Judging(unittest.TestCase):
    CASE = {"rule": "sort-hamza", "list": ["ب", "أ", "ا"], "order": [["أ", "ا"], ["ب"]]}

    def test_equal_words_may_come_in_either_order(self):
        for answer, outcome in ((["أ", "ا", "ب"], "passed"), (["ا", "أ", "ب"], "passed"), (["أ", "ب", "ا"], "failed"), (["أ", "ا"], "failed"), (["أ", "ا", "ب", "ب"], "failed"), (None, "skipped")):
            self.assertEqual(judge_order(self.CASE, [answer]), outcome)

    def test_two_answers_must_be_the_same(self):
        case = {**self.CASE, "rule": "sort-same"}
        self.assertEqual(judge_order(case, [["أ", "ا", "ب"], ["ا", "أ", "ب"]]), "failed")
        self.assertEqual(judge_order(case, [["أ", "ب", "ا"]] * 2), "passed")
        self.assertEqual(judge_order(case, [["أ", "ب"]] * 2), "failed")


class Key(unittest.TestCase):
    def test_a_database_can_sort_by_the_key(self):
        base = sqlite3.connect(":memory:")
        base.execute("create table names (name text, place text)")
        for case in CASES:
            if case["language"] == "ar":
                base.execute("delete from names")
                base.executemany("insert into names values (?, ?)", [(w, key(w, **OPTIONS[case["modes"][0]])) for w in case["list"]])
                self.assertTrue(ranked([n for n, in base.execute("select name from names order by place")], case["order"]), case["id"])

    def test_strange_text(self):
        self.assertEqual(order(["ب", "", "  ", "ا"]), ["", "  ", "ا", "ب"])
        self.assertEqual(order(["я", "z", "ي", "😀", "é", "e"])[:4], ["ي", "e", "é", "z"])
        self.assertEqual(order(["9" * 200, "1" * 200, "007", "7"], value=True), ["007", "7", "1" * 200, "9" * 200])

    def test_headings(self):
        for word, letter in {"أحمد": "ا", "إيمان": "ا", "آدم": "ا", "ءاب": "ا", "پدر": "ب", "گل": "ك", "يوسف": "ي", "«باب»": "ب", "zed": "Z", "٣ أيام": "#", "": "#", "\ufefcم": "ل", "ةب": "ت"}.items():
            self.assertEqual(heading(word), letter, word)
