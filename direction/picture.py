import json
from pathlib import Path

from PIL import Image

CODES = json.loads((Path(__file__).parent / "font/codes.json").read_text())


def read(path, size):
    picture = Image.open(path).convert("RGBA")
    page = Image.new("RGBA", picture.size, "white")
    page.alpha_composite(picture)
    page = page.convert("L").point(lambda p: 255 * (p < 128))
    wide, high = page.size
    dark, left = page.load(), page.copy()
    cell = size / 8
    is_dark = lambda x, y: 0 <= x < wide and 0 <= y < high and bool(dark[int(x), int(y)])
    found = []
    box = page.getbbox() or (0, 0, 0, 0)
    for y in range(box[1], box[3]):
        for x in range(box[0], box[2]):
            if not dark[x, y] or is_dark(x - 1, y) or is_dark(x, y - 1):
                continue
            rows = [[is_dark(x + (column + 0.5) * cell, y + (row + 0.5) * cell) for column in range(6)] for row in range(5)]
            bits = "".join("01"[value] for row in rows[:4] for value in row[1:5])
            number = int(bits[:8], 2)
            framed = all(row[0] for row in rows) and all(rows[4][:5]) and not any(row[5] for row in rows)
            seen = any(abs(x - a) < 2 * cell and abs(y - b) < 2 * cell for a, b, _ in found[-60:])
            if framed and not seen and int(bits[8:], 2) == 255 - number and 0 < number <= len(CODES):
                found.append((x, y, CODES[number - 1]))
                left.paste(0, (max(0, x - 2), max(0, y - 2), int(x + 5 * cell) + 3, int(y + 5 * cell) + 3))
    lines = []
    for x, y, char in sorted(found, key=lambda f: f[1]):
        if lines and abs(lines[-1][0] - y) < size / 2:
            lines[-1][1].append((x, char))
        else:
            lines.append((y, [(x, char)]))
    rest = sum(left.histogram()[128:])
    return {"lines": ["".join(char for _, char in sorted(line)) for _, line in lines], "unknown": rest > size * size / 20}
