import html
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

WIDE, HIGH = 1200, 300
CONFIG = '<?xml version="1.0"?><!DOCTYPE fontconfig SYSTEM "fonts.dtd"><fontconfig><dir>{}</dir><dir>/usr/share/fonts</dir><cachedir>{}</cachedir></fontconfig>'
TEXTLESS = ("style", "width")


def run(*command, **options):
    return subprocess.run(list(map(str, command)), check=True, capture_output=True, timeout=50, **options)


def parts(q):
    start, end = q.get("part", (0, 0))
    return q["text"][:start], q["text"][start:end], q["text"][end:]


def wrap(q, colour, bold, clean=html.escape):
    before, inside, after = map(clean, parts(q))
    opening, closing = {"colour": colour, "bold": bold}.get(q.get("style"), ("", ""))
    return before + (opening + inside + closing if inside else "") + after


def page(questions):
    style = f"@font-face{{font-family:T;src:url(file://{questions[0]['font']})}}@font-face{{font-family:T;font-weight:700;src:url(file://{questions[0]['bold']})}}"
    style += f"@page{{size:{WIDE}px {HIGH * len(questions)}px;margin:0}}body{{margin:0;background:#fff}}div{{box-sizing:border-box;height:{HIGH}px;padding:70px 60px;overflow:hidden}}p{{margin:0;font:{questions[0]['size']}px/1.8 T;direction:rtl}}"
    rows = []
    for q in questions:
        look = "letter-spacing:12px;" * (q.get("style") == "spacing") + f"width:{q.get('width')}px;overflow-wrap:anywhere" * ("width" in q)
        rows.append(f"<div><p style='{look}'>{wrap(q, ('<span style=color:#800000>', '</span>'), ('<b>', '</b>'))}</p></div>")
    return f"<!doctype html><html lang=ar><meta charset=utf-8><style>{style}</style>" + "".join(rows)


def slices(questions, picture):
    from PIL import Image

    Image.MAX_IMAGE_PIXELS = None
    whole = Image.open(picture).convert("RGB")
    for i, q in enumerate(questions):
        whole.crop((0, i * HIGH, WIDE, (i + 1) * HIGH)).save(q["picture"])
    return [True] * len(questions)


def browser(questions, folder, env, name):
    (folder / "page.html").write_text(page(questions))
    size = f"--window-size={WIDE},{HIGH * len(questions)}"
    shot = folder / "page.png"
    if name == "firefox":
        (folder / "profile").mkdir()
        run(os.environ.get("FIREFOX", "firefox"), "--headless", "--no-remote", "--profile", folder / "profile", size, "--screenshot", shot, f"file://{folder}/page.html")
    else:
        run(os.environ.get("CHROMIUM", "chromium"), "--headless", "--no-sandbox", "--disable-gpu", "--hide-scrollbars", f"--user-data-dir={folder}/profile", size, f"--screenshot={shot}", f"file://{folder}/page.html")
    return slices(questions, shot)


def weasyprint(questions, folder, env):
    (folder / "page.html").write_text(page(questions))
    run(sys.executable, "-c", f"from weasyprint import HTML; HTML('{folder}/page.html').write_pdf('{folder}/page.pdf')", env=env)
    run("pdftoppm", "-r", 96, "-png", "-singlefile", folder / "page.pdf", folder / "page")
    return slices(questions, folder / "page.png")


def pango(q, folder, env):
    text = wrap(q, ("<span foreground='#800000'>", "</span>"), ("<b>", "</b>"))
    if q.get("style") == "spacing":
        text = f"<span letter_spacing='9216'>{text}</span>"
    (folder / "t").write_text(text)
    width = [f"--width={q['width'] * 72 / 96:.0f}", "--wrap=char"] if "width" in q else []
    run("pango-view", "--no-display", "--rtl", "--markup", "--margin=70", "--dpi=96", f"--font=Shape Test {q['size'] * 72 / 96:.0f}", *width, "-o", q["picture"], folder / "t", env=env)
    return True


def librsvg(q, folder, env):
    if "width" in q:
        return None
    text = wrap(q, ("<tspan fill='#800000'>", "</tspan>"), ("<tspan font-weight='bold'>", "</tspan>"))
    spacing = "letter-spacing='12'" * (q.get("style") == "spacing")
    (folder / "t.svg").write_text(f"<svg xmlns='http://www.w3.org/2000/svg' width='{WIDE}' height='{HIGH}'><rect width='100%' height='100%' fill='white'/><text x='1100' y='160' direction='rtl' font-family='Shape Test' font-size='{q['size']}' {spacing}>{text}</text></svg>")
    run("rsvg-convert", folder / "t.svg", "-o", q["picture"], env=env)
    return True


def libass(q, folder, env):
    if "width" in q:
        return None
    text = wrap(q, ("{\\c&H000080&}", "{\\c&H000000&}"), ("{\\b1}", "{\\b0}"), str)
    text = "{\\fsp12}" * (q.get("style") == "spacing") + text
    style = f"Shape Test,{q['size'] * 1.8:.0f},&H00000000,9,0,0,60,60,60,1"
    (folder / "t.ass").write_text(f"[Script Info]\nScriptType: v4.00+\nPlayResX: {WIDE}\nPlayResY: {HIGH}\n[V4+ Styles]\nFormat: Name, Fontname, Fontsize, PrimaryColour, Alignment, Outline, Shadow, MarginL, MarginR, MarginV, Encoding\nStyle: D,{style}\n[Events]\nFormat: Start, End, Style, Text\nDialogue: 0:00:00.00,0:00:05.00,D,{text}\n")
    run("ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", f"color=white:s={WIDE}x{HIGH}:d=1", "-vf", f"format=rgb24,ass={folder}/t.ass", "-frames:v", 1, q["picture"], env=env)
    return True


