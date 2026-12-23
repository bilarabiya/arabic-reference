import json
import re
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).parent.parent
sys.path[:0] = [str(HERE), str(HERE / "direction/examples")]

from PIL import Image, ImageDraw, ImageFont

from check import judge_lines, load
from direction.picture import CODES, read
from order import lines

RULES, CASES = load("direction")
FONT = HERE / "direction/font/OrderTest-Regular.ttf"


def picture(*rows, size=32, soft=False):
    page = Image.new("L", (1200, 200), 255)
    font = ImageFont.truetype(str(FONT), size, layout_engine=ImageFont.Layout.BASIC)
    for i, row in enumerate(rows):
        ImageDraw.Draw(page).text((40 + 0.5 * soft, 30 + 60 * i + 0.5 * soft), row, font=font, fill=0)
    with tempfile.TemporaryDirectory() as folder:
        page.save(f"{folder}/a.png")
        return read(f"{folder}/a.png", size)


class Reading(unittest.TestCase):
    def test_every_character_is_read(self):
        for at in range(0, len(CODES), 30):
            for soft in (False, True):
                self.assertEqual(picture(CODES[at : at + 30], soft=soft), {"lines": [CODES[at : at + 30]], "unknown": False})

    def test_lines_and_an_empty_page(self):
        self.assertEqual(picture("ab", "cd")["lines"], ["ab", "cd"])
        self.assertEqual(picture(""), {"lines": [], "unknown": False})


class Judging(unittest.TestCase):
    def test_expected_lines_pass_and_others_fail(self):
        for case in CASES:
            self.assertEqual(judge_lines(case, {"lines": case["lines"], "unknown": False}), "passed", case["id"])
            self.assertEqual(judge_lines(case, {"lines": case["lines"][::-1] + [""], "unknown": False}), "failed", case["id"])
            self.assertEqual(judge_lines(case, {"lines": case["lines"], "unknown": True}), "failed", case["id"])
            self.assertEqual(judge_lines(case, None), "skipped", case["id"])

    def test_drawn_marks_fail_only_the_rule_about_marks(self):
        for rule, outcome in (("dir-marks", "failed"), ("dir-phone", "passed")):
            case = next(c for c in CASES if c["rule"] == rule)
            self.assertEqual(judge_lines(case, {"lines": ["\u2066" + case["lines"][0]], "unknown": False}), outcome)


class Written(unittest.TestCase):
    def test_order_of_known_lines(self):
        self.assertEqual(list(lines("نعم 12-34", "rtl")), ["34-12 معن"])
        self.assertEqual(list(lines("(نعم)", "auto")), ["(معن)"])
        self.assertEqual(list(lines("", "auto")), [""])

    def test_the_font_has_every_character(self):
        for case in CASES:
            self.assertLessEqual(set("".join(case["lines"])), set(CODES), case["id"])

    def test_every_rule_is_complete_and_links_exist(self):
        for name, rule in RULES.items():
            for field in ("title", "rule", "why"):
                for language in ("ar", "en"):
                    self.assertTrue(rule[field][language].strip(), name)
        for page in (HERE / "direction").glob("*.md"):
            for topic, name in re.findall(r"/reference/(\w+)/#([\w-]+)", page.read_text()):
                names = {r["name"] for r in json.loads((HERE / topic / "rules.json").read_text())["rules"]}
                self.assertIn(name, names | {"try"})


if __name__ == "__main__":
    unittest.main()
