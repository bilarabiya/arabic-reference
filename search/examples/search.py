import unicodedata

SAME = str.maketrans("أإآٱىئیکؤةہ", "ااااييي" + "ك" + "وهه")


def is_mark(char):
    return unicodedata.category(char) in ("Mn", "Cf") or char == "ـ"


def fold(text, strict=False):
    letters, places, start = [], [], 0
    while start < len(text):
        end = start + 1
        while end < len(text) and unicodedata.category(text[end]) == "Mn":
            end += 1
        for char in unicodedata.normalize("NFKC", text[start:end]).casefold():
            if is_mark(char):
                continue
            if char.isdecimal():
                char = str(unicodedata.decimal(char))
            letters.append(char if strict else char.translate(SAME))
            places.append((start, end))
        start = end
    return "".join(letters), places


def find(query, text, strict=False):
    wanted, _ = fold(query, strict)
    if not wanted:
        letters, places = text, [(i, i + 1) for i in range(len(text))]
        wanted = query
    else:
        letters, places = fold(text, strict)
    found, at = [], letters.find(wanted) if wanted else -1
    while at >= 0:
        last = at + len(wanted) - 1
        found.append([places[at][0], places[last][1]])
        at = letters.find(wanted, last + 1)
    return found