def drawtext(q, folder, env):
    if any(key in q for key in TEXTLESS):
        return None
    (folder / "t").write_text(q["text"])
    run("ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", f"color=white:s={WIDE}x{HIGH}:d=1", "-vf", f"format=rgb24,drawtext=fontfile={q['font']}:textfile={folder}/t:fontsize={q['size']}:x=60:y=100", "-frames:v", 1, q["picture"])
    return True


def imagemagick(q, folder, env):
    if any(key in q for key in TEXTLESS):
        return None
    run("magick", "-size", f"{WIDE}x{HIGH}", "xc:white", "-font", q["font"], "-pointsize", q["size"], "-gravity", "NorthEast", "-annotate", "+60+110", q["text"], q["picture"])
    return True


def pillow(q, folder, env, engine=0, change=str):
    from PIL import Image, ImageDraw, ImageFont

    if any(key in q for key in TEXTLESS):
        return None
    picture = Image.new("RGB", (WIDE, HIGH), "white")
    font = ImageFont.truetype(q["font"], q["size"], layout_engine=engine)
    ImageDraw.Draw(picture).text((60, 80), change(q["text"]), font=font, fill="black")
    picture.save(q["picture"])
    return True


def reshaped(q, folder, env):
    from arabic_reshaper import reshape
    from bidi.algorithm import get_display

    return pillow(q, folder, env, 0, lambda text: get_display(reshape(text)))


def matplotlib(q, folder, env):
    if any(key in q for key in TEXTLESS):
        return None
    import matplotlib

    matplotlib.use("agg")
    from matplotlib import pyplot
    from matplotlib.font_manager import FontProperties

    figure = pyplot.figure(figsize=(WIDE / 100, HIGH / 100), dpi=100)
    figure.text(0.05, 0.45, q["text"], fontproperties=FontProperties(fname=q["font"], size=q["size"] * 0.72))
    figure.savefig(q["picture"])
    pyplot.close(figure)
    return True


def pygame(q, folder, env):
    if any(key in q for key in TEXTLESS):
        return None
    os.environ["PYGAME_HIDE_SUPPORT_PROMPT"] = "1"
    import pygame

    pygame.font.init()
    font = pygame.font.Font(q["font"], 1)
    font.set_point_size(q["size"])
    font.set_direction(pygame.DIRECTION_RTL)
    font.set_script("Arab")
    line = font.render(q["text"], True, "black", "white")
    page = pygame.Surface((WIDE, HIGH))
    page.fill("white")
    page.blit(line, (60, 60))
    pygame.image.save(page, q["picture"])
    return True


def fpdf2(q, folder, env):
    if any(key in q for key in TEXTLESS):
        return None
    from fpdf import FPDF

    page = FPDF(unit="pt", format=(WIDE, HIGH))
    page.set_margin(0)
    page.add_page()
    page.add_font("T", fname=q["font"])
    page.add_font("T", style="B", fname=q["bold"])
    page.set_font("T", size=q["size"])
    page.set_text_shaping(True, direction="rtl", script="arab")
    page.set_xy(60, 80)
    page.cell(text=q["text"])
    page.output(folder / "t.pdf")
    run("pdftoppm", "-r", 72, "-png", "-singlefile", folder / "t.pdf", q["picture"].removesuffix(".png"))
    return True


def typst(q, folder, env):
    text = wrap(q, ("#text(fill: maroon)[", "]"), ("#strong[", "]"), str)
    settings = ", tracking: 12pt" * (q.get("style") == "spacing")
    if "width" in q:
        return None
    (folder / "t.typ").write_text(f'#set page(width: {WIDE}pt, height: {HIGH}pt, margin: 70pt)\n#set text(lang: "ar", size: {q["size"]}pt, font: "Shape Test", fallback: true{settings})\n{text}')
    run(os.environ.get("TYPST", "typst"), "compile", "--ppi", 72, "--font-path", Path(q["font"]).parent, folder / "t.typ", q["picture"])
    return True


ONE = {"pango": pango, "librsvg": librsvg, "libass": libass, "drawtext": drawtext, "imagemagick": imagemagick, "pillow": pillow, "raqm": lambda *a: pillow(*a, engine=1), "reshaped": reshaped, "matplotlib": matplotlib, "pygame": pygame, "fpdf2": fpdf2, "typst": typst}


def main(name):
    questions = [json.loads(line) for line in sys.stdin]
    with tempfile.TemporaryDirectory() as temporary:
        folder = Path(temporary)
        (folder / "fonts.conf").write_text(CONFIG.format(Path(questions[0]["font"]).parent, folder / "cache"))
        env = {**os.environ, "FONTCONFIG_FILE": str(folder / "fonts.conf")}
        if name in ("chromium", "firefox"):
            answers = browser(questions, folder, env, name)
        elif name == "weasyprint":
            answers = weasyprint(questions, folder, env)
        else:
            answers = [ONE[name](q, folder, env) for q in questions]
    for answer in answers:
        print(json.dumps(answer))


if __name__ == "__main__":
    main(sys.argv[1])
