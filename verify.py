import json
import sys

from build import HERE, cases, visible
from check import load, run

ICU = [sys.executable, str(HERE / "adapters/icu.py")]
EXAMPLE = [sys.executable, str(HERE / "adapters/example.py")]


def built(topic):
    lines = [visible(json.dumps(case, ensure_ascii=False)) for case in cases(topic)]
    if lines != (HERE / topic / "cases.jsonl").read_text().splitlines():
        raise SystemExit(f"{topic}/cases.jsonl is old, run build.py")
    rules, listed = load(topic)
    tested = {case["rule"] for case in listed}
    for name, rule in rules.items():
        if (name in tested) == (rule["check"] in ("look", "maker")):
            raise SystemExit(f"{name} should have cases or be checked another way, not both or neither")
        for source in rule["sources"]:
            if source not in json.loads((HERE / topic / "rules.json").read_text())["sources"]:
                raise SystemExit(f"{name} names a source that is not listed: {source}")


def search():
    bad = False
    rules, results = run("search", ICU)
    checked = [r for r in results if r["outcome"] != "skipped"]
    for result in checked:
        case = result["case"]
        if result["outcome"] == "failed":
            level = rules[case["rule"]]["level"]
            print(f"{case['id']} ({level}): expected {case['matches']}, Unicode gives {result['answer']}")
            bad = bad or level != "choice"
    print(f"search: {len(checked)} answers compared with Unicode, {len(results) - len(checked)} could not be")
    return bad


def copy():
    results = run("copy", EXAMPLE)[1]
    wrong = [r["case"]["id"] for r in results if r["outcome"] != "passed"]
    print(f"copy: the example reader gets {len(results) - len(wrong)} of {len(results)} files right", *wrong)
    return bool(wrong)


if __name__ == "__main__":
    for path in sorted(HERE.glob("*/cases.tsv")):
        built(path.parent.name)
    sys.exit(any([search(), copy()]))
