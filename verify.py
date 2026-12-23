import json
import os
import random
import subprocess
import sys
import tempfile
import urllib.request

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
        if (name in tested) == (rule["check"] != "tests"):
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


def sort():
    sys.path[:0] = [str(HERE / "sort"), str(HERE / "sort/examples")]
    import make_letters
    from adapters.icu import Icu
    from sorting import key

    bad = 0
    results = [r for r in run("sort", ICU)[1] if r["case"]["rule"] != "sort-same"]
    for result in results:
        if result["outcome"] != "passed":
            print(f"{result['case']['id']}: Unicode gives {result['answer']}")
            bad += 1
    if make_letters.table() != json.loads((HERE / "sort/letters.json").read_text()):
        print("sort/letters.json is not what this ICU gives, run sort/make_letters.py")
        bad += 1
    icu, chance, wrong = Icu(), random.Random(1), []
    pairs = list(make_letters.pairs(chance))
    for mode in ("list", "value", "names"):
        between = icu.compare("ar", mode)
        for one, other in pairs:
            mine = [key(word, value=mode == "value", names=mode == "names").split(" ", 3)[:3] for word in (one, other)]
            if between(one, other) != (mine[0] > mine[1]) - (mine[0] < mine[1]):
                wrong.append((mode, one, other))
    print(f"sort: {len(results)} cases compared with Unicode, {bad} differ, and {len(wrong)} of {3 * len(pairs)} pairs of words", *wrong[:5])
    return bool(bad or wrong)


def number():
    results = run("number", ["node", str(HERE / "adapters/number.mjs"), "intl"])[1]
    checked = [r for r in results if r["outcome"] != "skipped"]
    wrong = [r["case"]["id"] for r in checked if r["outcome"] != "passed"]
    print(f"number: {len(checked)} cases compared with Unicode's data, {len(wrong)} differ", *wrong)
    return bool(wrong)


def harfbuzz(font, text):
    import uharfbuzz

    buffer = uharfbuzz.Buffer()
    buffer.add_str(text)
    buffer.direction, buffer.script = "rtl", "Arab"
    uharfbuzz.shape(font, buffer)
    codes = json.loads((HERE / "join/font/codes.json").read_text())
    shapes, held, at = [], [], 0
    for glyph, place in zip(buffer.glyph_infos, buffer.glyph_positions):
        name = font.glyph_to_string(glyph.codepoint)
        letters, form = codes.get(str(glyph.codepoint - 3), ["", ""])
        if form == "mark":
            held.append((at + place.x_offset, place.y_offset, letters))
        elif form:
            shapes.append({"letters": letters, "form": form, "at": at, "marks": [""] * len(letters)})
        elif name == ".notdef":
            shapes.append({"letters": "", "form": "any", "at": at, "marks": [""]})
        at += place.x_advance
    for x, y, letter in sorted(held, key=lambda m: (m[1] < 0, abs(m[1]))):
        shape = next(s for s in shapes if s["at"] <= x < s["at"] + 1600 * max(1, len(s["letters"])))
        part = len(shape["marks"]) - 1 - (x - shape["at"]) // 1600
        shape["marks"][part] += letter
    return [{key: shape[key] for key in ("letters", "form", "marks")} for shape in reversed(shapes)]


def join():
    import uharfbuzz

    sys.path.insert(0, str(HERE / "join/examples"))
    from shapes import shapes

    font = uharfbuzz.Font(uharfbuzz.Face(uharfbuzz.Blob.from_file_path(str(HERE / "join/font/ShapeTest-Regular.ttf"))))
    bad = 0
    listed = load("join")[1]
    for case in listed:
        for source, drawn in (("HarfBuzz", harfbuzz(font, case["text"])), ("the example", shapes(case["text"]))):
            pairs = zip(drawn, case["shapes"])
            if len(drawn) != len(case["shapes"]) or any(d != w for d, w in pairs if w["form"] != "any"):
                print(f"{case['id']}: {source} gives {drawn}")
                bad += 1
    print(f"join: {len(listed)} cases compared with HarfBuzz and with the example, {bad} differ")
    return bool(bad)


def direction():
    sys.path.insert(0, str(HERE / "direction"))
    from check_unicode import compare

    address = "https://www.unicode.org/Public/17.0.0/ucd/BidiCharacterTest.txt"
    with tempfile.TemporaryDirectory() as folder:
        path = os.environ.get("BIDI_TEST") or f"{folder}/test.txt"
        if "BIDI_TEST" not in os.environ:
            urllib.request.urlretrieve(address, path)
        total, wrong = compare(path)
        same = subprocess.run(["node", "direction/check_unicode.mjs", path], cwd=HERE).returncode == 0
    print(f"direction: {total - len(wrong)} of {total} lines of Unicode's test agree with the Python example")
    return bool(wrong) or not same


if __name__ == "__main__":
    for path in sorted(HERE.glob("*/cases.tsv")):
        built(path.parent.name)
    sys.exit(any([search(), copy(), join(), direction(), sort(), number()]))
