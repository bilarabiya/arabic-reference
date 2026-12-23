import json
import re
from pathlib import Path

HERE = Path(__file__).parent


def real(text):
    return re.sub(r"\\u([0-9a-f]{4})", lambda m: chr(int(m[1], 16)), text)


def visible(text):
    return re.sub(r"[\u200b-\u200f\u202a-\u202e\u2060-\u2069\ufb50-\ufdff\ufe70-\ufeff]", lambda m: f"\\u{ord(m[0]):04x}", text)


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
