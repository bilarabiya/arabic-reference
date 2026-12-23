import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "search/examples"))
from search import find

for line in sys.stdin:
    case = json.loads(line)
    known = case["mode"] in ("forgiving", "strict")
    print(json.dumps(find(case["query"], case["text"], case["mode"] == "strict") if known else None))
