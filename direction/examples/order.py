import json
import sys
import unicodedata
from bisect import bisect
from pathlib import Path

DATA = json.loads((Path(__file__).parent.parent / "bidi.json").read_text())
STARTS = [start for start, _ in DATA["classes"]]
CLOSING = {close: opening for opening, close in DATA["brackets"].items()}
ISOLATES = ("LRI", "RLI", "FSI")
REMOVED = ("LRE", "RLE", "LRO", "RLO", "PDF", "BN")
NEUTRAL = ("B", "S", "WS", "ON", "PDI", *ISOLATES)
DEEPEST = 125


def kind(char):
    return DATA["classes"][bisect(STARTS, ord(char)) - 1][1]


def partners(kinds):
    found, waiting = {}, []
    for i, k in enumerate(kinds):
        if k in ISOLATES:
            waiting.append(i)
        elif k == "PDI" and waiting:
            found[waiting.pop()] = i
    return found


def first_strong(kinds, found, start, end):
    i = start
    while i < end:
        if kinds[i] in ("L", "R", "AL"):
            return int(kinds[i] != "L")
        i = found.get(i, end) if kinds[i] in ISOLATES else i + 1
    return None


def explicit(kinds, found, base):
    levels, kinds = [base] * len(kinds), list(kinds)
    stack, lost_isolates, lost_embeddings, open_isolates = [(base, None, False)], 0, 0, 0
    original = tuple(kinds)
    for i, k in enumerate(original):
        level, forced, _ = stack[-1]
        if k in ("LRE", "RLE", "LRO", "RLO", *ISOLATES):
            isolate = k in ISOLATES
            if isolate:
                levels[i] = level
                kinds[i] = forced or k
            if k == "FSI":
                k = "RLI" if first_strong(original, found, i + 1, found.get(i, len(kinds))) else "LRI"
            deeper = level + 1 + (level % 2 == (k[0] == "R"))
            if deeper <= DEEPEST and not lost_isolates and not lost_embeddings:
                open_isolates += isolate
                stack.append((deeper, {"LRO": "L", "RLO": "R"}.get(k), isolate))
            elif isolate:
                lost_isolates += 1
            elif not lost_isolates:
                lost_embeddings += 1
        elif k == "PDI":
            if lost_isolates:
                lost_isolates -= 1
            elif open_isolates:
                lost_embeddings = 0
                while not stack[-1][2]:
                    stack.pop()
                stack.pop()
                open_isolates -= 1
            levels[i], forced, _ = stack[-1]
            kinds[i] = forced or k
        elif k == "PDF":
            if lost_isolates:
                pass
            elif lost_embeddings:
                lost_embeddings -= 1
            elif not stack[-1][2] and len(stack) > 1:
                stack.pop()
        elif k == "B":
            levels[i] = base
        elif k != "BN":
            levels[i] = level
            kinds[i] = forced or k
    return levels, kinds


def sequences(kinds, levels, found, base):
    kept = [i for i, k in enumerate(kinds) if k not in REMOVED]
    runs = []
    for i in kept:
        if runs and levels[runs[-1][-1]] == levels[i]:
            runs[-1].append(i)
        else:
            runs.append([i])
    starts = {run[0]: run for run in runs}
    closing = set(found.values())
    place = {i: at for at, i in enumerate(kept)}
    for run in runs:
        if run[0] in closing:
            continue
        joined = list(run)
        while joined[-1] in found:
            joined += starts[found[joined[-1]]]
        level = levels[joined[0]]
        at, end = place[joined[0]], place[joined[-1]]
        before = levels[kept[at - 1]] if at else base
        after = levels[kept[end + 1]] if end + 1 < len(kept) and joined[-1] not in found and kinds[joined[-1]] not in ISOLATES else base
        yield joined, level, "LR"[max(level, before) % 2], "LR"[max(level, after) % 2]


