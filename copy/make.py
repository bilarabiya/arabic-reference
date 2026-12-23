import io
import re
import sys
import zlib
from pathlib import Path

import uharfbuzz as hb
from fontTools import subset
from fontTools.ttLib import TTFont

HERE = Path(__file__).parent
WHOLE, PIECES = map(Path, sys.argv[1:3])
SIZE = 20
WIDTH, HEIGHT = 420, 200
MARGIN = 30
RUN = re.compile(r"[A-Za-z0-9.\u0660-\u0669]*[A-Za-z0-9\u0660-\u0669]|[^A-Za-z0-9\u0660-\u0669]+")
SHAPES = {"ذ": "ﺫ", "ه": "ﻫ", "ب": "ﺐ", "م": "ﻣ", "ح": "ﺤ", "د": "ﺪ"}


class Font:
    def __init__(self, name):
        self.path = name
        self.shaper = hb.Font(hb.Face(hb.Blob.from_file_path(str(self.path))))
        self.units = self.shaper.face.upem
        self.codes = {}

    def shape(self, text, rtl):
        buffer = hb.Buffer()
        buffer.add_str(text)
        buffer.direction = "rtl" if rtl else "ltr"
        buffer.script = "Arab" if rtl else "Latn"
        hb.shape(self.shaper, buffer)
        clusters = {}
        x = 0
        for info, at in zip(buffer.glyph_infos, buffer.glyph_positions):
            scale = SIZE / self.units
            clusters.setdefault(info.cluster, []).append((info.codepoint, x + at.x_offset * scale, at.y_offset * scale))
            x += at.x_advance * scale
        starts = sorted(clusters) + [len(text)]
        return [(text[start : starts[starts.index(start) + 1]], clusters[start]) for start in clusters], x

    def width(self, glyph):
        return self.shaper.get_glyph_h_advance(glyph) * SIZE / self.units

    def code(self, glyph, text):
        return self.codes.setdefault((glyph, text), len(self.codes) + 1)

    def objects(self, first):
        glyphs = sorted({glyph for glyph, _ in self.codes})
        options = subset.Options(retain_gids=True, notdef_outline=True, hinting=False, layout_features=[], name_IDs=[])
        font = TTFont(self.path)
        if "FFTM" in font:
            del font["FFTM"]
        maker = subset.Subsetter(options)
        maker.populate(gids=glyphs)
        maker.subset(font)
        for table in ("GSUB", "GPOS", "GDEF", "DSIG"):
            if table in font:
                del font[table]
        data = io.BytesIO()
        font.save(data)
        by_code = {code: pair for pair, code in self.codes.items()}
        gids = b"\0\0" + b"".join(by_code[code][0].to_bytes(2, "big") for code in sorted(by_code))
        order = font.getGlyphOrder()
        widths = " ".join(
            f"{code} [{font['hmtx'][order[by_code[code][0]]][0] * 1000 / self.units:.0f}]" for code in sorted(by_code)
        )
        lines = "\n".join(
            f"<{code:04x}> <{text.encode('utf-16-be').hex()}>" for code, (_, text) in sorted(by_code.items()) if text
        )
        count = len(lines.splitlines())
        cmap = (
            "/CIDInit /ProcSet findresource begin\n12 dict begin\nbegincmap\n/CMapType 2 def\n"
            "1 begincodespacerange\n<0000> <ffff>\nendcodespacerange\n"
            f"{count} beginbfchar\n{lines}\nendbfchar\nendcmap\nend\nend"
        )
        name = "/Sample+" + self.path.stem
        up, down = (value * 1000 // self.units for value in (font["hhea"].ascent, font["hhea"].descent))
        return [
            f"<< /Type /Font /Subtype /Type0 /BaseFont {name} /Encoding /Identity-H /DescendantFonts [{first + 1} 0 R] /ToUnicode {first + 5} 0 R >>",
            f"<< /Type /Font /Subtype /CIDFontType2 /BaseFont {name} /CIDSystemInfo << /Registry (Adobe) /Ordering (Identity) /Supplement 0 >> /FontDescriptor {first + 2} 0 R /CIDToGIDMap {first + 4} 0 R /W [{widths}] >>",
            f"<< /Type /FontDescriptor /FontName {name} /Flags 4 /FontBBox [-500 {down} 1500 {up}] /ItalicAngle 0 /Ascent {up} /Descent {down} /CapHeight 700 /StemV 80 /FontFile2 {first + 3} 0 R >>",
            stream(data.getvalue()),
            stream(gids),
            stream(cmap.encode()),
        ]


def stream(data, extra=""):
    packed = zlib.compress(data, 9)
    return f"<< /Length {len(packed)} /Filter /FlateDecode {extra}>>\nstream\n".encode() + packed + b"\nendstream"


def write(name, fonts, content):
    objects = ["<< /Type /Catalog /Pages 2 0 R >>", "<< /Type /Pages /Kids [3 0 R] /Count 1 >>", None, stream(content.encode())]
    places = []
    for font in fonts:
        places.append(len(objects) + 1)
        objects += font.objects(places[-1])
    names = " ".join(f"/F{i} {place} 0 R" for i, place in enumerate(places))
    objects[2] = f"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 {WIDTH} {HEIGHT}] /Contents 4 0 R /Resources << /Font << {names} >> >> >>"
    out = b"%PDF-1.7\n%\xe2\xe3\xcf\xd3\n"
    offsets = []
    for number, body in enumerate(objects, 1):
        offsets.append(len(out))
        out += f"{number} 0 obj\n".encode() + (body if isinstance(body, bytes) else body.encode()) + b"\nendobj\n"
    table = "".join(f"{offset:010d} 00000 n \n" for offset in offsets)
    start = len(out)
    out += f"xref\n0 {len(objects) + 1}\n0000000000 65535 f \n{table}trailer\n<< /Size {len(objects) + 1} /Root 1 0 R >>\nstartxref\n{start}\n%%EOF\n".encode()
    (HERE / "samples" / f"{name}.pdf").write_bytes(out)


class Text:
    def __init__(self):
        self.out = []
        self.fonts = []
        self.string = ""

    def begin(self):
        self.out.append("BT")
        self.font = self.pen = None

    def flush(self):
        if self.string:
            self.out.append(f"<{self.string}> Tj")
        self.string = ""

    def open(self, text):
        self.flush()
        self.out.append(f"/Span << /ActualText <feff{text.encode('utf-16-be').hex()}> >> BDC")

    def close(self):
        self.flush()
        self.out.append("EMC")

    def show(self, font, code, x, y, width):
        if font not in self.fonts:
            self.fonts.append(font)
        if font is not self.font:
            self.flush()
            self.out.append(f"/F{self.fonts.index(font)} {SIZE} Tf")
            self.font = font
        if self.pen is None or abs(self.pen[0] - x) > 0.05 or abs(self.pen[1] - y) > 0.05:
            self.flush()
            self.out.append(f"1 0 0 1 {x:.2f} {y:.2f} Tm")
        self.string += f"{code:04x}"
        self.pen = (x + width, y)

    def end(self):
        self.flush()
        self.out.append("ET")


def draw(lines, font=WHOLE, order="drawn", stored=lambda text: text, pieces=False, replaced=None, beside=()):
    arabic = Font(font)
    latin = arabic if font is WHOLE else Font(WHOLE)
    page = Text()
    rows = [(WIDTH - MARGIN, HEIGHT - 45 - 32 * i, line) for i, line in enumerate(lines)]
    rows += [(WIDTH / 2 - MARGIN, HEIGHT - 45 - 32 * i, line) for i, line in enumerate(beside)]
    for edge, y, text in rows:
        runs = []
        x = edge
        for run in RUN.findall(text):
            rtl = not re.search(r"[A-Za-z0-9\u0660-\u0669]", run)
            face = latin if re.search("[A-Za-z0-9]", run) else arabic
            clusters, wide = face.shape(run, rtl)
            x -= wide
            runs.append((x, rtl, face, clusters))
        page.begin()
        for x, rtl, face, clusters in runs if order == "read" else reversed(runs):
            for text, glyphs in reversed(clusters) if rtl and order == "read" else clusters:
                mark = replaced(text) if replaced else (text if pieces and len(glyphs) > 1 else None)
                if mark:
                    page.open(mark)
                for i, (glyph, dx, dy) in enumerate(glyphs):
                    letter = ("" if pieces or replaced else stored(text)) if mark else (stored(text) if i == 0 else "")
                    if replaced:
                        letter = "\ufffd"
                    page.show(face, face.code(glyph, letter), x + dx, y + dy, face.width(glyph))
                if mark:
                    page.close()
        page.end()
    return page.fonts, "\n".join(page.out)


def backwards(text):
    return text[::-1] if len(text) == 2 and text[0] == "ل" else text


def shapes(text):
    return SHAPES.get(text, text)


if __name__ == "__main__":
    samples = {
        "order-drawn": dict(lines=["ذهب محمد مع والده"]),
        "order-read": dict(lines=["ذهب محمد مع والده"], order="read"),
        "lam-alef": dict(lines=["خلال السلام"]),
        "lam-alef-hamza": dict(lines=["الآن لأنه الإسلام"]),
        "pieces": dict(lines=["المكتبة الكبيرة قريبة"], font=PIECES, pieces=True),
        "pieces-read": dict(lines=["المكتبة الكبيرة قريبة"], font=PIECES, pieces=True, order="read"),
        "marks": dict(lines=["مُحَمَّدٌ كَتَبَ"], font=PIECES, pieces=True),
        "marks-read": dict(lines=["بِناءً عَلَى"], font=PIECES, pieces=True, order="read"),
        "replacement": dict(lines=["كتاب جديد"], replaced=lambda text: text),
        "numbers": dict(lines=["سنة 2026 و ١٤٤٨"]),
        "numbers-two": dict(lines=["من 2018 إلى 2019"]),
        "numbers-part": dict(lines=["السعر 3.5 ريال"]),
        "mixed": dict(lines=["برنامج Linux يقرأ PDF بسرعة"]),
        "brackets": dict(lines=["قال (نعم) ثم مضى."]),
        "lines": dict(lines=["هذا سطر أول", "وهذا سطر ثان", "وهذا آخر سطر"]),
        "columns": dict(
            lines=["في هذا العمود نبدأ", "ثم نكمل القراءة فيه", "حتى نبلغ آخر سطوره", "وعندها فقط ننتقل"],
            beside=["إلى عمود آخر هنا", "فنقرأ ما كتب فيه", "من أوله إلى آخره", "وتنتهي الصفحة"],
        ),
        "shapes": dict(lines=["ذهب محمد"], stored=shapes),
        "tatweel": dict(lines=["الـــعـــلم نور"]),
        "backwards": dict(lines=["خلال السلام"], stored=backwards),
    }
    for name, options in samples.items():
        write(name, *draw(**options))
    print(len(samples), "files")
