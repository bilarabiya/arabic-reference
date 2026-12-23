import json
from pathlib import Path

from PIL import Image

CODES = json.loads((Path(__file__).parent / "font/codes.json").read_text())
KINDS = (("1101", 14, 0.4), ("101", 13, 0.15))
LETTER = 16


def marks_in(path, size):
    picture = Image.open(path).convert("RGBA")
    page = Image.new("RGBA", picture.size, "white")
    page.alpha_composite(picture)
    page = page.convert("L").point(lambda p: 255 * (p < 128))
    wide, high = page.size
    dark = page.load()
    cell = size / 10
    is_dark = lambda x, y: 0 <= x < wide and 0 <= y < high and bool(dark[int(x), int(y)])
    found, left = [], page.copy()
    box = page.getbbox() or (0, 0, 0, 0)
    for y in range(box[1], box[3]):
        for x in range(box[0], box[2]):
            if not dark[x, y] or is_dark(x - 1, y) or is_dark(x, y - 1):
                continue
            for start, cells, tall in KINDS:
                middle = y + tall * size / 2
                bits = "".join("01"[is_dark(x + (i + 0.5) * cell, middle)] for i in range(cells + 1))
                code = bits[len(start) : -3]
                known = CODES.get(str(int(code, 2)))
                right = bits.startswith(start) and bits[-2:] == "10" and bits[-3] == str(code.count("1") % 2)
                if right and known and (known[1] in ("mark", "pair")) == (start == "101"):
                    found.append({"x": x / cell, "y": y / cell, "letters": known[0], "form": known[1]})
                    left.paste(0, (max(0, x - 2), max(0, y - 2), int(x + cells * cell) + 3, int(y + tall * size) + 3))
                    break
    rest = left.getbbox()
    return found, sum(left.histogram()[128:]) if rest else 0


def read(path, size):
    found, rest = marks_in(path, size)
    marks = sorted((m for m in found if m["form"] in ("mark", "pair")), key=lambda m: m["y"])
    letters = [m for m in found if m["form"] not in ("mark", "pair")]
    letters.sort(key=lambda m: (round(m["y"] / 6), -m["x"]))
    spots = []
    for letter in letters:
        letter["wide"] = LETTER * len(letter["letters"])
        letter["marks"] = [[] for _ in letter["letters"]]
        for i, _ in enumerate(letter["letters"]):
            spots.append((letter["x"] + LETTER * (len(letter["letters"]) - 1 - i), letter, letter["marks"][i]))
    loose = 0
    taken = {}
    for mark in marks:
        near = [s for s in spots if abs(s[0] - mark["x"]) < 1 and abs(s[1]["y"] - mark["y"]) < 7]
        if not near or mark["form"] == "pair":
            loose += 1
            continue
        spot, letter, held = near[0]
        above = mark["y"] < letter["y"]
        rows = taken.setdefault((id(held), above), {})
        row = round(mark["y"])
        if row in rows:
            loose += 1
        rows[row] = True
        held.append((abs(mark["y"] - letter["y"]), mark["letters"], above))
    shapes = []
    for i, letter in enumerate(letters):
        after = letters[i + 1] if i + 1 < len(letters) and abs(letters[i + 1]["y"] - letter["y"]) < 3 else None
        joins = letter["form"] in ("initial", "medial", "tatweel") and after and after["form"] in ("medial", "final", "tatweel")
        gap = joins and abs(letter["x"] - after["x"] - after["wide"]) > 0.6
        order = lambda held: "".join(m for _, m, _ in sorted((h for h in held if h[2]))) + "".join(m for _, m, _ in sorted((h for h in held if not h[2])))
        shapes.append({"letters": letter["letters"], "form": letter["form"], "marks": [order(h) for h in letter["marks"]], **({"gap": True} if gap else {})})
    return {"shapes": shapes, "loose": loose, "unknown": rest > size * size / 20}
