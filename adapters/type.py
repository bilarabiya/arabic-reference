import fcntl
import json
import os
import pty
import re
import select
import signal
import struct
import subprocess
import sys
import tempfile
import termios
import time
from pathlib import Path

HERE = Path(__file__).parent.parent
sys.path.insert(0, str(HERE / "type/examples"))

import editing as our

CODES = {"KeyA": "38", "KeyB": "56", "KeyG": "42", "KeyT": "28", "KeyX": "53"}


def parts(before):
    return before.replace("|", ""), before.find("|")


def state(text, a, b):
    start, end = sorted((a, b))
    return text[:start] + ("|" if start == end else f"[{text[start:end]}]") + text[end:]


def example(mode, before, keys):
    if mode == "fix":
        return our.letters(before)
    if mode == "count":
        return str(our.count(before))
    if mode == "name":
        return "yes" if our.name(before) else "no"
    text, at = parts(before)
    if mode == "click":
        return text[slice(*our.word(text, at))]
    if mode != "edit":
        return None
    start = at
    for key in keys:
        bare = key.removeprefix("shift+")
        if key == "BackSpace":
            text, at = our.backspace(text, at)
        elif key == "Delete":
            text, at = our.delete(text, at)
        elif key == "ctrl+BackSpace":
            begin = our.word(text, at - 1)[0]
            text, at = text[:begin] + text[at:], begin
        else:
            at = {"Left": our.after(text, at), "Right": our.before(text, at), "Home": 0, "End": len(text)}[bare]
        if bare == key:
            start = at
    return state(text, start, at)


def pressing(put, get, pump):
    def press(key):
        subprocess.run(["xdotool", "key", re.sub("Key[A-Z]", lambda code: CODES[code[0]], key)], check=True)
        pump(0.09)

    def answer(mode, before, keys):
        if mode not in ("edit", "arabic", "only"):
            return None
        put(*parts(before))
        pump(0.05)
        if mode != "edit":
            sway("ara" if mode == "only" else "ara,us")
            pump(0.2)
        for key in keys:
            press(key)
        if mode != "edit":
            sway("us")
            pump(0.2)
        return state(*get())

    for _ in range(50):
        put("", 0)
        press("x")
        if get()[0] == "x":
            return answer
    raise RuntimeError("The keys do not arrive")


def sway(names):
    subprocess.run(["swaymsg", "input", "type:keyboard", "xkb_layout", f'"{names}"'], check=True, stdout=subprocess.DEVNULL)


def pumping(step):
    def pump(seconds):
        end = time.monotonic() + seconds
        while time.monotonic() < end:
            step()
            time.sleep(0.004)

    return pump


def gtk(version):
    import gi

    gi.require_version("Gtk", version)
    from gi.repository import GLib, Gtk

    Gtk.init(*([[]] if version == "3.0" else []))
    window, field, loop = Gtk.Window(), Gtk.Entry(), GLib.MainContext.default()
    if version == "3.0":
        window.add(field)
        window.show_all()
    else:
        window.set_child(field)
        window.present()

    def step():
        while loop.pending():
            loop.iteration(False)

    def put(text, at):
        field.set_text(text)
        field.set_position(at)

    def get():
        chosen = field.get_selection_bounds()
        return (field.get_text(), *(tuple(chosen)[-2:] if chosen else (field.get_position(),) * 2))

    pumping(step)(0.8)
    field.grab_focus()
    return pressing(put, get, pumping(step))


def qt():
    from PySide6.QtWidgets import QApplication, QLineEdit

    app, field = QApplication([]), QLineEdit()
    field.show()

    def put(text, at):
        field.setText(text)
        field.setCursorPosition(at)

    def get():
        start = field.selectionStart()
        return (field.text(), *((start, field.selectionEnd()) if start >= 0 else (field.cursorPosition(),) * 2))

    pumping(app.processEvents)(0.8)
    return pressing(put, get, pumping(app.processEvents))


