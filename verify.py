import json
import sys

from build import HERE, cases, visible
from check import run

ICU = [sys.executable, str(HERE / "adapters/icu.py")]

if __name__ == "__main__":
    bad = False
    for path in sorted(HERE.glob("*/cases.tsv")):
        topic = path.parent.name
        built = [visible(json.dumps(case, ensure_ascii=False)) for case in cases(topic)]
        if built != (path.parent / "cases.jsonl").read_text().splitlines():
            raise SystemExit("cases.jsonl is old, run build.py")
        rules, results = run(topic, ICU)
        checked = [r for r in results if r["outcome"] != "skipped"]
        for result in checked:
            case = result["case"]
            if result["outcome"] == "failed":
                level = rules[case["rule"]]["level"]
                print(f"{case['id']} ({level}): expected {case['matches']}, Unicode gives {result['answer']}")
                bad = bad or level != "choice"
        for name in rules:
            rule = rules[name]
            tested = any(r["case"]["rule"] == name for r in results)
            if tested == (rule["check"] == "look"):
                raise SystemExit(f"{name} should have cases or be checked by looking, not both or neither")
        print(f"{topic}: {len(checked)} answers compared with Unicode, {len(results) - len(checked)} could not be")
    sys.exit(bad)
