import json
import unicodedata
from pathlib import Path

from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen

HERE = Path(__file__).parent
CELL, WIDTH = 100, 1600
JOINING = json.loads((HERE.parent / "letters.json").read_text())
LETTERS = [chr(c) for c in [*range(0x620, 0x640), *range(0x641, 0x64B), 0x671, 0x67E, 0x686, 0x698, 0x6A9, 0x6AF, 0x6BE, 0x6C1, 0x6CC, 0x6D2]]
MARKS = [chr(c) for c in [*range(0x64B, 0x656), 0x670]]
BELOW = "\u064d\u0650\u0655"
ALEFS = "آأإا"
FEATURES = {"initial": "init", "medial": "medi", "final": "fina"}


def shapes():
    for letter in LETTERS:
        for form in ("alone", "initial", "medial", "final"):
            if form == "alone" or letter in JOINING["both"] or (form == "final" and letter in JOINING["right"]):
                yield letter, form
    for alef in ALEFS:
        yield "ل" + alef, "alone"
        yield "ل" + alef, "final"
    yield "ـ", "tatweel"
    for mark in MARKS:
        yield mark, "mark"
    for mark in "\u064c\u064d\u064e\u064f\u0650\u0670":
        yield "\u0651" + mark, "pair"


def name(letters, form):
    return "_".join(f"u{ord(c):04X}" for c in letters) + ("" if form in ("alone", "tatweel", "mark", "pair") else "." + form)


def draw(number, form):
    pen = TTGlyphPen(None)
    small = form in ("mark", "pair")
    bits = f"{number:08b}"
    bits = ("101" if small else "1101") + bits + str(bits.count("1") % 2) + "1"
    height = 150 if small else 400
    at = 0
    for piece in bits.replace("01", "0 1").replace("10", "1 0").split():
        if piece[0] == "1":
            left, right = at * CELL, (at + len(piece)) * CELL
            for i, point in enumerate([(left, 0), (left, height), (right, height), (right, 0)]):
                pen.lineTo(point) if i else pen.moveTo(point)
            pen.closePath()
        at += len(piece)
    return pen.glyph()


def old_codes(glyphs):
    forms = {"isolated": "alone", "initial": "initial", "medial": "medial", "final": "final"}
    for code in [*range(0xFB50, 0xFC00), *range(0xFC5E, 0xFC64), *range(0xFE70, 0xFEFD)]:
        kind, *letters = unicodedata.decomposition(chr(code)).split() or [""]
        letters = "".join(chr(int(c, 16)) for c in letters).strip()
        form = "pair" if len(letters) == 2 and letters[0] == "\u0651" else "pair" if letters[1:] == "\u0651" else forms.get(kind.strip("<>"))
        letters = letters[::-1] if form == "pair" and letters[0] != "\u0651" else letters
        if (letters, form) in glyphs:
            yield code, name(letters, form)


def features(glyphs):
    text = "languagesystem DFLT dflt;\nlanguagesystem arab dflt;\n"
    for form, tag in FEATURES.items():
        rules = "".join(f"sub {name(l, 'alone')} by {name(l, form)};" for l, f in glyphs if f == form and len(l) == 1)
        text += f"feature {tag} {{ {rules} }} {tag};\n"
    rules = "".join(
        f"sub {name('ل', first)} {name(alef, 'final')} by {name('ل' + alef, form)};"
        for alef in ALEFS
        for first, form in (("initial", "alone"), ("medial", "final"))
    )
    text += f"feature rlig {{ lookupflag IgnoreMarks; {rules} }} rlig;\n"
    for mark in MARKS:
        text += f"markClass {name(mark, 'mark')} <anchor 0 {150 if mark in BELOW else 0}> @{'LOW' if mark in BELOW else 'HIGH'};\n"
    single = " ".join(name(*shape) for shape in glyphs if shape[1] in ("alone", "initial", "medial", "final") and len(shape[0]) == 1)
    place = "<anchor {0} 500> mark @HIGH <anchor {0} -100> mark @LOW"
    text += f"feature mark {{ pos base [{single}] {place.format(0)};"
    for letters, form in glyphs:
        if len(letters) == 2 and form != "pair":
            text += f"pos ligature {name(letters, form)} {place.format(WIDTH)} ligComponent {place.format(0)};"
    high, low = (" ".join(name(m, "mark") for m in MARKS if (m in BELOW) == side) for side in (False, True))
    return text + f"}} mark;\nfeature mkmk {{ pos mark [{high}] <anchor 0 200> mark @HIGH; pos mark [{low}] <anchor 0 -50> mark @LOW; }} mkmk;\n"


def build(style):
    glyphs = list(shapes())
    order = [".notdef", "space", "joiner", "nonjoiner"] + [name(*shape) for shape in glyphs]
    outlines = {glyph: TTGlyphPen(None).glyph() for glyph in order[:4]}
    widths = {".notdef": WIDTH, "space": WIDTH, "joiner": 0, "nonjoiner": 0}
    cmap = {0x20: "space", 0x200C: "nonjoiner", 0x200D: "joiner", **dict(old_codes(glyphs))}
    for number, (letters, form) in enumerate(glyphs, 1):
        outlines[name(letters, form)] = draw(number, form)
        widths[name(letters, form)] = 0 if form in ("mark", "pair") else WIDTH * len(letters)
        if len(letters) == 1 and form in ("alone", "tatweel", "mark"):
            cmap[ord(letters)] = name(letters, form)
    font = FontBuilder(1000, isTTF=True)
    font.setupGlyphOrder(order)
    font.setupCharacterMap(cmap)
    font.setupGlyf(outlines)
    font.setupHorizontalMetrics({glyph: (widths[glyph], 0) for glyph in order})
    font.setupHorizontalHeader(ascent=1300, descent=-500)
    font.setupNameTable({"familyName": "Shape Test", "styleName": style, "fullName": f"Shape Test {style}", "psName": f"ShapeTest-{style}"})
    bold = style == "Bold"
    font.setupOS2(sTypoAscender=1300, sTypoDescender=-500, usWinAscent=1300, usWinDescent=500, usWeightClass=700 if bold else 400, fsSelection=0x20 if bold else 0x40)
    font.setupHead(unitsPerEm=1000, macStyle=int(bold), created=0, modified=0)
    font.setupPost()
    addOpenTypeFeaturesFromString(font.font, features(glyphs))
    font.font.recalcTimestamp = False
    font.save(HERE / f"ShapeTest-{style}.ttf")
    return {number: list(shape) for number, shape in enumerate(glyphs, 1)}


if __name__ == "__main__":
    build("Bold")
    codes = build("Regular")
    (HERE / "codes.json").write_text(json.dumps(codes, ensure_ascii=False) + "\n")
    print(len(codes), "shapes")
