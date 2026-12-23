import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "examples"))
from order import levels_of, order


def compare(path):
    total, wrong = 0, []
    for line in Path(path).read_text().splitlines():
        if not line or line.startswith("#"):
            continue
        codes, direction, _, levels, wanted = line.split(";")
        text = "".join(chr(int(code, 16)) for code in codes.split())
        base, found = levels_of(text, ("ltr", "rtl", "auto")[int(direction)])
        places, final = order(text, found, base)
        total += 1
        if " ".join("x" if level is None else str(level) for level in final) != levels or " ".join(map(str, places)) != wanted.strip():
            wrong.append(line)
    return total, wrong


if __name__ == "__main__":
    total, wrong = compare(sys.argv[1])
    print(f"{total - len(wrong)} of {total} lines agree with Unicode", *wrong[:5], sep="\n")
    sys.exit(bool(wrong))
