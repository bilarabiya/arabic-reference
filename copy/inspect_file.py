import json
import re
import sys
import unicodedata
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "examples"))

from pypdf import PdfReader
from read import ALEF_THEN_LAM, pieces

RULES = ["copy-source-letters", "copy-source-order", "copy-source-spaces", "copy-source-pieces"]
UNKNOWN = re.compile("[\0\ufffd\ue000-\uf8ff]")


def inspect(path, wanted):
    found = [piece for page in PdfReader(path).pages for piece in pieces(page)]
    texts = [unicodedata.normalize("NFKC", piece["text"] or "\0") for piece in found]
    letters = lambda text: Counter(c for c in unicodedata.normalize("NFKC", text) if not c.isspace())
    missing = letters(wanted) - letters("".join(texts))
    extra = letters(UNKNOWN.sub("", "".join(texts))) - letters(wanted)
    spaces = "".join(texts).count(" ")
    need = sum(len(line.split()) - 1 for line in wanted.splitlines())
    return {
        "copy-source-letters": not missing,
        "copy-source-order": not any(ALEF_THEN_LAM.match(text) for text in texts),
        "copy-source-spaces": spaces >= need,
        "copy-source-pieces": not any(UNKNOWN.search(text) for text in texts) and not extra,
        "details": {"missing": "".join(missing.elements()), "extra": "".join(extra.elements()), "spaces": [spaces, need]},
    }


if __name__ == "__main__":
    wanted = Path(sys.argv[1]).read_text()
    for path in sys.argv[2:]:
        print(Path(path).name, json.dumps(inspect(path, wanted), ensure_ascii=False))
