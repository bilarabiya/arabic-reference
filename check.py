import argparse
import json
import re
import subprocess
import sys
import tempfile
import unicodedata
from decimal import Decimal, InvalidOperation
from pathlib import Path

from build import ranked

HERE = Path(__file__).parent
PATIENCE = 60
HIDDEN = re.compile("[\u061c\u200b-\u200f\u202a-\u202e\u2060-\u2069\ufeff]")
LEVELS = ["basic", "forgiving", "choice"]


def load(topic):
    rules = {rule["name"]: rule for rule in json.loads((HERE / topic / "rules.json").read_text())["rules"]}
    cases = [json.loads(line) for line in (HERE / topic / "cases.jsonl").read_text().splitlines()]
    return rules, cases


def partial(case):
    text = case["text"]
    return any(
        (start and text[start - 1].isalnum()) or (end < len(text) and text[end].isalnum())
        for start, end in case["matches"]
    )


def visible(text):
    return HIDDEN.sub(lambda found: f"<{ord(found[0]):04X}>", text)


def ask(command, questions):
    lines = "".join(json.dumps(question) + "\n" for question in questions)
    try:
        done = subprocess.run(command, input=lines, capture_output=True, text=True, timeout=PATIENCE)
    except subprocess.TimeoutExpired:
        raise SystemExit(f"The adapter did not finish in {PATIENCE} seconds") from None
    answers = [json.loads(line) for line in done.stdout.splitlines()]
    if done.returncode or len(answers) != len(questions):
        raise SystemExit(f"The adapter gave {len(answers)} answers to {len(questions)} questions\n{done.stderr}")
    return answers


def plain(text, compare):
    ignore = compare["ignore"]
    text = unicodedata.normalize("NFC", text)
    if "hidden" in ignore:
        text = HIDDEN.sub("", text)
    if "shapes" in ignore:
        text = unicodedata.normalize("NFKC", text)
    lines = [" ".join(("" if "spaces" in ignore else " ").join(line.split()).split()) for line in text.splitlines()]
    return ("\n" if compare.get("lines") else "" if "spaces" in ignore else " ").join(line for line in lines if line)


def judge(case, answer, compare=None):
    if answer is None:
        return "skipped"
    if compare:
        if compare.get("forbid"):
            return "failed" if HIDDEN.search(answer) or not answer.strip() else "passed"
        return "passed" if plain(answer, compare) == plain(case["text"], compare) else "failed"
    if isinstance(answer, bool):
        return "found" if answer == bool(case["matches"]) else "failed"
    return "passed" if answer == case["matches"] else "failed"


def words(seen):
    if not seen["shapes"]:
        return "nothing that can be read"
    said = [f"{s['letters']} {s['form']}{' with ' + ' / '.join(names(m) for m in s['marks']) if any(s['marks']) else ''}{' and a gap' if s.get('gap') else ''}" for s in seen["shapes"]]
    extra = [f"{seen['loose']} marks away from their letters"] if seen.get("loose") else []
    return ", ".join(said + extra + (["something else"] if seen.get("unknown") else []))


def names(marks):
    return " ".join(unicodedata.name(m).removeprefix("ARABIC ").lower() for m in marks) or "none"


def judge_picture(case, seen):
    if seen is None:
        return "skipped"
    wanted = [shape for shape in case["shapes"] if shape["form"] != "any"]
    drawn = seen["shapes"]
    if len(wanted) < len(case["shapes"]):
        drawn = [{key: value for key, value in shape.items() if key != "gap"} for shape in drawn]
        if not seen["unknown"]:
            return "failed"
    if case["rule"].startswith("join-"):
        bare = lambda shapes: [{**shape, "marks": []} for shape in shapes]
        good = bare(drawn) == bare(wanted)
    else:
        good = drawn == wanted and not seen["loose"]
    return "passed" if good and (len(wanted) < len(case["shapes"]) or not seen["unknown"]) else "failed"


def judge_lines(case, seen):
    if seen is None:
        return "skipped"
    drawn = seen["lines"] if case["rule"] == "dir-marks" else [HIDDEN.sub("", line) for line in seen["lines"]]
    return "passed" if drawn == case["lines"] and not seen["unknown"] else "failed"


def matches(match, expected, answer):
    if expected is None or answer is False:
        return expected is None and answer is False
    if match == "value":
        try:
            return Decimal(answer) == Decimal(expected)
        except InvalidOperation:
            return False
    answer = " ".join(re.sub("[\u00a0\u202f]", " ", HIDDEN.sub("", answer)).split())
    if match == "family":
        zeros = {ord(c) - unicodedata.decimal(c) for c in answer if c.isdecimal()}
        return zeros == {ord(expected)}
    if match == "parts":
        return " ".join(str(int(n)) for n in re.findall(r"\d+", answer)) == expected
    if match == "word":
        bare = "".join(c for c in answer if not c.isdecimal() and unicodedata.category(c) != "Mn")
        return bare.strip() == expected
    if match == "starts":
        return answer.startswith(expected) and not re.match(r"[\d.,٫٬]", answer[len(expected) :] or "0")
    if match == "has":
        return re.search(rf"(?<!\w){expected}(?!\w)", answer) is not None
    return answer == expected


