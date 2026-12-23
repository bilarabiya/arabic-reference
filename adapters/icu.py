import ctypes
import glob
import json
import re
import sys
from pathlib import Path

PRIMARY = 0
DONE = -1


class Icu:
    def __init__(self):
        paths = glob.glob("/usr/lib/**/libicui18n.so.*", recursive=True)
        if not paths:
            raise SystemExit("ICU was not found")
        path = sorted(paths, key=len)[0]
        self.version = re.search(r"so\.(\d+)", path).group(1)
        self.release = Path(path).resolve().name.split("so.")[1]
        self.lib = ctypes.CDLL(path)
        self.error = ctypes.c_int(0)
        self.call("ucol_open").restype = ctypes.c_void_p
        self.call("usearch_openFromCollator").restype = ctypes.c_void_p
        self.collator = ctypes.c_void_p(self.call("ucol_open")(b"ar@collation=search", ctypes.byref(self.error)))
        self.call("ucol_setStrength")(self.collator, PRIMARY)

    def call(self, name):
        return getattr(self.lib, f"{name}_{self.version}")

    def find(self, query, text):
        def units(value):
            data = value.encode("utf-16-le")
            return (ctypes.c_uint16 * (len(data) // 2)).from_buffer_copy(data)

        wanted, whole = units(query), units(text)
        error = ctypes.c_int(0)
        search = ctypes.c_void_p(
            self.call("usearch_openFromCollator")(
                wanted, len(wanted), whole, len(whole), self.collator, None, ctypes.byref(error)
            )
        )
        if error.value > 0:
            return []
        found = []
        last = -1
        start = self.call("usearch_first")(search, ctypes.byref(error))
        while start != DONE and error.value <= 0:
            end = start + self.call("usearch_getMatchedLength")(search)
            if end <= start or start <= last:
                break
            last = start
            found.append([len(bytes(whole)[: n * 2].decode("utf-16-le")) for n in (start, end)])
            start = self.call("usearch_next")(search, ctypes.byref(error))
        self.call("usearch_close")(search)
        return found


if __name__ == "__main__":
    icu = Icu()
    for line in sys.stdin:
        case = json.loads(line)
        print(json.dumps(icu.find(case["query"], case["text"]) if case["mode"] == "forgiving" else None))
