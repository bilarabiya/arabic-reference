import ctypes
import json
import re
import sys
from ctypes.util import find_library
from functools import cmp_to_key

PRIMARY = 0
DONE = -1
SPACES, SHIFTED = 1, 20
NUMBERS, ON = 7, 17


def units(value):
    data = value.encode("utf-16-le")
    return (ctypes.c_uint16 * (len(data) // 2)).from_buffer_copy(data)


class Icu:
    def __init__(self):
        name = find_library("icui18n")
        if not name:
            raise SystemExit("ICU was not found")
        self.version = re.search(r"so\.(\d+)", name).group(1)
        self.lib = ctypes.CDLL(name)
        numbers = (ctypes.c_uint8 * 4)()
        self.call("u_getVersion")(numbers)
        self.release = f"{numbers[0]}.{numbers[1]}"
        self.error = ctypes.c_int(0)
        self.call("ucol_open").restype = ctypes.c_void_p
        self.call("usearch_openFromCollator").restype = ctypes.c_void_p
        self.collator = ctypes.c_void_p(self.call("ucol_open")(b"ar@collation=search", ctypes.byref(self.error)))
        self.call("ucol_setStrength")(self.collator, PRIMARY)

    def call(self, name):
        return getattr(self.lib, f"{name}_{self.version}")

    def compare(self, language="ar", mode="list", strength=None):
        error = ctypes.c_int(0)
        collator = ctypes.c_void_p(self.call("ucol_open")(language.encode(), ctypes.byref(error)))
        if mode == "names":
            self.call("ucol_setAttribute")(collator, SPACES, SHIFTED, ctypes.byref(error))
        if mode == "value":
            self.call("ucol_setAttribute")(collator, NUMBERS, ON, ctypes.byref(error))
        if strength is not None:
            self.call("ucol_setStrength")(collator, strength)
        if error.value > 0:
            raise SystemExit("ICU could not open the language")

        def between(one, other):
            a, b = units(one), units(other)
            return self.call("ucol_strcoll")(collator, a, len(a), b, len(b))

        return between

    def find(self, query, text):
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
        if "list" in case:
            print(json.dumps(sorted(case["list"], key=cmp_to_key(icu.compare(case["language"], case["mode"])))))
            continue
        print(json.dumps(icu.find(case["query"], case["text"]) if case["mode"] == "forgiving" else None))
