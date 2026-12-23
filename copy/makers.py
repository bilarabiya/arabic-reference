import os
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).parent / "samples"
LINES = [line for line in (HERE / "lines.txt").read_text().splitlines() if line]
PAGE = (HERE / "page.html").as_uri()
CHROMIUM = os.environ.get("CHROMIUM", "/usr/bin/chromium")
TYPST = os.environ.get("TYPST", "typst")
CONFIG = '<?xml version="1.0"?><!DOCTYPE fontconfig SYSTEM "fonts.dtd"><fontconfig>{}<cachedir>{}</cachedir></fontconfig>'


def fpdf2(fonts, out):
    from fpdf import FPDF

    page = FPDF(format="A5")
    page.add_page()
    for i, font in enumerate(fonts):
        page.add_font(f"F{i}", fname=font)
    page.set_font("F0", size=14)
    page.set_fallback_fonts([f"F{i}" for i in range(1, len(fonts))])
    page.set_text_shaping(True, direction="rtl", script="arab")
    for line in LINES:
        page.cell(0, 10, line, align="R", new_x="LMARGIN", new_y="NEXT")
    page.output(out)


def make(fonts, out):
    out.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as temporary:
        place = Path(temporary)
        folder = place / "fonts"
        folder.mkdir()
        for font in fonts:
            (folder / font.name).symlink_to(font)
        (place / "fonts.conf").write_text(CONFIG.format(f"<dir>{folder}</dir>", place / "cache"))
        env = {**os.environ, "FONTCONFIG_FILE": str(place / "fonts.conf")}
        run = lambda *command: subprocess.run(list(map(str, command)), env=env, check=True, capture_output=True, timeout=90)
        family = subprocess.run(["fc-scan", "-f", "%{family[0]}", fonts[0]], check=True, capture_output=True, text=True).stdout
        run(CHROMIUM, "--headless", "--no-sandbox", "--disable-gpu", f"--user-data-dir={place / 'browser'}", "--no-pdf-header-footer", f"--print-to-pdf={out / 'chromium.pdf'}", PAGE)
        run("pango-view", "--no-display", "--rtl", f"--font={family} 16", f"--output={out / 'cairo.pdf'}", HERE / "lines.txt")
        run(sys.executable, "-c", f"from weasyprint import HTML; HTML({PAGE!r}).write_pdf({str(out / 'weasyprint.pdf')!r})")
        names = ", ".join(f'"{subprocess.run(["fc-scan", "-f", "%{family[0]}", font], check=True, capture_output=True, text=True).stdout}"' for font in fonts)
        source = place / "page.typ"
        source.write_text(f'#set page("a5")\n#set text(lang: "ar", size: 14pt, font: ({names},))\n\n' + "\n\n".join(LINES).replace(":", "\\:") + "\n")
        run(TYPST, "compile", "--ignore-system-fonts", "--font-path", folder, source, out / "typst.pdf")
    fpdf2(fonts, out / "fpdf2.pdf")


if __name__ == "__main__":
    whole, pieces, latin = map(Path, sys.argv[1:4])
    make([whole], HERE / "made/whole")
    make([pieces, latin], HERE / "made/pieces")
