import json
import subprocess
import sys

COMMAND = ["gs", "-q", "-dNOPAUSE", "-dBATCH", "-dSAFER", "-sDEVICE=txtwrite", "-sOutputFile=-"]

for line in sys.stdin:
    run = subprocess.run([*COMMAND, json.loads(line)["file"]], capture_output=True, text=True, check=True)
    print(json.dumps(run.stdout))
