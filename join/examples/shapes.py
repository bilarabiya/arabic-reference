import json
import sys
import unicodedata
from pathlib import Path

JOINING = json.loads((Path(__file__).parent.parent / "letters.json").read_text())
ALEFS = "آأإاٱ"
LAMS = "ل"
FORMS = {(False, False): "alone", (False, True): "initial", (True, True): "medial", (True, False): "final"}
FIRST = "\u0654\u0655\u0658\u06dc\u06e3\u06e7\u06e8\u08ca\u08cb\u08cd\u08ce\u08cf\u08d3\u08f3"


def kind(char):
    if char in "\u0640\u200d":
        return "causes"
    if char in JOINING["both"]:
        return "both"
    if char in JOINING["right"]:
        return "right"
    return "clear" if char != "\u200c" and unicodedata.category(char) in ("Mn", "Me", "Cf") else "none"


def in_order(marks):
    marks = [*unicodedata.normalize("NFD", marks)]
    above = [m for m in marks if unicodedata.combining(m) not in (29, 32, 220)]
    below = [m for m in marks if m not in above]
    rank = lambda m: (m not in FIRST, m != "\u0651")
    return "".join(sorted(above, key=rank) + sorted(below, key=rank))


def shapes(text):
    pieces = []
    for char in text:
        if kind(char) != "clear":
            pieces.append({"letters": char, "kind": kind(char), "marks": [""]})
        elif pieces and unicodedata.category(char) == "Mn":
            pieces[-1]["marks"][-1] += char
    for before, after in zip(pieces, pieces[1:]):
        joined = before["kind"] in ("both", "causes") and after["kind"] in ("both", "right", "causes")
        before["next"] = after["previous"] = joined
    found = []
    for piece in pieces:
        if piece["letters"] in "\u200c\u200d" or piece["letters"].isspace():
            found.append(None)
            continue
        before = found[-1] if found else None
        marks = in_order(piece["marks"][0])
        if before and before["letters"] in LAMS and piece["letters"] in ALEFS and piece.get("previous"):
            before["letters"] += piece["letters"]
            before["marks"].append(marks)
            before["form"] = {"initial": "alone", "medial": "final"}[before["form"]]
            continue
        form = FORMS[piece.get("previous", False), piece.get("next", False)]
        found.append({"letters": piece["letters"], "form": "tatweel" if piece["letters"] == "ـ" else form, "marks": [marks]})
    return [piece for piece in found if piece]


if __name__ == "__main__":
    for shape in shapes(sys.argv[1]):
        print(shape["letters"], shape["form"], *(m or "." for m in shape["marks"]))
