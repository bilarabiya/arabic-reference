import json
import os
import re
import sqlite3
import subprocess
import sys
import unicodedata
from datetime import date
from importlib.metadata import version as package

from adapters.icu import Icu
from build import HERE
from check import HIDDEN, ask, run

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


def readers(patched):
    from pymupdf import mupdf_version
    from pypdfium2 import PDFIUM_INFO

    yield "Example", "1", {"ar": "القارئ القصير الذي كتبناه لهذا المرجع", "en": "the short reader written for this reference"}, [PYTHON, "adapters/example.py"]
    poppler = subprocess.run(["pdftotext", "-v"], capture_output=True, text=True).stderr.split()[2]
    yield "Poppler", poppler, {"ar": "أمر pdftotext، وعليها يعتمد Evince و Okular", "en": "the pdftotext command; Evince and Okular build on it"}, [PYTHON, "adapters/poppler.py"]
    if patched:
        command = ["env", f"LD_LIBRARY_PATH={patched}", PYTHON, "adapters/poppler.py"]
        yield "poppler-arabic", poppler, {"ar": "نسخة Poppler التي أصلحناها", "en": "Poppler with our fixes"}, command
    yield "MuPDF", mupdf_version, {"ar": "من بايثون، بمكتبة PyMuPDF وإعدادها المعتاد", "en": "from Python through PyMuPDF, with its usual settings"}, [PYTHON, "adapters/mupdf.py"]
    yield "PDFium", str(PDFIUM_INFO).split("@")[0], {"ar": "قارئ Chrome و Chromium، من بايثون بمكتبة pypdfium2", "en": "the reader in Chrome and Chromium, from Python through pypdfium2"}, [PYTHON, "adapters/pdfium.py"]
    pdfjs = json.loads((HERE / "node_modules/pdfjs-dist/package.json").read_text())["version"]
    yield "PDF.js", pdfjs, {"ar": "قارئ Firefox، بنصه كما تخرجه المكتبة", "en": "the reader in Firefox, with the text as the library gives it"}, ["node", "adapters/pdfjs.mjs"]
    yield "Ghostscript", version("gs", "--version"), {"ar": "مخرج النص txtwrite", "en": "its txtwrite text output"}, [PYTHON, "adapters/ghostscript.py"]
    yield "pypdf", package("pypdf"), {"ar": "مكتبة بايثون، بإعدادها المعتاد", "en": "a Python library, with its usual settings"}, [PYTHON, "adapters/pypdf_text.py"]
    yield "pdfminer", package("pdfminer.six"), {"ar": "مكتبة pdfminer.six لبايثون، بإعدادها المعتاد", "en": "the pdfminer.six Python library, with its usual settings"}, [PYTHON, "adapters/pdfminer_text.py"]


def makers():
    cairo = version("pkg-config", "--modversion", "cairo")
    yield "Chromium", version(CHROMIUM, "--version"), {"ar": "حفظ الصفحة ملف PDF", "en": "saving a page as PDF"}, "chromium"
    yield "Cairo", cairo, {"ar": "مع Pango، بأمر pango-view", "en": "with Pango, through pango-view"}, "cairo"
    yield "WeasyPrint", package("weasyprint"), {"ar": "من صفحة HTML", "en": "from an HTML page"}, "weasyprint"
    yield "Typst", version(os.environ.get("TYPST", "typst"), "--version"), {"ar": "بلغته وإعداده المعتاد", "en": "from its own language, with its usual settings"}, "typst"
    yield "fpdf2", package("fpdf2"), {"ar": "مكتبة بايثون، مع تشكيل النص", "en": "a Python library, with text shaping on"}, "fpdf2"


