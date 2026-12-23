import json
import subprocess
import sys

FLAGS = {"forgiving": [], "strict": ["--strict"]}

for line in sys.stdin:
    case = json.loads(line)
    if case["mode"] not in FLAGS:
        print("null")
        continue
    command = ["yusr", "--json", *FLAGS[case["mode"]], "--", case["query"]]
    done = subprocess.run(command, input=case["text"], capture_output=True, text=True)
    if done.returncode > 1:
        raise SystemExit(done.stderr)
    data = case["text"].encode()
    places = [
        [len(data[: match[side]].decode()) for side in ("start", "end")]
        for found in done.stdout.splitlines()
        for match in json.loads(found)["matches"]
    ]
    print(json.dumps(places))
