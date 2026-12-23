import sys
import unittest
from pathlib import Path

HERE = Path(__file__).parent.parent
sys.path[:0] = [str(HERE), str(HERE / "number/examples")]

from check import judge_number, load, matches
from numbers_reader import code, form, read

RULES, CASES = load("number")


class Judging(unittest.TestCase):
    def test_ways_of_matching(self):
        for match, expected, answer, good in (
            ("value", "1234.5", "1234.500", True), ("value", "123", "0", False), ("value", "123", "", False), ("value", None, False, True), ("value", None, "0", False), ("value", "12", False, False),
            ("family", "٠", "١٢٣", True), ("family", "٠", "1٬٢٣", False), ("family", "٠", "", False), ("family", "۰", "٤٥٦", False),
            ("parts", "5 1 2026", "٥\u200f/٠١\u200f/٢٠٢٦", True), ("parts", "5 1 2026", "1/5/2026", False),
            ("word", "يوما", "١١ يومًا", True), ("word", "أيام", "11 يومًا", False),
            ("starts", "١٫٥٠", "\u200f١٫٥٠\u00a0د.ك", True), ("starts", "١٫٥٠", "١٫٥٠٠ د.ك", False), ("starts", "١٫٥٠", "د.ك ١٫٥٠", False),
            ("has", "يناير", "٥ يناير ٢٠٢٦", True), ("has", "تموز", "تموزي", False), ("whole", "25%", "\u200e25%\u200e", True),
        ):
            self.assertEqual(matches(match, expected, answer), good, (match, expected, answer))

    def test_no_answer_is_skipped(self):
        self.assertEqual(judge_number(CASES[0], None), "skipped")


class Reading(unittest.TestCase):
    def test_cases(self):
        for case in CASES:
            if case["modes"] == ["read"]:
                answer = read(case["given"], case["country"])
                self.assertEqual(judge_number(case, False if answer is None else answer), "passed", case["id"])

    def test_refused(self):
        for text in ("", " ", "-", ".", "٫", "abc", "1,23", "1234,567", "1,234,56", "1.2.3", "1٫2٫3", "--1", "١٢ ٣", "1e5", "½", "٣ كتب", "5.", "Ⅳ"):
            self.assertIsNone(read(text), text)

    def test_read(self):
        for text, value in {"١٢ ٣٤٥": "12345", "−٥": "-5", "+٥": "5", "-0": "0", "٫٥": "0.5", "٠٠٫٥٠": "0.5", "٤۵6": "456", "١،٢٣٤": "1234", "१२": "12", "1\u202f234": "1234"}.items():
            self.assertEqual(read(text), value, text)
        self.assertEqual(read("1.234,50", "TN"), "1234.5")

    def test_codes(self):
        for text, value in {"(٠١٠) ١٢٣٤-٥٦٧": "0101234567", "+٢٠": "+20", "\u202a010\u202c": "010", "abc": None, "": None, "1+2": None}.items():
            self.assertEqual(code(text), value, text)

    def test_forms(self):
        for number, name in {0: "zero", 1: "one", 2: "two", 3: "few", 10: "few", 11: "many", 99: "many", 100: "other", 102: "other", 103: "few", 111: "many", 1000: "other", 1.5: "other"}.items():
            self.assertEqual(form(number), name, number)
