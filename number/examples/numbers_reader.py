import json
import re
import unicodedata
from pathlib import Path

COUNTRIES = json.loads((Path(__file__).parent.parent / "countries.json").read_text())
HIDDEN = re.compile("[\u061c\u200b-\u200f\u202a-\u202e\u2060-\u2069\ufeff]")
SPACES = "[ \u00a0\u2009\u202f]"


def plain(text):
    text = HIDDEN.sub("", text).strip()
    return "".join(str(unicodedata.decimal(c)) if c.isdecimal() else c for c in text)


def read(text, country="EG"):
    comma = COUNTRIES[country]["decimal"] == ","
    group, decimal = ("[.٬]", "[,،٫]") if comma else ("[,،٬]", "[.٫]")
    found = re.fullmatch(rf"([+\-−]?){SPACES}*(\d{{1,3}}(?:(?:{group}|{SPACES})\d{{3}})+|\d*)(?:{decimal}(\d+))?", plain(text))
    if not found or not (found[2] or found[3]):
        return None
    whole = re.sub(r"\D", "", found[2]).lstrip("0") or "0"
    part = (found[3] or "").rstrip("0")
    value = whole + ("." + part if part else "")
    return "-" + value if found[1] in ("-", "−") and value != "0" else value


def code(text):
    text = re.sub(rf"{SPACES}|[-()/.]", "", plain(text))
    return text if re.fullmatch(r"\+?[0-9]+", text) else None


def form(number):
    if number in (0, 1, 2):
        return ("zero", "one", "two")[int(number)]
    rest = number % 100
    if 3 <= rest <= 10 and rest == int(rest):
        return "few"
    if 11 <= rest <= 99 and rest == int(rest):
        return "many"
    return "other"
