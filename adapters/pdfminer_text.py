import json
import sys

from pdfminer.high_level import extract_text

for line in sys.stdin:
    file = json.loads(line)["file"]
    print(json.dumps(extract_text(file)))
