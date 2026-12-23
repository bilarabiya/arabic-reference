import json
import unicodedata
from pathlib import Path

from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen

HERE = Path(__file__).parent
CELL, WIDTH = 125, 875
LETTERS = [chr(c) for c in [*range(0x621, 0x63B), *range(0x641, 0x64B), 0x67E, 0x686, 0x6A9, 0x6AF, 0x6CC]]
SIGNS = [chr(c) for c in range(0x21, 0x7F)] + [*"«»،؛؟٪٫٬–—…•×÷€"]
NUMBERS = [chr(start + i) for start in (0x660, 0x6F0) for i in range(10)]
HIDDEN = [chr(c) for c in [0x61C, 0x200E, 0x200F, *range(0x202A, 0x202F), *range(0x2066, 0x206A)]]
SHOWN = [*SIGNS, *NUMBERS, *LETTERS, *HIDDEN]


def draw(number):
    pen = TTGlyphPen(None)
    bits = f"{number:08b}{255 - number:08b}"
    cells = [(0, row) for row in range(5)] + [(column, 0) for column in range(1, 5)]
    cells += [(1 + i % 4, 4 - i // 4) for i, bit in enumerate(bits) if bit == "1"]
    for row in range(5):
        at = 0
        while at < 5:
            end = at
            while (end, row) in cells:
                end += 1
            if end > at:
                box = [(at, row), (at, row + 1), (end, row + 1), (end, row)]
                for i, (x, y) in enumerate(box):
                    (pen.lineTo if i else pen.moveTo)((x * CELL, y * CELL))
                pen.closePath()
            at = max(end, at + 1)
    return pen.glyph()


def old_codes():
    for code in [*range(0xFB50, 0xFC00), *range(0xFE70, 0xFEFD)]:
        kind, *letters = unicodedata.decomposition(chr(code)).split() or [""]
        if len(letters) == 1 and chr(int(letters[0], 16)) in LETTERS:
            yield code, f"u{letters[0]}"


def build():
    names = [f"u{ord(char):04X}" for char in SHOWN]
    order = [".notdef", "space", *names]
    outlines = {name: TTGlyphPen(None).glyph() for name in order[:2]} | {name: draw(i) for i, name in enumerate(names, 1)}
    font = FontBuilder(1000, isTTF=True)
    font.setupGlyphOrder(order)
    font.setupCharacterMap({0x20: "space", 0xA0: "space", **{ord(char): name for char, name in zip(SHOWN, names)}, **dict(old_codes())})
    font.setupGlyf(outlines)
    font.setupHorizontalMetrics({name: (WIDTH, 0) for name in order})
    font.setupHorizontalHeader(ascent=1100, descent=-300)
    font.setupNameTable({"familyName": "Order Test", "styleName": "Regular", "fullName": "Order Test Regular", "psName": "OrderTest-Regular"})
    font.setupOS2(sTypoAscender=1100, sTypoDescender=-300, usWinAscent=1100, usWinDescent=300, fsSelection=0x40)
    font.setupHead(unitsPerEm=1000, created=0, modified=0)
    font.setupPost()
    font.font.recalcTimestamp = False
    font.save(HERE / "OrderTest-Regular.ttf")
    (HERE / "codes.json").write_text(json.dumps("".join(SHOWN), ensure_ascii=True) + "\n")
    print(len(SHOWN), "characters")


if __name__ == "__main__":
    build()
