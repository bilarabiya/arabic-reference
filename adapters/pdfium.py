import json
import sys

import pypdfium2

for line in sys.stdin:
    file = json.loads(line)["file"]
    print(json.dumps(pypdfium2.PdfDocument(file)[0].get_textpage().get_text_range()))
