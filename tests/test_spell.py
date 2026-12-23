import json
import subprocess
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).parent.parent
sys.path[:0] = [str(HERE), str(HERE / "spell/examples")]

import spelling
from check import judge_spelling, load

RULES, CASES = load("spell")
SCRIPT = """
import { readFileSync } from 'node:fs';
import { fronts, mistakes, plain, slips, suggest } from './spell/examples/spelling.js';
const list = JSON.parse(readFileSync(0, 'utf8'));
const known = (word) => word.length % 2 === 0;
console.log(JSON.stringify(list.map((word) => [plain(word), fronts(word), slips(word), suggest(word, known), mistakes(word, known)])));
"""


class Spelling(unittest.TestCase):
    def test_both_languages_agree(self):
        words = [word for case in CASES if case["modes"] == ["suggest"] for word in [case["word"], *case["answer"]] if " " not in word]
        words += ["و", "ال", "لل", "آخره", "بالاسلام", "مسؤوليه", "أ", "للاسره"]
        known = lambda word: len(word) % 2 == 0
        mine = [[spelling.plain(w), [list(f) for f in spelling.fronts(w)], list(spelling.slips(w)), spelling.suggest(w, known), spelling.mistakes(w, known)] for w in words]
        done = subprocess.run(["node", "--input-type=module", "-e", SCRIPT], input=json.dumps(words), capture_output=True, text=True, cwd=HERE, check=True)
        self.assertEqual(json.loads(done.stdout), mine)

    def test_judge(self):
        check = {"modes": ["check"], "answer": ["الان"]}
        self.assertEqual(judge_spelling(check, None), "skipped")
        self.assertEqual(judge_spelling(check, ["Firefox", "الان"]), "passed")
        self.assertEqual(judge_spelling(check, []), "failed")
        self.assertEqual(judge_spelling(check, ["الان،"]), "failed")
        offer = {"modes": ["suggest"], "answer": ["لكن"]}
        self.assertEqual(judge_spelling(offer, ["لكن", "ساكن"]), "passed")
        self.assertEqual(judge_spelling(offer, ["ساكن", "لكن"]), "failed")
        self.assertEqual(judge_spelling(offer, []), "failed")

    def test_known_mistakes_are_not_known_words(self):
        corrections = " ".join(spelling.COMMON.values()).split()
        self.assertFalse(set(spelling.COMMON) & set(corrections))


if __name__ == "__main__":
    unittest.main()
