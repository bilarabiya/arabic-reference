import json
import re
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).parent.parent
sys.path[:0] = [str(HERE), str(HERE / "join/examples")]

from PIL import Image, ImageDraw, ImageFont

from check import judge_picture, load
from join.picture import CODES, read
from shapes import shapes

RULES, CASES = load("join")
FONT = HERE / "join/font/ShapeTest-Regular.ttf"


def picture(*glyphs, size=60):
    page = Image.new("L", (1200, 300), 255)
    font = ImageFont.truetype(str(FONT), size, layout_engine=ImageFont.Layout.BASIC)
    for char, x, y in glyphs:
        ImageDraw.Draw(page).text((x, y), char, font=font, fill=0)
    with tempfile.TemporaryDirectory() as folder:
        page.save(f"{folder}/a.png")
        return read(f"{folder}/a.png", size)


class Reading(unittest.TestCase):
    def test_shapes_and_marks_are_read_from_a_picture(self):
        seen = picture(("\ufe91", 300, 100), ("\ufe90", 204, 100), ("\u064e", 300, 70))
        self.assertEqual([(s["letters"], s["form"], s["marks"]) for s in seen["shapes"]], [("ب", "initial", ["\u064e"]), ("ب", "final", [""])])
        self.assertEqual((seen["loose"], seen["unknown"]), (0, False))

    def test_a_gap_between_joined_letters_is_seen(self):
        self.assertTrue(picture(("\ufe91", 312, 100), ("\ufe90", 204, 100))["shapes"][0]["gap"])

    def test_a_mark_away_from_its_letter_is_loose(self):
        self.assertEqual(picture(("ب", 300, 100), ("\u064e", 260, 70))["loose"], 1)

    def test_an_empty_page_and_other_ink(self):
        self.assertEqual(picture(), {"shapes": [], "loose": 0, "unknown": False})
        page = picture(("ب", 300, 100))
        self.assertFalse(page["unknown"])


class Judging(unittest.TestCase):
    def case(self, name):
        return next(c for c in CASES if c["id"] == name)

    def seen(self, case, **change):
        return {"shapes": [dict(s) for s in case["shapes"]], "loose": 0, "unknown": False, **change}

    def test_the_expected_shapes_pass_and_an_empty_page_fails(self):
        for case in CASES:
            wanted = [s for s in case["shapes"] if s["form"] != "any"]
            missing = len(wanted) < len(case["shapes"])
            self.assertEqual(judge_picture(case, {"shapes": wanted, "loose": 0, "unknown": missing}), "passed", case["id"])
            self.assertEqual(judge_picture(case, {"shapes": [], "loose": 0, "unknown": False}), "failed", case["id"])
            self.assertEqual(judge_picture(case, None), "skipped", case["id"])

    def test_joining_rules_do_not_judge_marks(self):
        self.assertEqual(judge_picture(self.case("join-marks-1"), self.seen(self.case("join-marks-1"), loose=2)), "passed")
        self.assertEqual(judge_picture(self.case("mark-letter-1"), self.seen(self.case("mark-letter-1"), loose=1)), "failed")

    def test_a_gap_or_other_ink_fails(self):
        case = self.case("join-spacing-1")
        torn = self.seen(case)
        torn["shapes"][0]["gap"] = True
        self.assertEqual(judge_picture(case, torn), "failed")
        self.assertEqual(judge_picture(case, self.seen(case, unknown=True)), "failed")


class Written(unittest.TestCase):
    def test_the_example_agrees_with_every_case(self):
        for case in CASES:
            drawn = [{**s, "form": "any"} if w["form"] == "any" else s for s, w in zip(shapes(case["text"]), case["shapes"], strict=True)]
            self.assertEqual(drawn, case["shapes"], case["id"])

    def test_the_font_knows_every_shape_in_the_cases(self):
        known = {tuple(shape) for shape in CODES.values()}
        for case in CASES:
            for shape in case["shapes"]:
                self.assertTrue(shape["form"] == "any" or (shape["letters"], shape["form"]) in known, case["id"])

    def test_every_rule_is_complete_and_links_exist(self):
        for name, rule in RULES.items():
            for field in ("title", "rule", "why"):
                for language in ("ar", "en"):
                    self.assertTrue(rule[field][language].strip(), name)
        for page in (HERE / "join").glob("*.md"):
            for topic, name in re.findall(r"/reference/(\w+)/#([\w-]+)", page.read_text()):
                names = {r["name"] for r in json.loads((HERE / topic / "rules.json").read_text())["rules"]}
                self.assertIn(name, names | {"try"})


if __name__ == "__main__":
    unittest.main()
