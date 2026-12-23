import json
import subprocess
import sys

for line in sys.stdin:
    case = json.loads(line)
    if case["mode"] != "forgiving":
        print("null")
        continue
    command = ["rg", "--json", "--ignore-case", "--fixed-strings", "--", case["query"]]
    done = subprocess.run(command, input=case["text"], capture_output=True, text=True)
    if done.returncode > 1:
        raise SystemExit(done.stderr)
    data = case["text"].encode()
    places = [
        [len(data[: match[side]].decode()) for side in ("start", "end")]
        for found in map(json.loads, done.stdout.splitlines())
        if found["type"] == "match"
        for match in found["data"]["submatches"]
    ]
    print(json.dumps(places))