def copying(patched):
    sys.path.insert(0, str(HERE / "copy"))
    from inspect_file import RULES, inspect

    samples = HERE / "copy/samples"
    wanted = (samples / "lines.txt").read_text()
    clean = lambda text: [" ".join(line.split()) for line in unicodedata.normalize("NFC", HIDDEN.sub("", text)).splitlines()]
    sound = []
    for name, number, about, file in makers():
        seen = [inspect(samples / "made" / font / f"{file}.pdf", wanted) for font in ("whole", "pieces")]
        for font, result in zip(("whole", "pieces"), seen):
            if all(result[rule] for rule in RULES if rule != "copy-source-spaces"):
                sound.append(samples / "made" / font / f"{file}.pdf")
        rules = {rule: "passed" if all(r[rule] for r in seen) else "partly" if any(r[rule] for r in seen) else "failed" for rule in RULES}
        yield {"kind": "make", "program": name, "version": number, "about": about, "date": date.today().isoformat(), "rules": rules}
    lines = [line for line in clean(wanted) if line]
    for name, number, about, command in readers(patched):
        rules, results = run("copy", command)
        texts = [clean(answer) for answer in ask(command, [{"file": str(path)} for path in sound])]
        right = sum(line in text for text in texts for line in lines)
        yield {"kind": "example" if name == "Example" else "read", "program": name, "version": number, "about": about, "date": date.today().isoformat(), "rules": summary(rules, results), "lines": [right, len(sound) * len(lines)]}


def painters():
    from PIL import features

    def about(ar, en):
        return {"ar": ar, "en": en}

    page, picture, python = "page", "picture", "python"
    yield "chromium", page, "Chromium", version(CHROMIUM, "--version"), about("صفحة HTML", "an HTML page")
    yield "firefox", page, "Firefox", version(os.environ.get("FIREFOX", "firefox"), "--version"), about("صفحة HTML", "an HTML page")
    yield "pango", page, "Pango", version("pkg-config", "--modversion", "pango"), about("أمر pango-view، وعليها تعتمد برامج GNOME", "the pango-view command; GNOME programs build on it")
    yield "librsvg", page, "librsvg", version("rsvg-convert", "--version"), about("ملف SVG", "an SVG file")
    yield "weasyprint", page, "WeasyPrint", package("weasyprint"), about("صفحة HTML إلى PDF", "an HTML page to PDF")
    yield "typst", page, "Typst", version(os.environ.get("TYPST", "typst"), "--version"), about("بلغته وإعداده المعتاد", "from its own language, with its usual settings")
    yield "fpdf2", page, "fpdf2", package("fpdf2"), about("مكتبة بايثون، مع تشكيل النص", "a Python library, with text shaping on")
    ffmpeg = version("ffmpeg", "-version")
    yield "imagemagick", picture, "ImageMagick", version("magick", "-version"), about("الأمر annotate", "the annotate command")
    yield "pillow", python, "Pillow", package("pillow"), about("مكتبة بايثون بمحركها البسيط، وهو ما تستعمله إن لم تجد Raqm", "a Python library with its basic engine, which it uses when Raqm is missing")
    yield "raqm", python, "Pillow + Raqm", features.version("raqm"), about("المكتبة نفسها مع Raqm", "the same library with Raqm")
    yield "reshaped", python, "arabic-reshaper", package("arabic-reshaper"), about("حل شائع لبايثون مع python-bidi، بإعداده المعتاد", "a common Python workaround, used with python-bidi, with its usual settings")
    yield "matplotlib", python, "Matplotlib", package("matplotlib"), about("مكتبة الرسوم البيانية لبايثون", "Python's plotting library")
    yield "pygame", python, "pygame", package("pygame-ce"), about("نسخة pygame-ce، بعد ضبط الاتجاه والكتابة", "pygame-ce, after setting the direction and script")
    yield "libass", picture, "libass", ffmpeg, about("ترجمة الأفلام، من FFmpeg وبإصداره", "film subtitles, through FFmpeg, whose version is given")
    yield "drawtext", picture, "FFmpeg", ffmpeg, about("مرشح drawtext", "the drawtext filter")


def joining(_):
    from concurrent.futures import ThreadPoolExecutor

    listed = list(painters())
    with ThreadPoolExecutor(4) as pool:
        ran = pool.map(lambda p: run("join", [PYTHON, "adapters/draw.py", p[0]]), listed)
        for (_, kind, name, number, about), (rules, results) in zip(listed, ran):
            yield {"kind": kind, "program": name, "version": number, "about": about, "date": date.today().isoformat(), "rules": summary(rules, results)}