def terminal(command, folder, typed):
    child, screen = pty.fork()
    if not child:
        fcntl.ioctl(0, termios.TIOCSWINSZ, struct.pack("HHHH", 24, 80, 0, 0))
        os.chdir(folder)
        os.execvpe(command[0], command, {"PATH": os.environ["PATH"], "HOME": folder, "TERM": "xterm", "LC_ALL": "en_US.UTF-8"})

    def drain(seconds):
        end = time.monotonic() + seconds
        while time.monotonic() < end:
            if select.select([screen], [], [], 0.02)[0]:
                try:
                    os.read(screen, 65536)
                except OSError:
                    return

    drain(0.4)
    for part in typed:
        os.write(screen, part.encode())
        drain(0.08)
    drain(0.3)
    os.kill(child, signal.SIGKILL)
    os.waitpid(child, 0)
    os.close(screen)


def ended(names, change):
    def answer(mode, before, keys):
        text, at = parts(before)
        if mode != "edit" or at not in (0, len(text)) or any(key not in names for key in keys):
            return None
        with tempfile.TemporaryDirectory() as folder:
            file = Path(folder) / "text"
            file.write_text(text)
            change(folder, file, text, at, [names[key] for key in keys])
            return file.read_text().rstrip("\n")

    return answer


ARROWS = {"BackSpace": "\x7f", "Delete": "\x1b[3~", "Left": "\x1b[C", "Right": "\x1b[D"}


def in_bash(folder, file, text, at, keys):
    line = f'read -re line; printf %s "$line" > {file}'
    terminal(["bash", "--norc", "--noprofile", "-c", line], folder, [text, "\x05" if at else "\x01", *keys, "|", "\r"])


def in_nano(folder, file, text, at, keys):
    terminal(["nano", "-I", str(file)], folder, ["\x05" if at else "\x01", *keys, "|", "\x0f", "\r", "\x18"])


def in_vim(program):
    def change(folder, file, text, at, keys):
        press = f'exe "normal! {"A" if at else "0i"}{"".join(keys)}|"'
        subprocess.run([*program, "-u", "NONE", "-i", "NONE", "-n", "--cmd", "set encoding=utf-8 backspace=2", "-c", press, "-c", "wq", str(file)], stdin=subprocess.DEVNULL, capture_output=True)

    return change


def in_emacs(folder, file, text, at, keys):
    press = f'(progn (find-file "{file}") (switch-to-buffer (current-buffer)) (goto-char {"(point-max)" if at else "(point-min)"}) (execute-kbd-macro (kbd "{" ".join(keys)}")) (insert "|") (save-buffer))'
    subprocess.run(["emacs", "-Q", "--batch", "--eval", press], capture_output=True, env={**os.environ, "LC_ALL": "en_US.UTF-8"})


VIM = {"BackSpace": r"\<BS>", "Delete": r"\<Del>", "Left": r"\<Right>", "Right": r"\<Left>", "ctrl+BackSpace": r"\<C-W>"}
EMACS = {"BackSpace": "DEL", "Delete": "<deletechar>", "Left": "C-f", "Right": "C-b", "ctrl+BackSpace": "M-DEL"}
PROGRAMS = {
    "example": lambda: example,
    "gtk3": lambda: gtk("3.0"),
    "gtk4": lambda: gtk("4.0"),
    "qt": qt,
    "bash": lambda: ended({**ARROWS, "ctrl+BackSpace": "\x1b\x7f"}, in_bash),
    "nano": lambda: ended({**ARROWS, "ctrl+BackSpace": "\x1b\x7f"}, in_nano),
    "vim": lambda: ended(VIM, in_vim(["vim", "-N", "-es"])),
    "neovim": lambda: ended(VIM, in_vim(["nvim", "--headless"])),
    "emacs": lambda: ended(EMACS, in_emacs),
}

if __name__ == "__main__":
    answer = PROGRAMS[sys.argv[1]]()
    for line in sys.stdin:
        question = json.loads(line)
        print(json.dumps(answer(question["mode"], question["before"], question["keys"])))
