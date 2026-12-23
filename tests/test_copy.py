import json
import re
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).parent.parent
sys.path[:0] = [str(HERE), str(HERE / "copy"), str(HERE / "copy/examples")]

from check import judge, load
from inspect_file import inspect
from read import read

SAMPLES = HERE / "copy/samples"
RULES, CASES = load("copy")


class Judging(unittest.TestCase):
    def judge(self, rule, answer, number=1):
        case = next(c for c in CASES if c["id"] == f"{rule}-{number}")
        return judge(case, answer, RULES[rule]["compare"])

    def test_the_expected_text_passes_and_nothing_fails(self):
        for case in CASES:
            compare = RULES[case["rule"]]["compare"]
            self.assertEqual(judge(case, case["text"], compare), "passed", case["id"])
            self.assertEqual(judge(case, "", compare), "failed", case["id"])
            self.assertEqual(judge(case, None, compare), "skipped", case["id"])

    def test_each_rule_judges_its_own_fault_only(self):
        self.assertEqual(self.judge("copy-order", "\u202bذهب  محمد معوالده\u202c\n"), "passed")
        self.assertEqual(self.judge("copy-order", "والده مع محمد ذهب"), "failed")
        self.assertEqual(self.judge("copy-words", "المكت ب ة الكبيرة قريبة"), "failed")
        self.assertEqual(self.judge("copy-lam-alef", "خالل السالم"), "failed")
        self.assertEqual(self.judge("copy-letters", "ﺫﻫﺐ ﻣﺤﻣﺪ"), "failed")
        self.assertEqual(self.judge("copy-clean", "\u200fذهب"), "failed")

    def test_the_order_of_two_marks_on_a_letter_does_not_matter(self):
        self.assertEqual(self.judge("copy-marks", "مُحَم\u0651\u064eدٌ كَتَبَ"), "passed")
        self.assertEqual(self.judge("copy-marks", "مُحَم\u064e\u0651دٌ كَتَبَ"), "passed")


class Files(unittest.TestCase):
    wanted = (SAMPLES / "lines.txt").read_text()

    def inspect(self, name):
        found = inspect(SAMPLES / name, self.wanted)
        return {rule for rule, good in found.items() if good is False}

    def test_sound_files_are_read_exactly(self):
        lines = [line for line in self.wanted.splitlines() if line]
        for name in ("whole/chromium", "whole/cairo", "whole/weasyprint", "whole/fpdf2", "pieces/chromium", "pieces/cairo"):
            self.assertEqual(read(SAMPLES / f"made/{name}.pdf").split("\n"), lines, name)

    def test_faults_in_files_are_found(self):
        self.assertEqual(self.inspect("made/pieces/chromium.pdf"), set())
        self.assertEqual(self.inspect("made/pieces/cairo.pdf"), {"copy-source-spaces"})
        self.assertEqual(self.inspect("made/pieces/typst.pdf"), {"copy-source-pieces"})
        self.assertEqual(self.inspect("made/pieces/weasyprint.pdf"), {"copy-source-letters", "copy-source-pieces"})
        self.assertFalse(inspect(SAMPLES / "backwards.pdf", "خلال السلام")["copy-source-order"])
        self.assertTrue(inspect(SAMPLES / "lam-alef.pdf", "خلال السلام")["copy-source-order"])


class Written(unittest.TestCase):
    def test_every_rule_is_complete(self):
        for name, rule in RULES.items():
            for field in ("title", "rule", "why"):
                for language in ("ar", "en"):
                    self.assertTrue(rule[field][language].strip(), name)
            for example in rule["examples"]:
                self.assertEqual(set(example), {"shown", "copied", "right"})

    def test_links_point_to_rules(self):
        for page in (HERE / "copy").glob("*.md"):
            for topic, name in re.findall(r"/reference/(\w+)/#([\w-]+)", page.read_text()):
                if name == "try":
                    continue
                self.assertIn(name, {r["name"] for r in json.loads((HERE / topic / "rules.json").read_text())["rules"]})


if __name__ == "__main__":
    unittest.main()
