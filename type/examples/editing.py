import re
import unicodedata

KEYS = {"\ufef5": "لآ", "\ufef6": "لآ", "\ufef7": "لأ", "\ufef8": "لأ", "\ufef9": "لإ", "\ufefa": "لإ", "\ufefb": "لا", "\ufefc": "لا"}
WORD = re.compile("(?:[^\\W_]|[\u0300-\u036f\u0610-\u061a\u0640\u064b-\u065f\u0670\u06d6-\u06dc\u06df-\u06e8\u06ea-\u06ed\u200c\u200d]|(?<=\\d)[.,،٫٬](?=\\d))+")


def letters(text):
    return re.sub("[\ufef5-\ufefc]", lambda found: KEYS[found[0]], text)


def mark(char):
    return unicodedata.category(char) in ("Mn", "Me") or char in "\u200c\u200d"


def after(text, at):
    at += at < len(text)
    while at < len(text) and mark(text[at]):
        at += 1
    return at


def before(text, at):
    at -= at > 0
    while at > 0 and mark(text[at]):
        at -= 1
    return at


def backspace(text, at):
    return text[: max(at - 1, 0)] + text[at:], max(at - 1, 0)


def delete(text, at):
    return text[:at] + text[after(text, at) :], at


def word(text, at):
    for found in WORD.finditer(text):
        if found.start() <= at < found.end():
            return found.span()
    return at, after(text, at)


def count(text):
    return sum(not mark(char) for char in text)


def name(text):
    return any(char.isalpha() for char in text) and all(char.isalpha() or mark(char) or char in " -'’" for char in text)
