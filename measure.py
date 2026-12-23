import json
import os
import re
import sqlite3
import subprocess
import sys
from datetime import date

from adapters.icu import Icu
from build import HERE
from check import run

PYTHON = sys.executable
CHROMIUM = os.environ.get("CHROMIUM", "/usr/bin/chromium")


def version(*command):
    out = subprocess.run(command, capture_output=True, text=True, check=True).stdout
    return re.search(r"\d+(\.\d+)*", out)[0]


def programs(extension):
    yield "ICU", Icu().release, {"ar": "مكتبة يونيكود، ببيانات البحث العربية", "en": "Unicode's own library, with its Arabic search data at primary strength"}, [PYTHON, "adapters/icu.py"], False
    yield "Chromium", version(CHROMIUM, "--version"), {"ar": "البحث في الصفحة، window.find", "en": "find in page, through window.find"}, ["node", "adapters/chromium.mjs"], False
    yield "yusr", version("yusr", "--version"), {"ar": "أمر الطرفية", "en": "the terminal command"}, [PYTHON, "adapters/yusr.py"], False
    sqlite = sqlite3.sqlite_version
    yield "SQLite", sqlite, {"ar": "بحث FTS5 وحده، unicode61 remove_diacritics 2", "en": "FTS5 alone, unicode61 remove_diacritics 2"}, [PYTHON, "adapters/sqlite.py"], True
    if extension:
        yield "SQLite + yusr", sqlite, {"ar": "بحث FTS5 مع إضافة يسر", "en": "FTS5 with the yusr extension"}, [PYTHON, "adapters/sqlite.py", extension], True
    yield "ripgrep", version("rg", "--version"), {"ar": "بلا تفريق بين الحروف اللاتينية الكبيرة والصغيرة", "en": "ignoring upper and lower case"}, [PYTHON, "adapters/ripgrep.py"], False


def summary(rules, results):
    outcome = {}
    for name in rules:
        mine = [r["outcome"] for r in results if r["case"]["rule"] == name and r["outcome"] != "skipped"]
        if mine:
            good = sum(o != "failed" for o in mine)
            outcome[name] = "passed" if good == len(mine) else "partly" if good else "failed"
    return outcome


if __name__ == "__main__":
    extension = sys.argv[1] if len(sys.argv) > 1 else None
    found = []
    for name, number, about, command, whole in programs(extension):
        rules, results = run("search", command, whole=whole)
        found.append({"program": name, "version": number, "about": about, "whole": whole, "date": date.today().isoformat(), "rules": summary(rules, results)})
        print(name, number, found[-1]["rules"])
    (HERE / "search/results.json").write_text(json.dumps(found, ensure_ascii=False, indent=2) + "\n")