def sorters():
    def about(ar, en):
        return {"ar": ar, "en": en}

    python, node = [PYTHON, "adapters/sort.py"], ["node", "adapters/sort.mjs"]
    postgres = version("postgres", "--version")
    core = version("sort", "--version")
    yield "browser", "Chromium", version(CHROMIUM, "--version"), about("Intl.Collator باللغة ar", "Intl.Collator with the language ar"), [*node, "chromium"]
    yield "browser", "Firefox", version(os.environ.get("FIREFOX", "firefox"), "--version"), about("Intl.Collator باللغة ar", "Intl.Collator with the language ar"), [*node, "firefox"]
    yield "base", "PostgreSQL + ICU", postgres, about("بالترتيب ar-x-icu، وترتيبين من ICU للأرقام والأسماء", "the ar-x-icu collation, and two ICU collations for numbers and names"), [*python, "postgres"]
    yield "base", "PostgreSQL", postgres, about("قاعدة أنشئت بلغة النظام ar_EG", "a database created with the system locale ar_EG"), [*python, "postgres-system"]
    yield "base", "MariaDB", version("mariadbd", "--version"), about("بترتيبها المعتاد utf8mb4_uca1400_ai_ci، وبالفارسي للفارسية", "its usual utf8mb4_uca1400_ai_ci, and its Persian collation for Persian"), [*python, "mariadb"]
    yield "base", "SQLite", sqlite3.sqlite_version, about("الأمر order by وحده", "order by alone"), [*python, "sqlite"]
    yield "language", "sort()", version("node", "--version"), about("الدالة sort في جافا سكريبت بلا لغة، في Node", "JavaScript's sort without a language, in Node"), [*node, "codes"]
    yield "language", "sorted()", sys.version.split()[0], about("الدالة sorted في بايثون", "Python's sorted function"), [*python, "codes"]
    yield "language", "PHP", version("php", "--version"), about("الدالتان sort و natsort", "the sort and natsort functions"), [*python, "php"]
    yield "language", "Perl", version("perl", "-e", "print substr($^V, 1)"), about("الوحدة Unicode::Collate::Locale باللغة ar", "the module Unicode::Collate::Locale with the language ar"), [*python, "perl"]
    yield "system", "sort", core, about("أمر لينكس بلغة النظام ar_EG", "the Linux command with the system locale ar_EG"), [*python, "coreutils"]
    yield "system", "ls", core, about("أمر لينكس بلغة النظام ar_EG، ومع ⁦-v⁩ للأرقام", "the Linux command with the system locale ar_EG, and with -v for numbers"), [*python, "ls"]


def sorting(_):
    from concurrent.futures import ThreadPoolExecutor

    listed = list(sorters())
    with ThreadPoolExecutor(4) as pool:
        for (kind, name, number, about, _), (rules, results) in zip(listed, pool.map(lambda p: run("sort", p[4]), listed)):
            yield {"kind": kind, "program": name, "version": number, "about": about, "date": date.today().isoformat(), "rules": summary(rules, results)}


def counters():
    def about(ar, en):
        return {"ar": ar, "en": en}

    python, node = [PYTHON, "adapters/number.py"], ["node", "adapters/number.mjs"]
    chromium, firefox = version(CHROMIUM, "--version"), version(os.environ.get("FIREFOX", "firefox"), "--version")
    maria = version("mariadbd", "--version")
    library = lambda name: json.loads((HERE / f"node_modules/{name}/package.json").read_text())["version"]
    yield "read", "Chromium", chromium, about("الكتابة في حقل \u2066type=number\u2069", "typing in a type=number field"), [*node, "chromium-field"]
    yield "read", "Firefox", firefox, about("الكتابة في حقل \u2066type=number\u2069", "typing in a type=number field"), [*node, "firefox-field"]
    yield "read", "Number()", version("node", "--version"), about("الدالة Number في جافا سكريبت، في Node", "JavaScript's Number function, in Node"), [*node, "number"]
    yield "read", "float()", sys.version.split()[0], about("الدالة float في بايثون", "Python's float function"), [*python, "python"]
    yield "read", "PHP", version("php", "--version"), about("التحويل \u2066(float)\u2069", "the (float) cast"), [*python, "php"]
    yield "read", "Perl", version("perl", "-e", "print substr($^V, 1)"), about("النص مع زيادة الصفر", "a string plus zero"), [*python, "perl"]
    yield "read", "Ruby", version("ruby", "--version"), about("الدالة to_f", "the to_f method"), [*python, "ruby"]
    yield "read", "awk", version("awk", "--version"), about("النص مع زيادة الصفر، في GNU awk", "a string plus zero, in GNU awk"), [*python, "awk"]
    yield "base", "PostgreSQL", version("postgres", "--version"), about("التحويل إلى numeric", "a cast to numeric"), [*python, "postgres"]
    yield "base", "MariaDB", maria, about("التحويل بالأمر cast", "the cast function"), [*python, "mariadb"]
    yield "base", "SQLite", sqlite3.sqlite_version, about("التحويل بالأمر cast", "the cast function"), [*python, "sqlite"]
    yield "show", "Chromium", chromium, about("الواجهة Intl، وهي نفسها في Node", "the Intl interface, the same in Node"), [*node, "chromium"]
    yield "show", "Firefox", firefox, about("الواجهة Intl", "the Intl interface"), [*node, "firefox"]
    yield "show", "Babel", package("babel"), about("مكتبة بايثون، وطلبنا منها أرقام البلد", "a Python library, asked for the country's own digits"), [*python, "babel"]
    yield "show", "Moment", library("moment"), about("مكتبة تواريخ لجافا سكريبت", "a JavaScript date library"), [*node, "moment"]
    yield "show", "Day.js", library("dayjs"), about("مكتبة تواريخ لجافا سكريبت", "a JavaScript date library"), [*node, "dayjs"]
    yield "show", "MariaDB", maria, about("الدالتان format و date_format بلغة كل بلد", "format and date_format with each country's locale"), [*python, "mariadb"]
    yield "show", "Linux", version("ldd", "--version"), about("الأمران printf و date بلغة النظام ar_EG، والإصدار لمكتبة glibc", "printf and date with the system locale ar_EG; the version is glibc's"), [*python, "system"]


