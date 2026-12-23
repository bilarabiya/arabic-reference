import json
import sqlite3
import sys

extension = sys.argv[1] if len(sys.argv) > 1 else None
START, END = "\x02", "\x03"
TOKENIZERS = {"forgiving": "unicode61 remove_diacritics 2"}

base = sqlite3.connect(":memory:")
if extension:
    base.enable_load_extension(True)
    base.load_extension(extension)
    TOKENIZERS = {"forgiving": "yusr", "words": "yusr", "strict": "yusr strict"}
for mode, tokenizer in TOKENIZERS.items():
    base.execute(f"CREATE VIRTUAL TABLE {mode} USING fts5(body, tokenize = '{tokenizer}')")

for line in sys.stdin:
    case = json.loads(line)
    mode = case["mode"]
    if mode not in TOKENIZERS:
        print("null")
        continue
    base.execute(f"DELETE FROM {mode}")
    base.execute(f"INSERT INTO {mode} VALUES (?)", (case["text"],))
    words = '"' + case["query"].replace('"', '""') + '"'
    found = base.execute(
        f"SELECT highlight({mode}, 0, ?, ?) FROM {mode} WHERE {mode} MATCH ?", (START, END, words)
    ).fetchone()
    places, at = [], 0
    for char in found[0] if found else "":
        if char == START:
            places.append([at])
        elif char == END:
            places[-1].append(at)
        else:
            at += 1
    print(json.dumps(places))
