import json
import re
import unicodedata
from pathlib import Path

DATA = json.loads((Path(__file__).parent.parent / "letters.json").read_text())
SIGNS = {char: i for i, group in enumerate(DATA["signs"]) for char in group}
LETTERS = {char: (i, j) for i, group in enumerate(DATA["letters"]) for j, char in enumerate(group)}
MARKS = {char: i for i, char in enumerate(DATA["marks"])}
LAST = len(DATA["letters"][0])
HIDDEN = re.compile("[\u0640\u00ad\u061c\u200b-\u200f\u202a-\u202e\u2060-\u2069\ufeff]")


def normal(text):
    text = unicodedata.normalize("NFKD", HIDDEN.sub("", text))
    return re.sub("[^\u0300-\u036f]+", lambda part: unicodedata.normalize("NFC", part[0]), text)


def key(text, value=False, names=False):
    first, second, third = [], [], []

    def add(place, form="0", size="0"):
        first.append(place)
        second.append(form)
        third.append(size)

    for part in re.findall(r"\d+|\D", " ".join(normal(text).split())):
        if part.isdecimal():
            digits = "".join(str(unicodedata.decimal(d)) for d in part)
            if value:
                digits = digits.lstrip("0")
                add(chr(0x50 + min(len(digits), 90)))
            for d in digits:
                add(chr(0x50 + int(d)))
        elif part == "آ":
            add(chr(0x100))
            add(chr(0x100), chr(0x30 + LAST))
        elif part in LETTERS:
            place, form = LETTERS[part]
            add(chr(0x100 + place), chr(0x30 + form))
        elif part in MARKS:
            third.append(chr(0x61 + MARKS[part]))
        elif unicodedata.category(part) == "Mn":
            second.append(chr(0x100 + ord(part)))
        elif part in SIGNS:
            if not (names and unicodedata.category(part)[0] in "ZP"):
                add(chr(0x21 + SIGNS[part]))
        elif "a" <= part.lower() <= "z":
            add(chr(0x200 + ord(part.lower()) - 0x61), size=str(int(part != part.lower())))
        else:
            add("\u02ff" + part)
    return " ".join(["".join(first), "".join(second), "".join(third), text])


def order(words, **options):
    return sorted(words, key=lambda word: key(word, **options))


def heading(text):
    first = next((char for char in normal(text) if char.isalnum()), "")
    if first.isdecimal() or not first:
        return "#"
    if first != "آ" and first not in LETTERS:
        return first.upper()
    place = 0 if first == "آ" else LETTERS[first][0]
    return next(char for char in reversed(DATA["alphabet"]) if LETTERS[char][0] <= place)
