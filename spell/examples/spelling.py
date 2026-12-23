import json
import re
import unicodedata
from pathlib import Path

COMMON = json.loads((Path(__file__).parent.parent / "known.json").read_text(encoding="utf-8"))
WORD = re.compile("[\u0620-\u065f\u066e-\u06d3\u06d5-\u06ed\u06fa-\u06ff\ufb50-\ufdff\ufe70-\ufefc][\u0610-\u061a\u061c\u0620-\u065f\u066e-\u06d3\u06d5-\u06ed\u06fa-\u06ff\ufb50-\ufdff\ufe70-\ufefc\u200b-\u200f]*")
EXTRA = re.compile("[\u0610-\u061a\u061c\u0640\u064b-\u065f\u0670\u06d6-\u06ed\u200b-\u200f\u2066-\u2069\ufeff]")
BORROWED = str.maketrans("ڤپٱ", "فبا")
ALEF = {"ا": "أإآ", "أ": "اإآ", "إ": "اأآ", "آ": "اأإ"}
SOFT = str.maketrans("أإآؤئ", "اااوي")
ENDS = {"ه": "ة", "ة": "ه", "ى": "ي", "ي": "ى"}
JOINED = re.compile("^([وف]?(?:[بلك]?ال|لل|[بلك])?)(.+)$")
APART = ["عبد", "يا", "لا", "ما"]


def plain(word):
    return EXTRA.sub("", unicodedata.normalize("NFKC", word)).translate(BORROWED)


def words(text):
    return [(found.start(), found.end()) for found in WORD.finditer(text)]


def mistakes(text, known):
    return [text[start:end] for start, end in words(text) if not known(plain(text[start:end]))]


def fronts(word):
    front, rest = JOINED.match(word).groups()
    return [("", word), (word[0], word[1:]), (front, rest)] if front and len(word) > 1 else [("", word)]


def slips(word):
    for front, rest in reversed(fronts(word)):
        if rest.startswith("ال") and len(rest) > 3:
            continue
        for start in [rest] + [letter + rest[1:] for letter in ALEF.get(rest[0], "")]:
            ends = [start, start[:-1] + ENDS.get(start[-1], start[-1])]
            for end in reversed(ends) if start.endswith("يه") else ends:
                yield front + end
                yield front + end[0] + end[1:].translate(SOFT)


def suggest(word, known):
    word = plain(word)
    short = re.sub(r"(.)\1\1+", r"\1", word)
    found = [front + COMMON[rest] for front, rest in fronts(word) if rest in COMMON]
    if short != word and known(short):
        found.append(short)
    found += [form for form in slips(short) if form != word and known(form)]
    for front, rest in fronts(short)[:2]:
        for first in APART:
            if rest.startswith(first) and len(rest) > len(first) + 2 and known(rest[len(first) :]):
                found.append(f"{front}{first} {rest[len(first):]}")
    return list(dict.fromkeys(found))


def learned(known, added):
    names = {plain(word) for word in added}
    return lambda word: known(word) or any(rest in names for _, rest in fronts(word))