READING = {"num-silent", "num-read", "num-marks", "num-doubt", "num-phone"}


def counting(_):
    from concurrent.futures import ThreadPoolExecutor

    listed = list(counters())
    with ThreadPoolExecutor(4) as pool:
        for (kind, name, number, about, _), (rules, results) in zip(listed, pool.map(lambda p: run("number", p[4]), listed)):
            found = {rule: outcome for rule, outcome in summary(rules, results).items() if (rule in READING) == (kind != "show")}
            yield {"kind": kind, "program": name, "version": number, "about": about, "date": date.today().isoformat(), "rules": found}


def editors():
    def about(ar, en):
        return {"ar": ar, "en": en}

    desk, python = [str(HERE / "adapters/desk.sh")], ["python3", "adapters/type.py"]
    pressed = about("ضغطنا المفاتيح في Wayland، والنقر من أداة المتصفح", "keys pressed on Wayland, and clicks sent by the browser's own test interface")
    field = about("ضغطنا المفاتيح في حقل سطر واحد، في Wayland", "keys pressed in a one line field, on Wayland")
    script = about("بأوامر من ملف، والسهم فيه هو الذي يتقدم في النص", "by script, with the arrow that moves forward in the text")
    typed = about("في طرفية، والسهم فيها هو الذي يتقدم في النص", "in a terminal, with the arrow that moves forward in the text")

    yield "window", "Chromium", version(CHROMIUM, "--version"), pressed, [*desk, "node", "adapters/type.mjs", "chromium"]
    yield "window", "Firefox", version(os.environ.get("FIREFOX", "firefox"), "--version"), pressed, [*desk, "node", "adapters/type.mjs", "firefox"]
    yield "window", "GTK 4", version("pkg-config", "--modversion", "gtk4"), field, [*desk, *python, "gtk4"]
    yield "window", "GTK 3", version("pkg-config", "--modversion", "gtk+-3.0"), field, [*desk, *python, "gtk3"]
    yield "window", "Qt", version("python3", "-c", "import PySide6; print(PySide6.__version__)"), field, [*desk, *python, "qt"]
    yield "editor", "Vim", version("vim", "--version"), script, [*python, "vim"]
    yield "editor", "Neovim", version("nvim", "--version"), script, [*python, "neovim"]
    yield "editor", "Emacs", version("emacs", "--version"), script, [*python, "emacs"]
    yield "editor", "nano", version("nano", "--version"), typed, [*python, "nano"]
    yield "editor", "bash", version("bash", "--version"), typed, [*python, "bash"]


def writing(_):
    from concurrent.futures import ThreadPoolExecutor

    listed = list(editors())
    with ThreadPoolExecutor(4) as pool:
        for (kind, name, number, about, _), (rules, results) in zip(listed, pool.map(lambda p: run("type", p[4]), listed)):
            yield {"kind": kind, "program": name, "version": number, "about": about, "date": date.today().isoformat(), "rules": summary(rules, results)}


