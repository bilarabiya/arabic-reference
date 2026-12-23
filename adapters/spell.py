import functools
import json
import re
import subprocess
import sys
import tempfile
import time
from pathlib import Path


EGYPT = 0x0C01


def hunspell(dictionary, lines):
    command = ["hunspell", "-i", "utf-8", "-d", dictionary, "-a"]
    done = subprocess.run(command, input="\n".join(lines) + "\n", capture_output=True, text=True, check=True)
    found = []
    for line in done.stdout.splitlines()[1:]:
        if line[:1] == "&":
            head, _, listed = line.partition(": ")
            found.append((head.split()[1], listed.split(", ")))
        elif line[:1] == "#":
            found.append((line.split()[1], []))
    return found


def from_hunspell(dictionary):
    def answer(mode, word, add):
        found = hunspell(dictionary, ([f"*{add}"] if add else []) + [f"^{word}"])
        if mode == "suggest":
            return found[0][1] if found else []
        return [marked for marked, _ in found]

    return answer


def example(dictionary):
    sys.path.insert(0, str(Path(__file__).parent.parent / "spell/examples"))
    import spelling

    @functools.cache
    def known(word):
        return not hunspell(dictionary, [f"^{word}"])

    def answer(mode, word, add):
        if mode == "suggest":
            return spelling.suggest(word, known)
        return spelling.mistakes(word, spelling.learned(known, [add]) if add else known)

    return answer


EDITOR = """set encoding=utf-8 noarabicshape spelllang=ar spell
let answers = []
for line in readfile('questions')
  let q = json_decode(line)
  if q.mode ==# 'suggest'
    call add(answers, spellbadword(q.word)[0] ==# '' ? [] : spellsuggest(q.word, 5))
    continue
  endif
  if has_key(q, 'add')
    silent execute 'spellgood!' q.add
  endif
  let [left, bad] = [q.word, []]
  while 1
    let word = spellbadword(left)[0]
    if word ==# ''
      break
    endif
    let start = stridx(left, word)
    let end = byteidx(left, charidx(left, start + strlen(word) - 1) + 1)
    call add(bad, strpart(left, start, end - start))
    let left = strpart(left, end)
  endwhile
  call add(answers, bad)
  if has_key(q, 'add')
    silent execute 'spellundo!' q.add
  endif
endfor
call writefile(map(answers, 'join(v:val, "\t")'), 'answers')
qall!
"""


def editor(program, words, lines):
    with tempfile.TemporaryDirectory() as folder:
        room = Path(folder)
        (room / "spell").mkdir()
        (room / "spell/ar.utf-8.spl").write_bytes(Path(words).read_bytes())
        (room / "questions").write_text("".join(lines), encoding="utf-8")
        (room / "ask.vim").write_text(EDITOR, encoding="utf-8")
        start = [program, *(["-N"] if program == "vim" else []), "-u", "NONE", "-i", "NONE", "-es", "--cmd", f"set runtimepath^={room}"]
        subprocess.run([*start, "-S", "ask.vim"], cwd=room, stdin=subprocess.DEVNULL, capture_output=True, timeout=50)
        for line in (room / "answers").read_text(encoding="utf-8", errors="replace").splitlines():
            print(json.dumps(line.split("\t") if line else []))


def libreoffice():
    import uno
    from com.sun.star.lang import Locale
    from com.sun.star.linguistic2.DictionaryType import POSITIVE

    folder = tempfile.mkdtemp()
    address = "pipe,name=spelling"
    office = subprocess.Popen(["soffice", f"-env:UserInstallation=file://{folder}", "--headless", "--norestore", f"--accept={address};urp;"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    here = uno.getComponentContext()
    finder = here.ServiceManager.createInstanceWithContext("com.sun.star.bridge.UnoUrlResolver", here)
    for _ in range(80):
        try:
            context = finder.resolve(f"uno:{address};urp;StarOffice.ComponentContext")
            break
        except Exception:
            time.sleep(0.25)
    make = lambda name: context.ServiceManager.createInstanceWithContext(f"com.sun.star.{name}", context)
    arabic = Locale("ar", "EG", "")
    speller = make("linguistic2.LinguServiceManager").getSpellChecker()
    call = lambda name, word: getattr(speller, name)(word, EGYPT, ())
    breaks = make("i18n.BreakIterator")
    listed = make("linguistic2.DictionaryList")

    book = listed.createDictionary("added", arabic, POSITIVE, "")
    listed.addDictionary(book)
    book.setActive(True)

    def parts(text):
        at = 0
        while at < len(text):
            place = breaks.getWordBoundary(text, at, arabic, 2, True)
            if place.startPos >= at and re.search("[\u0620-\u06ff\ufb50-\ufefc]", text[place.startPos : place.endPos]):
                yield text[place.startPos : place.endPos]
            at = max(place.endPos, at + 1)

    def answer(mode, word, add):
        if mode == "suggest":
            found = call("spell", word)
            return list(found.getAlternatives()) if found else []
        if add:
            book.add(add, False, "")
        bad = [part for part in parts(word) if not call("isValid", part)]
        if add:
            book.remove(add)
        return bad

    if not speller.hasLocale(arabic):
        raise SystemExit("LibreOffice has no Arabic dictionary")
    return answer, office


if __name__ == "__main__":
    kind, *rest = sys.argv[1:]
    if kind in ("vim", "nvim"):
        editor(kind, rest[0], sys.stdin.readlines())
        sys.exit()
    office = None
    if kind == "libreoffice":
        reply, office = libreoffice()
    else:
        reply = {"hunspell": from_hunspell, "example": example}[kind](rest[0])
    for line in sys.stdin:
        asked = json.loads(line)
        print(json.dumps(reply(asked["mode"], asked["word"], asked.get("add"))), flush=True)
    if office:
        office.kill()
