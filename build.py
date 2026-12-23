import hashlib
import json
import re
import sys
import unicodedata
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE / "direction/examples"))

from order import lines as shown


def real(text):
    return re.sub(r"\\u([0-9a-f]{4})", lambda m: chr(int(m[1], 16)), text)


def visible(text):
    return re.sub(r"[\u200b-\u200f\u202a-\u202e\u2060-\u2069\ufb50-\ufdff\ufe70-\ufeff]", lambda m: f"\\u{ord(m[0]):04x}", text)


FORMS = {"a": "alone", "i": "initial", "m": "medial", "f": "final", "t": "tatweel", "?": "any"}
HIDDEN = [0x20, 0x61C, 0x200E, 0x200F, *range(0x202A, 0x202F), *range(0x2066, 0x206A)]
MARKS = dict(zip("AUIauisohd", "\u064b\u064c\u064d\u064e\u064f\u0650\u0651\u0652\u0654\u0670"))


def shapes(text, written):
    letters = [c for c in text if c.isalpha() and unicodedata.category(c) != "Mn"]
    for token in written.split():
        form, _, marks = token.partition("+")
        size = 2 if form[0] == "L" else 1
        held = marks.split("/") if marks else [""] * size
        taken, letters = "".join(letters[:size]), letters[size:]
        yield {"letters": taken, "form": FORMS[form[-1]], "marks": ["".join(MARKS[m] for m in part) for part in held]}
    if letters:
        raise SystemExit(f"The shapes of {text} do not cover all of its letters")


def ranked(answer, groups):
    at = 0
    for group in groups:
        if sorted(answer[at : at + len(group)]) != sorted(group):
            return False
        at += len(group)
    return at == len(answer)


def cases(topic):
    rules = {rule["name"] for rule in json.loads((HERE / topic / "rules.json").read_text())["rules"]}
    count = {}
    header, *lines = (HERE / topic / "cases.tsv").read_text().splitlines()
    for line in lines:
        rule, *rest = line.split("\t")
        if rule not in rules:
            raise SystemExit(f"No rule is called {rule}")
        if header.split("\t")[1] == "file":
            file, expected, about = rest
            count[rule] = count.get(rule, 0) + 1
            yield {
                "id": f"{rule}-{count[rule]}",
                "rule": rule,
                "modes": ["read"],
                "file": f"samples/{file}.pdf",
                "text": expected.replace("|", "\n"),
                "about": about,
            }
            continue
        if header.split("\t")[2] == "style":
            text, style, written, about = rest
            count[rule] = count.get(rule, 0) + 1
            style = re.fullmatch(r"(?:(\d+):(\d+) )?(\w+)(?: (\d+))?|", style)
            yield {
                "id": f"{rule}-{count[rule]}",
                "rule": rule,
                "modes": ["draw"],
                "text": real(text),
                **({"style": style[3]} if style[3] else {}),
                **({"part": [int(style[1]), int(style[2])]} if style[1] else {}),
                **({"after": int(style[4])} if style[4] else {}),
                "shapes": list(shapes(real(text), written)),
                "about": about,
            }
            continue
        if header.split("\t")[2] == "word":
            kind, word, answer, about = rest
            count[rule] = count.get(rule, 0) + 1
            added, _, text = real(word).rpartition(" > ")
            yield {
                "id": f"{rule}-{count[rule]}",
                "rule": rule,
                "modes": [kind],
                **({"add": added} if added else {}),
                "word": text,
                "answer": [part for part in real(answer).split(" / ") if part],
                "about": about,
            }
            continue
        if header.split("\t")[2] == "before":
            kind, before, keys, after, about = rest
            count[rule] = count.get(rule, 0) + 1
            yield {
                "id": f"{rule}-{count[rule]}",
                "rule": rule,
                "modes": [kind],
                "before": real(before),
                "keys": keys.split(),
                "after": real(after),
                "about": about,
            }
            continue
        if header.split("\t")[1] == "kind":
            kind, country, given, match, expected, about = rest
            count[rule] = count.get(rule, 0) + 1
            yield {
                "id": f"{rule}-{count[rule]}",
                "rule": rule,
                "modes": [kind],
                "country": country,
                "given": real(given),
                "match": match,
                "expected": [None if answer == "no" else answer for answer in expected.split(" | ")],
                "about": about,
            }
            continue
        if header.split("\t")[2] == "language":
            mode, language, order, about = rest
            count[rule] = count.get(rule, 0) + 1
            groups = [[real(word) for word in group.split(" = ")] for group in order.split(" | ")]
            words = [word for group in groups for word in group]
            mixed = sorted(words, key=lambda word: hashlib.sha256(word.encode()).digest())
            yield {
                "id": f"{rule}-{count[rule]}",
                "rule": rule,
                "modes": [mode],
                "language": language,
                "list": mixed[::-1] if ranked(mixed, groups) else mixed,
                "order": groups,
                "about": about,
            }
            continue
        if header.split("\t")[2] == "direction":
            text, direction, cut, about = rest
            count[rule] = count.get(rule, 0) + 1
            cuts = [int(cut)] if cut else []
            yield {
                "id": f"{rule}-{count[rule]}",
                "rule": rule,
                "modes": ["draw"],
                "text": real(text),
                "direction": direction,
                **({"after": cuts[0]} if cuts else {}),
                "lines": ["".join(c for c in line if ord(c) not in HIDDEN) for line in shown(real(text), direction, cuts)],
                "about": about,
            }
            continue
        modes, query, marked, about = rest
        text, matches = "", []
        for part in re.split(r"([\[\]])", real(marked)):
            if part == "[":
                matches.append([len(text)])
            elif part == "]":
                matches[-1].append(len(text))
            else:
                text += part
        count[rule] = count.get(rule, 0) + 1
        yield {
            "id": f"{rule}-{count[rule]}",
            "rule": rule,
            "modes": modes.split(","),
            "query": real(query),
            "text": text,
            "matches": matches,
            "about": about,
        }


if __name__ == "__main__":
    for path in sorted(HERE.glob("*/cases.tsv")):
        lines = [visible(json.dumps(case, ensure_ascii=False)) for case in cases(path.parent.name)]
        (path.parent / "cases.jsonl").write_text("\n".join(lines) + "\n")
        print(path.parent.name, len(lines))
