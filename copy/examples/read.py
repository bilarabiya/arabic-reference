import re
import sys
import unicodedata

from pypdf import PdfReader
from pypdf.generic import ContentStream

ALEF_THEN_LAM = re.compile("^([اأإآ])ل$")
ARABIC = re.compile("[\u0600-\u065f\u066e-\u06ef\u06fa-\u08ff\ufb50-\ufdff\ufe70-\ufefc]")
SAME = (1, 0, 0, 1, 0, 0)


def times(a, b):
    return (
        a[0] * b[0] + a[1] * b[2],
        a[0] * b[1] + a[1] * b[3],
        a[2] * b[0] + a[3] * b[2],
        a[2] * b[1] + a[3] * b[3],
        a[4] * b[0] + a[5] * b[2] + b[4],
        a[4] * b[1] + a[5] * b[3] + b[5],
    )


class Font:
    def __init__(self, font):
        self.wide = font.get("/Subtype") == "/Type0"
        self.letters = {}
        self.widths = {}
        self.usual = 0.5
        if "/ToUnicode" in font:
            self.read_letters(font["/ToUnicode"].get_data().decode("latin1"))
        if self.wide:
            child = font["/DescendantFonts"][0].get_object()
            self.usual = float(child.get("/DW", 1000)) / 1000
            parts = [part.get_object() for part in child.get("/W", [])]
            while parts:
                first, second = int(parts.pop(0)), parts.pop(0)
                if isinstance(second, list):
                    self.widths.update({first + i: float(w) / 1000 for i, w in enumerate(second)})
                else:
                    self.widths.update(dict.fromkeys(range(first, int(second) + 1), float(parts.pop(0)) / 1000))
        else:
            scale = float(font["/FontMatrix"][0]) if "/FontMatrix" in font else 0.001
            first = int(font.get("/FirstChar", 0))
            self.widths = {first + i: float(w.get_object()) * scale for i, w in enumerate(font.get("/Widths", []))}

    def read_letters(self, cmap):
        text = lambda code: bytes.fromhex(code).decode("utf-16-be", "replace")
        for block in re.findall(r"beginbfchar(.*?)endbfchar", cmap, re.S):
            for code, letters in re.findall(r"<([\da-fA-F]+)>\s*<([\da-fA-F]*)>", block):
                self.letters[int(code, 16)] = text(letters)
        for block in re.findall(r"beginbfrange(.*?)endbfrange", cmap, re.S):
            for first, last, one, many in re.findall(
                r"<([\da-fA-F]+)>\s*<([\da-fA-F]+)>\s*(?:<([\da-fA-F]+)>|\[(.*?)\])", block, re.S
            ):
                each = re.findall(r"<([\da-fA-F]*)>", many)
                for i in range(int(last, 16) - int(first, 16) + 1):
                    letters = text(each[i]) if each else text(one)
                    self.letters[int(first, 16) + i] = letters if each else letters[:-1] + chr(ord(letters[-1]) + i)

    def codes(self, data):
        return [data[i] << 8 | data[i + 1] for i in range(0, len(data) - 1, 2)] if self.wide else list(data)


def raw(value):
    return value if isinstance(value, bytes) else value.original_bytes