def judge_number(case, answer):
    if answer is None:
        return "skipped"
    return "passed" if any(matches(case["match"], expected, answer) for expected in case["expected"]) else "failed"


def judge_order(case, answers):
    if answers[0] is None:
        return "skipped"
    if case["rule"] == "sort-same":
        whole = sorted(answers[0]) == sorted(case["list"])
        return "passed" if whole and all(answer == answers[0] for answer in answers) else "failed"
    return "passed" if ranked(answers[0], case["order"]) else "failed"


def judge_spelling(case, answer):
    if answer is None:
        return "skipped"
    clean = lambda word: unicodedata.normalize("NFC", HIDDEN.sub("", word))
    if case["modes"] == ["suggest"]:
        return "passed" if answer and clean(answer[0]) in case["answer"] else "failed"
    arabic = [clean(word) for word in answer if re.search("[\u0620-\u06ff\ufb50-\ufdff\ufe70-\ufefc]", word)]
    return "passed" if arabic == [clean(word) for word in case["answer"]] else "failed"


def sort_lists(command, todo):
    questions, sizes = [], []
    for case, mode in todo:
        lists = [case["list"], case["list"][::-1]] if case["rule"] == "sort-same" else [case["list"]]
        questions += [{"mode": mode, "language": case["language"], "list": words} for words in lists]
        sizes.append(len(lists))
    answers = iter(ask(command, questions))
    return [[next(answers) for _ in range(size)] for size in sizes]


def draw_lines(command, todo):
    from direction.picture import read

    size = 32
    with tempfile.TemporaryDirectory() as folder:
        questions = []
        for i, (case, _) in enumerate(todo):
            question = {key: case[key] for key in ("text", "direction")}
            if "after" in case:
                question["width"] = int((case["after"] + 0.5) * size * 0.875)
            font = {"font": str(HERE / "direction/font/OrderTest-Regular.ttf"), "family": "Order Test"}
            questions.append({**question, **font, "size": size, "picture": f"{folder}/{i}.png"})
        answers = ask(command, questions)
        return [read(q["picture"], size) if answer else None for q, answer in zip(questions, answers)]


def draw(command, todo):
    from join.picture import read

    font = HERE / "join/font"
    size = 60
    with tempfile.TemporaryDirectory() as folder:
        questions = []
        for i, (case, _) in enumerate(todo):
            question = {key: case[key] for key in ("text", "style", "part") if key in case}
            if "after" in case:
                question["width"] = int((case["after"] + 0.5) * size * 1.6)
            files = {"font": str(font / "ShapeTest-Regular.ttf"), "bold": str(font / "ShapeTest-Bold.ttf"), "family": "Shape Test"}
            questions.append({**question, **files, "size": size, "picture": f"{folder}/{i}.png"})
        answers = ask(command, questions)
        return [read(q["picture"], size) if answer else None for q, answer in zip(questions, answers)]


def run(topic, command, levels=LEVELS, whole=False):
    rules, cases = load(topic)
    todo = [
        (case, mode)
        for case in cases
        for mode in case["modes"]
        if rules[case["rule"]]["level"] in levels and not (whole and "matches" in case and partial(case))
    ]
    if topic == "join":
        return rules, [
            {"case": case, "mode": mode, "answer": seen, "outcome": judge_picture(case, seen)}
            for (case, mode), seen in zip(todo, draw(command, todo))
        ]
    if topic == "direction":
        return rules, [
            {"case": case, "mode": mode, "answer": seen, "outcome": judge_lines(case, seen)}
            for (case, mode), seen in zip(todo, draw_lines(command, todo))
        ]
    if topic == "number":
        questions = [{key: case[key] for key in ("country", "given")} | {"mode": mode} for case, mode in todo]
        return rules, [
            {"case": case, "mode": mode, "answer": answer, "outcome": judge_number(case, answer)}
            for (case, mode), answer in zip(todo, ask(command, questions))
        ]
    if topic == "type":
        questions = [{key: case[key] for key in ("before", "keys")} | {"mode": mode} for case, mode in todo]
        return rules, [
            {"case": case, "mode": mode, "answer": answer, "outcome": "skipped" if answer is None else "passed" if answer == case["after"] else "failed"}
            for (case, mode), answer in zip(todo, ask(command, questions))
        ]
    if topic == "spell":
        questions = [{key: case[key] for key in ("add", "word") if key in case} | {"mode": mode} for case, mode in todo]
        return rules, [
            {"case": case, "mode": mode, "answer": answer, "outcome": judge_spelling(case, answer)}
            for (case, mode), answer in zip(todo, ask(command, questions))
        ]
    if topic == "sort":
        return rules, [
            {"case": case, "mode": mode, "answer": seen, "outcome": judge_order(case, seen)}
            for (case, mode), seen in zip(todo, sort_lists(command, todo))
        ]
    questions = [
        {"file": str((HERE / topic / case["file"]).resolve())}
        if "file" in case
        else {"mode": mode, "query": case["query"], "text": case["text"]}
        for case, mode in todo
    ]
    return rules, [
        {"case": case, "mode": mode, "answer": answer, "outcome": judge(case, answer, rules[case["rule"]].get("compare"))}
        for (case, mode), answer in zip(todo, ask(command, questions))
    ]


