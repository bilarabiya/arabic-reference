import json
import sys

import pymupdf

for line in sys.stdin:
    file = json.loads(line)["file"]
    print(json.dumps(pymupdf.open(file)[0].get_text()))