def pieces(page):
    fonts = {}
    found = []
    matrix, saved = SAME, []
    line = at = SAME
    font, size, leading, letter_space, word_space, stretch = None, 1, 0, 0, 0, 1
    marked = []

    def show(data):
        nonlocal at
        for code in font.codes(data):
            wide = font.widths.get(code, font.usual) * size
            place = times(at, matrix)
            right = times((1, 0, 0, 1, wide * stretch, 0), place)
            piece = {"text": font.letters.get(code), "left": place[4], "right": right[4], "y": place[5]}
            piece["size"] = abs(size * place[3])
            holder = next((mark for mark in marked if mark is not None), None)
            if holder is None:
                found.append(piece)
            elif holder["left"] is None:
                holder.update(piece, text=holder["text"])
                found.append(holder)
            else:
                if piece["right"] - piece["left"] > holder["right"] - holder["left"]:
                    holder["y"] = piece["y"]
                holder["left"] = min(holder["left"], piece["left"])
                holder["right"] = max(holder["right"], piece["right"])
            step = wide + letter_space + (word_space if code == 32 and not font.wide else 0)
            at = times((1, 0, 0, 1, step * stretch, 0), at)

    for values, name in ContentStream(page.get_contents(), page.pdf).operations:
        name = name.decode()
        if name == "q":
            saved.append(matrix)
        elif name == "Q" and saved:
            matrix = saved.pop()
        elif name == "cm":
            matrix = times(tuple(map(float, values)), matrix)
        elif name == "BT":
            line = at = SAME
        elif name == "Tf":
            if values[0] not in fonts:
                fonts[values[0]] = Font(page["/Resources"]["/Font"][values[0]])
            font, size = fonts[values[0]], float(values[1])
        elif name == "Tm":
            line = at = tuple(map(float, values))
        elif name in ("Td", "TD", "T*"):
            x, y = (0, -leading) if name == "T*" else map(float, values)
            leading = -y if name == "TD" else leading
            line = at = times((1, 0, 0, 1, x, y), line)
        elif name == "TL":
            leading = float(values[0])
        elif name == "Tc":
            letter_space = float(values[0])
        elif name == "Tw":
            word_space = float(values[0])
        elif name == "Tz":
            stretch = float(values[0]) / 100
        elif name == "Tj":
            show(raw(values[0]))
        elif name == "TJ":
            for value in values[0]:
                if isinstance(value, (int, float)):
                    at = times((1, 0, 0, 1, -float(value) / 1000 * size * stretch, 0), at)
                else:
                    show(raw(value))
        elif name in ("BDC", "BMC"):
            actual = values[1].get("/ActualText") if name == "BDC" and isinstance(values[1], dict) else None
            marked.append(None if actual is None else {"text": str(actual), "left": None})
        elif name == "EMC" and marked:
            marked.pop()
    return found


def is_mark(piece):
    return bool(piece["text"]) and all(unicodedata.combining(char) for char in piece["text"])


def joined(row):
    letters = [piece for piece in row if not is_mark(piece)]
    for i, piece in enumerate(row):
        if not is_mark(piece):
            continue
        before = next((p for p in reversed(row[:i]) if not is_mark(p)), None)
        after = next((p for p in row[i:] if not is_mark(p)), None)
        leftward = before and (not after or before["left"] > after["left"])
        owner = before if leftward else after
        if owner is None:
            return row
        owner["marks"] = owner.get("marks", "") + piece["text"]
    for piece in letters:
        piece["text"] = (piece["text"] or "") + piece.pop("marks", "")
    return sorted(letters, key=lambda piece: piece["left"] + piece["right"], reverse=True)


def lines(found):
    rows = []
    for piece in found:
        row = next((row for row in rows if abs(row[0]["y"] - piece["y"]) < piece["size"] / 2), None)
        if row is None:
            rows.append([piece])
        else:
            row.append(piece)
    rows.sort(key=lambda row: -row[0]["y"])
    parts = []
    for row in rows:
        row = joined(row)
        parts.append([row[0]])
        for before, piece in zip(row, row[1:]):
            if before["left"] - piece["right"] > piece["size"]:
                parts.append([])
            elif before["left"] - piece["right"] > piece["size"] * 0.15 and " " not in (before["text"], piece["text"]):
                parts[-1].append({**piece, "text": " "})
            parts[-1].append(piece)
    columns = []
    for part in parts:
        left, right = min(p["left"] for p in part), max(p["right"] for p in part)
        column = next((c for c in columns if left < c["right"] and right > c["left"]), None)
        if column is None:
            columns.append({"left": left, "right": right, "parts": [part]})
        else:
            column["left"], column["right"] = min(left, column["left"]), max(right, column["right"])
            column["parts"].append(part)
    columns.sort(key=lambda column: -column["right"])
    return [part for column in columns for part in column["parts"]]


def readable(part):
    letters = []
    for piece in part:
        text = unicodedata.normalize("NFKC", (piece["text"] or "").replace("\0", ""))
        letters.append(ALEF_THEN_LAM.sub(r"ل\1", text))
    out, run = [], []
    for i, text in enumerate(letters):
        latin = bool(re.search(r"[^\W_]", text)) and not ARABIC.search(text)
        inside = run and i + 1 < len(letters) and re.fullmatch(r"[.,:/\-]", text) and re.match(r"[^\W_]", letters[i + 1])
        if latin or (inside and not ARABIC.search(letters[i + 1])):
            run.insert(0, text)
            continue
        out += [*run, text]
        run = []
    return re.sub(" +", " ", "".join(out + run).replace("ـ", "")).strip()


def read(path):
    return "\n".join(filter(None, (readable(part) for page in PdfReader(path).pages for part in lines(pieces(page)))))


if __name__ == "__main__":
    print(read(sys.argv[1]))