def numbers(ks, start):
    strong, before = start, start
    for i, k in enumerate(ks):
        if k == "NSM":
            ks[i] = "ON" if before in (*ISOLATES, "PDI") else before
        before = ks[i]
    for i, k in enumerate(ks):
        if k in ("L", "R", "AL"):
            strong = k
        elif k == "EN" and strong == "AL":
            ks[i] = "AN"
    ks[:] = ["R" if k == "AL" else k for k in ks]
    for i in range(1, len(ks) - 1):
        a, k, b = ks[i - 1 : i + 2]
        if a == b and (k == "CS" and a in ("EN", "AN") or k == "ES" and a == "EN"):
            ks[i] = a
    i = 0
    while i < len(ks):
        end = i
        while end < len(ks) and ks[end] == "ET":
            end += 1
        if end > i and ((i and ks[i - 1] == "EN") or (end < len(ks) and ks[end] == "EN")):
            ks[i:end] = ["EN"] * (end - i)
        i = max(end, i + 1)
    ks[:] = ["ON" if k in ("ES", "ET", "CS") else k for k in ks]
    strong = start
    for i, k in enumerate(ks):
        if k in ("L", "R"):
            strong = k
        elif k == "EN" and strong == "L":
            ks[i] = "L"


def side(k):
    return {"L": "L", "R": "R", "EN": "R", "AN": "R"}.get(k)


def brackets(chars, ks, marks, start, around):
    pairs, waiting = [], []
    for i, char in enumerate(chars):
        if ks[i] != "ON":
            continue
        char = unicodedata.normalize("NFC", char)
        if char in DATA["brackets"]:
            if len(waiting) == 63:
                break
            waiting.append((unicodedata.normalize("NFC", DATA["brackets"][char]), i))
        elif char in CLOSING:
            for at in range(len(waiting) - 1, -1, -1):
                if waiting[at][0] == char:
                    pairs.append((waiting[at][1], i))
                    del waiting[at:]
                    break
    for opening, close in sorted(pairs):
        inside = {side(k) for k in ks[opening + 1 : close]}
        if around in inside:
            chosen = around
        elif inside & {"L", "R"}:
            before = next((side(k) for k in reversed(ks[:opening]) if side(k)), start)
            chosen = before if before != around else around
        else:
            continue
        for i in (opening, close):
            ks[i] = chosen
            while i + 1 < len(ks) and marks[i + 1]:
                i += 1
                ks[i] = chosen


def neutrals(ks, start, end, around):
    i = 0
    while i < len(ks):
        stop = i
        while stop < len(ks) and ks[stop] in NEUTRAL:
            stop += 1
        if stop > i:
            before = side(ks[i - 1]) if i else start
            after = side(ks[stop]) if stop < len(ks) else end
            ks[i:stop] = [before if before == after else around] * (stop - i)
        i = max(stop, i + 1)


def levels_of(text, direction="auto"):
    original = [kind(char) for char in text]
    found = partners(original)
    base = {"ltr": 0, "rtl": 1}.get(direction)
    if base is None:
        base = first_strong(original, found, 0, len(text)) or 0
    levels, kinds = explicit(original, found, base)
    for places, level, start, end in list(sequences(original, levels, found, base)):
        ks = [kinds[i] for i in places]
        marks = [original[i] == "NSM" for i in places]
        around = "LR"[level % 2]
        numbers(ks, start)
        brackets([text[i] for i in places], ks, marks, start, around)
        neutrals(ks, start, end, around)
        for i, k in zip(places, ks):
            levels[i] = level + ((k != "R") if level % 2 else {"L": 0, "R": 1}.get(k, 2))
    return base, [None if k in REMOVED else level for k, level in zip(original, levels)]


def order(text, levels, base):
    kinds = [kind(char) for char in text]
    levels = list(levels)
    trailing = True
    for i in range(len(text) - 1, -1, -1):
        if kinds[i] in ("B", "S"):
            levels[i], trailing = base, True
        elif kinds[i] in ("WS", "PDI", *ISOLATES) and trailing:
            levels[i] = base
        elif levels[i] is not None:
            trailing = False
    places = [i for i, level in enumerate(levels) if level is not None]
    for limit in range(max((levels[i] for i in places), default=0), 0, -1):
        i = 0
        while i < len(places):
            end = i
            while end < len(places) and levels[places[end]] >= limit:
                end += 1
            places[i:end] = places[i:end][::-1]
            i = max(end, i + 1)
    return places, levels


def lines(text, direction="auto", cuts=()):
    for paragraph in text.split("\n"):
        base, levels = levels_of(paragraph, direction)
        edges = [0, *cuts, len(paragraph)]
        for start, end in zip(edges, edges[1:]):
            line = paragraph[start:end]
            places, final = order(line, levels[start:end], base)
            yield "".join(DATA["mirrors"].get(line[i], line[i]) if final[i] % 2 else line[i] for i in places)


if __name__ == "__main__":
    for line in lines(sys.argv[1], *sys.argv[2:3]):
        print("\u202d" + line + "\u202c")
