import json
import subprocess
import sys

for line in sys.stdin:
    run = subprocess.run(["pdftotext", "-enc", "UTF-8", json.loads(line)["file"], "-"], capture_output=True, text=True, check=True)
    print(json.dumps(run.stdout.replace("\f", "")))
