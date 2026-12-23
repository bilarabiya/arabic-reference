import json
import subprocess
import sys
import unittest
from pathlib import Path
from unittest import mock

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE.parent / "search/examples"))

import check
from check import load, partial, run
from search import find


def adapter(body):
    return [sys.executable, "-c", f"import json, sys\nfor line in sys.stdin:\n    case = json.loads(line)\n    print(json.dumps({body}))"]


class Runner(unittest.TestCase):
    def outcomes(self, body, **options):
        return {r["outcome"] for r in run("search", adapter(body), **options)[1]}

    def failed(self, body):
        return {r["case"]["rule"] for r in run("search", adapter(body))[1] if r["outcome"] == "failed"}

    def test_an_adapter_that_never_answers(self):
        with mock.patch.object(check, "PATIENCE", 0.5), self.assertRaisesRegex(SystemExit, "did not finish"):
            check.ask([sys.executable, "-c", "import time; time.sleep(30)"], [{}])

    def test_a_program_that_finds_nothing_fails_every_rule_with_matches(self):
        _, cases = load("search")
        self.assertEqual(self.failed("[]"), {c["rule"] for c in cases if c["matches"]})

    def test_a_program_that_finds_everything_fails_the_limits(self):
        self.assertLessEqual({"search-distinct", "search-digits", "search-strict", "search-empty"}, self.failed("True"))

    def test_a_place_one_letter_off_fails(self):
        self.assertIn("search-alef", self.failed("[[5, 9]]"))

    def test_what_a_program_does_not_offer_is_skipped(self):
        self.assertEqual(self.outcomes("None"), {"skipped"})

    def test_a_missing_answer_stops_the_run(self):
        with self.assertRaises(SystemExit):
            run("search", [sys.executable, "-c", "print('[]')"])

    def test_the_command_reports_failure(self):
        done = subprocess.run([sys.executable, "check.py", "search", *adapter("[]")], cwd=HERE.parent, capture_output=True)
        self.assertEqual(done.returncode, 1)


class Cases(unittest.TestCase):
    def test_places_hold_the_searched_words(self):
        for case in load("search")[1]:
            if case["modes"] == ["words"]:
                continue
            for start, end in case["matches"]:
                self.assertEqual(find(case["query"], case["text"][start:end])[0], [0, end - start], case["id"])

    def test_part_of_a_word(self):
        self.assertTrue(partial({"text": "الإسلام", "matches": [[2, 7]]}))
        self.assertFalse(partial({"text": "في مكتبة", "matches": [[3, 8]]}))

    def test_examples_in_the_rules_are_true(self):
        for rule in json.loads((HERE.parent / "search/rules.json").read_text())["rules"]:
            if rule["name"] == "search-article":
                continue
            for example in rule["examples"]:
                found = find(example["query"], example["text"], rule["name"] == "search-strict")
                self.assertEqual(bool(found), example["match"], rule["name"])


if __name__ == "__main__":
    unittest.main()
