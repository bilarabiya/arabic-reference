import json
import re
import sys
import unicodedata
from functools import cmp_to_key
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent))

from adapters.icu import Icu

MARKS = "\u064b\u064c\u064d\u064e\u064f\u0650\u0651\u0652\u0653\u0656\u0657\u0658\u0670"
ALPHABET = "ابتثجحخدذرزسشصضطظعغفقكلمنهوي"
MADDA = "آ"


def grouped(characters, icu):
    full, first = icu.compare(), icu.compare(strength=0)
    groups = []
    for char in sorted(characters, key=cmp_to_key(full)):
        if groups and first(groups[-1][-1], char) == 0:
            groups[-1] += char
        else:
            groups.append(char)
    return groups


def words():
    found = set()
    for path in HERE.parent.glob("*/*.md"):
        found.update(re.findall(r"[\u0600-\u06ff]+(?: [\u0600-\u06ff]+)?", path.read_text()))
    for line in (HERE / "cases.jsonl").read_text().splitlines():
        found.update(json.loads(line)["list"])
    return sorted(found)


def pairs(chance, count=10000):
    known = words()
    letters = [c for c in map(chr, range(0x620, 0x6D6)) if unicodedata.category(c) == "Lo" and unicodedata.normalize("NFKC", c) == c]

    def made():
        base = list(chance.choice(["سأل", "ابت", "يىئ", "آأا"])) if chance.random() < 0.5 else chance.sample(letters, 3)
        chance.shuffle(base)
        return "".join(c + (chance.choice(MARKS) if chance.random() < 0.3 else "") for c in base) + chance.choice(["", "", " 12", " ٣", "-a", "B", "،"])

    for _ in range(count):
        yield chance.choice(known), chance.choice(known)
        yield made(), made()


def table():
    icu = Icu()
    known = [chr(c) for c in range(0x620, 0x6D6)]
    letters = [c for c in known if unicodedata.category(c) == "Lo" and unicodedata.normalize("NFKC", c) == c and c != MADDA]
    signs = [chr(c) for c in range(0x20, 0x7F) if not chr(c).isalnum()] + list("«»“”‘’–—…،؛؟٪٫٬")
    full = icu.compare()
    return {
        "alphabet": ALPHABET,
        "letters": grouped(letters, icu),
        "signs": grouped(signs, icu),
        "marks": "".join(sorted(MARKS, key=cmp_to_key(lambda a, b: full("ب" + a, "ب" + b)))),
    }


if __name__ == "__main__":
    (HERE / "letters.json").write_text(json.dumps(table(), ensure_ascii=False, indent=1) + "\n")