def main():
    parser = argparse.ArgumentParser(description="Run the tests of the Arabic reference against a program")
    parser.add_argument("topic", help="search, copy, join, direction, sort, number, type or spell")
    parser.add_argument("adapter", nargs=argparse.REMAINDER, help="the command that answers for your program")
    parser.add_argument("--level", choices=LEVELS, default="choice", help="the last level to run")
    parser.add_argument("--whole", action="store_true", help="the program only searches for whole words")
    options = parser.parse_args()
    if not options.adapter:
        parser.error("the command of an adapter is missing")
    levels = LEVELS[: LEVELS.index(options.level) + 1]
    rules, results = run(options.topic, options.adapter, levels, options.whole)

    for result in results:
        if result["outcome"] == "failed":
            case = result["case"]
            print(f"{case['id']} ({result['mode']}): {case['about']}")
            if "file" in case:
                print(f"  file     {case['file']}")
                print(f"  expected {case['text']}")
                print(f"  answered {visible(result['answer'].strip())}")
                continue
            if "shapes" in case:
                print(f"  text     {visible(case['text'])}")
                print(f"  expected {words(case)}")
                print(f"  drawn    {words(result['answer'])}")
                continue
            if "word" in case:
                listed = lambda words: ", ".join(visible(word) for word in words) or "nothing"
                print(f"  given    {visible(case['word'])}" + (f" after adding {case['add']}" if "add" in case else ""))
                print(f"  expected {' or '.join(case['answer']) if result['mode'] == 'suggest' else listed(case['answer'])}")
                print(f"  answered {listed(result['answer'][:5])}")
                continue
            if "keys" in case:
                print(f"  given    {visible(case['before'])} {' '.join(case['keys'])}")
                print(f"  expected {visible(case['after'])}")
                print(f"  answered {visible(result['answer'])}")
                continue
            if "given" in case:
                said = lambda answer: "a refusal" if answer in (None, False) else visible(answer) or "nothing"
                print(f"  given    {visible(case['given'])} in {case['country']}")
                print(f"  expected {' or '.join(said(answer) for answer in case['expected'])}")
                print(f"  answered {said(result['answer'])}")
                continue
            if "order" in case:
                print("  expected " + visible(" | ".join(" = ".join(group) for group in case["order"])))
                for answer in result["answer"]:
                    print("  answered " + visible(" | ".join(answer)))
                continue
            if "lines" in case:
                print(f"  text     {visible(case['text'])}, {case['direction']}")
                for name, shown in (("expected", case), ("drawn   ", result["answer"])):
                    print(f"  {name} " + " | ".join(f"\u202d{line}\u202c" for line in shown["lines"]) + (" and something else" if shown.get("unknown") else ""))
                continue
            print(f"  search   {case['query']}")
            print(f"  text     {case['text']}")
            print(f"  expected {case['matches']}")
            print(f"  answered {json.dumps(result['answer'])}")
    bad = False
    for level in levels:
        mine = [r for r in results if rules[r["case"]["rule"]]["level"] == level]
        good = sum(r["outcome"] in ("passed", "found") for r in mine)
        skipped = sum(r["outcome"] == "skipped" for r in mine)
        failed = sorted({r["case"]["rule"] for r in mine if r["outcome"] == "failed"})
        line = f"{level}: {good} of {len(mine) - skipped} passed"
        if skipped:
            line += f", {skipped} not offered"
        if failed:
            line += ", failed in " + " ".join(failed)
        print(line)
        bad = bad or (level != "choice" and bool(failed))
    if any(r["outcome"] == "found" for r in results):
        print("This program does not report places, so only found or not found was checked.")
    sys.exit(bad)


if __name__ == "__main__":
    main()
