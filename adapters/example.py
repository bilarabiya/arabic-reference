import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "copy/examples"))

from read import read

for line in sys.stdin:
    print(json.dumps(read(json.loads(line)["file"])))
