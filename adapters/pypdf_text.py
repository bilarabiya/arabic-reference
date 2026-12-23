import json
import sys

from pypdf import PdfReader

for line in sys.stdin:
    file = json.loads(line)["file"]
    print(json.dumps(PdfReader(file).pages[0].extract_text()))