def checkers(folder):
    upstream, mine, words = f"{folder}/upstream/ar", f"{folder}/dictionary/ar", f"{folder}/packages/ar.utf-8.spl"
    speller = [PYTHON, "adapters/spell.py"]
    about = lambda ar, en: {"ar": ar, "en": en}
    code = about("شفرة هذا المرجع، تسأل قاموس آية سبل", "the code of this reference, asking the Ayaspell dictionary")
    yield "dictionary", "Ayaspell", "3.5", about("القاموس العربي في أكثر البرامج الحرة، سألناه بأمر hunspell", "the Arabic dictionary in most free programs, asked through the hunspell command"), [*speller, "hunspell", upstream]
    yield "dictionary", "Imla", version("cat", f"{folder}/../VERSION"), about("قاموسنا إملاء، سألناه بأمر hunspell", "our dictionary, asked through the hunspell command"), [*speller, "hunspell", mine]
    yield "dictionary", "Example", "1", code, [*speller, "example", upstream]
    office = [["sh", f"{folder}/system/{name}.sh", "python3", "/tmp/share/spell.py", "libreoffice"] for name in ("run-before", "run")]
    number = version("sh", f"{folder}/system/run.sh", "soffice", "--version")
    yield "program", "LibreOffice", number, about("بقاموسه المعتاد، من بايثون", "with its usual dictionary, from Python"), office[0]
    yield "program", "LibreOffice + Imla", number, about("بعد تثبيت إملاء، من بايثون", "after installing Imla, from Python"), office[1]
    for name, command in (("Vim", "vim"), ("Neovim", "nvim")):
        yield "program", f"{name} + Imla", version(command, "--version"), about("بملف إملاء، مع noarabicshape", "with the file made from Imla, and noarabicshape set"), [*speller, command, words]


def spelling(folder):
    from concurrent.futures import ThreadPoolExecutor

    listed = list(checkers(folder))
    with ThreadPoolExecutor(3) as pool:
        for (kind, name, number, about, _), (rules, results) in zip(listed, pool.map(lambda p: run("spell", p[4]), listed)):
            yield {"kind": kind, "program": name, "version": number, "about": about, "date": date.today().isoformat(), "rules": summary(rules, results)}


def moving(browser):
    done = subprocess.run(["node", "direction/cursor.mjs", browser], capture_output=True, text=True, timeout=60, cwd=HERE)
    if done.returncode:
        raise SystemExit(done.stderr)
    return json.loads(done.stdout)


def directing(_):
    from concurrent.futures import ThreadPoolExecutor

    listed = list(painters())
    with ThreadPoolExecutor(4) as pool:
        ran = list(pool.map(lambda p: run("direction", [PYTHON, "adapters/draw.py", p[0]]), listed))
        moved = dict(zip(("chromium", "firefox"), pool.map(moving, ("chromium", "firefox"))))
    for (key, kind, name, number, about), (rules, results) in zip(listed, ran):
        if key == "reshaped":
            name, number = "python-bidi", package("python-bidi")
            about = {"ar": "الدالة get_display التي ترتب النص لبرامج بايثون", "en": "the get_display function, which orders text for Python programs"}
        yield {"kind": kind, "program": name, "version": number, "about": about, "date": date.today().isoformat(), "rules": summary(rules, results) | moved.get(key, {})}


def summary(rules, results):
    outcome = {}
    for name in rules:
        mine = [r["outcome"] for r in results if r["case"]["rule"] == name and r["outcome"] != "skipped"]
        if mine:
            good = sum(o != "failed" for o in mine)
            outcome[name] = "passed" if good == len(mine) else "partly" if good else "failed"
    return outcome


def searching(extension):
    for name, number, about, command, whole in programs(extension):
        rules, results = run("search", command, whole=whole)
        yield {"program": name, "version": number, "about": about, "whole": whole, "date": date.today().isoformat(), "rules": summary(rules, results)}


if __name__ == "__main__":
    topic, extra = sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None
    found = []
    for result in {"search": searching, "copy": copying, "join": joining, "direction": directing, "sort": sorting, "number": counting, "type": writing, "spell": spelling}[topic](extra):
        found.append(result)
        print(result["program"], result["version"], result.get("lines", ""), result["rules"])
    (HERE / topic / "results.json").write_text(json.dumps(found, ensure_ascii=False, indent=2) + "\n")
