import csv
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).parent
SIZE = 20000


def main(imla):
    with open(imla / "words/common.tsv", encoding="utf-8", newline="") as source:
        words = [row["word"] for row in csv.DictReader(source, delimiter="\t", quoting=csv.QUOTE_NONE)][: SIZE * 2]
    command = ["hunspell", "-i", "utf-8", "-d", str(imla / "build/dictionary/ar"), "-l"]
    marked = set(subprocess.run(command, input="\n".join(words), capture_output=True, text=True, check=True).stdout.split())
    good = [word for word in words if word not in marked and len(word) > 1][:SIZE]
    (HERE / "words.txt").write_text("\n".join(sorted(good)) + "\n", encoding="utf-8")
    print(len(good), "words")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
